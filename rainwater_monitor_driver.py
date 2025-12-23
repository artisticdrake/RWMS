#!/usr/bin/env python3
"""
Real-Time Rainwater Monitoring System
Monitors water levels using IP camera, OCR, and email notifications
"""

import cv2
import numpy as np
import pytesseract
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Optional, Tuple, List
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Config:
    """Configuration settings for the monitoring system"""
    
    # Tesseract path (adjust for your system)
    TESSERACT_CMD = '/usr/bin/tesseract'
    
    # Region of Interest (ROI) coordinates
    ROI_X = 800
    ROI_Y = 10
    ROI_WIDTH = 300
    ROI_HEIGHT = 1050
    
    # Email configuration
    SENDER_EMAIL = "your-email@gmail.com"
    RECEIVER_EMAIL = "recipient@gmail.com"
    EMAIL_PASSWORD = "your-app-password"  # Use app-specific password
    SMTP_SERVER = "smtp.gmail.com"
    SMTP_PORT = 587
    
    # RTSP camera configuration
    CAMERA_USERNAME = "admin"
    CAMERA_PASSWORD = "your-camera-password"
    CAMERA_IP = "192.168.0.20"
    CAMERA_PORT = 554
    
    # Monitoring settings
    RECORDING_DURATION = 15  # seconds
    
    # Image processing parameters
    GAUSSIAN_BLUR_KERNEL = (3, 3)
    CANNY_THRESHOLD_LOW = 10
    CANNY_THRESHOLD_HIGH = 20
    HOUGH_THRESHOLD = 50
    HOUGH_MIN_LINE_LENGTH = 100
    HOUGH_MAX_LINE_GAP = 10
    
    # OCR settings
    OCR_CONFIG = r'--oem 3 --psm 6 outputbase digits'
    OCR_READING_OFFSET = 2  # Calibration offset for readings


class WaterLevelDetector:
    """Handles water level detection using computer vision"""
    
    def __init__(self, config: Config):
        self.config = config
        pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_CMD
    
    def detect_edges(self, frame: np.ndarray) -> np.ndarray:
        """Apply edge detection to frame"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, self.config.GAUSSIAN_BLUR_KERNEL, 0)
        edges = cv2.Canny(
            blurred,
            self.config.CANNY_THRESHOLD_LOW,
            self.config.CANNY_THRESHOLD_HIGH,
            L2gradient=True
        )
        return edges
    
    def create_roi_mask(self, edges: np.ndarray, x: int, y: int, 
                       w: int, h: int) -> np.ndarray:
        """Create mask for region of interest"""
        roi_vertices = np.array([
            [x, y],
            [x + w, y],
            [x + w, y + h],
            [x, y + h]
        ], dtype=np.int32)
        
        mask = np.zeros_like(edges)
        cv2.fillPoly(mask, [roi_vertices], 255)
        return cv2.bitwise_and(edges, mask)
    
    def find_water_level_line(self, roi_edges: np.ndarray) -> Optional[np.ndarray]:
        """Detect topmost horizontal line (water level) using Hough transform"""
        lines = cv2.HoughLinesP(
            roi_edges,
            1,
            np.pi / 180,
            threshold=self.config.HOUGH_THRESHOLD,
            minLineLength=self.config.HOUGH_MIN_LINE_LENGTH,
            maxLineGap=self.config.HOUGH_MAX_LINE_GAP
        )
        
        if lines is None:
            return None
        
        topmost_line = None
        for line in lines:
            x1, y1, x2, y2 = line[0]
            # Filter horizontal lines only
            if abs(x1 - x2) > abs(y1 - y2):
                if topmost_line is None or y1 < topmost_line[1]:
                    topmost_line = line[0]
        
        return topmost_line
    
    def extract_reading_from_roi(self, frame: np.ndarray, 
                                 topmost_line: np.ndarray,
                                 base_x: int) -> Tuple[np.ndarray, int]:
        """Extract OCR reading from region above water level line"""
        y_top = topmost_line[1]
        
        # Adjust ROI based on water level position
        if y_top < 680:
            x_start = base_x + 110
            x_end = x_start + 120
            roi_height = 80
        else:
            x_start = base_x + 90
            x_end = x_start + 80
            roi_height = 80
        
        y_start = max(0, y_top - roi_height)
        y_end = min(frame.shape[0], y_top)
        
        # Extract ROI
        reading_roi = frame[y_start:y_end, x_start:x_end]
        
        # Apply OCR
        text = pytesseract.image_to_string(reading_roi, config=self.config.OCR_CONFIG)
        numeric_text = ''.join(filter(str.isdigit, text))[:2]
        
        if not numeric_text:
            reading = 0
        else:
            reading = int(numeric_text) - self.config.OCR_READING_OFFSET
            # Handle wraparound readings
            if reading > 28:
                reading = reading % 10
        
        return reading_roi, reading
    
    def process_frame(self, frame: np.ndarray) -> Tuple[Optional[int], np.ndarray]:
        """Process a single frame and extract water level reading"""
        if frame is None:
            return None, frame
        
        # Detect edges
        edges = self.detect_edges(frame)
        
        # Create ROI mask
        roi_edges = self.create_roi_mask(
            edges,
            self.config.ROI_X,
            self.config.ROI_Y,
            self.config.ROI_WIDTH,
            self.config.ROI_HEIGHT
        )
        
        # Find water level line
        topmost_line = self.find_water_level_line(roi_edges)
        
        if topmost_line is None:
            return None, frame
        
        # Extract reading
        _, reading = self.extract_reading_from_roi(
            frame,
            topmost_line,
            self.config.ROI_X
        )
        
        return reading, frame


class EmailNotifier:
    """Handles email notifications"""
    
    def __init__(self, config: Config):
        self.config = config
    
    def send_notification(self, water_level: Optional[int]) -> None:
        """Send email notification with water level reading"""
        try:
            message = MIMEMultipart()
            message["From"] = self.config.SENDER_EMAIL
            message["To"] = self.config.RECEIVER_EMAIL
            
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            if water_level is not None:
                message["Subject"] = "Water Level Reading - Upper Camera"
                body = f"\nTimestamp: {timestamp}\n\nWater Level: {water_level} cm\n\nLocation: BMAX Tank\n"
            else:
                message["Subject"] = "No Water Level Reading - Upper Camera"
                body = f"\nTimestamp: {timestamp}\n\nNo water level readings detected.\n\nLocation: BMAX Tank\n"
            
            message.attach(MIMEText(body, "plain"))
            
            with smtplib.SMTP(self.config.SMTP_SERVER, self.config.SMTP_PORT) as server:
                server.starttls()
                server.login(self.config.SENDER_EMAIL, self.config.EMAIL_PASSWORD)
                server.sendmail(
                    self.config.SENDER_EMAIL,
                    self.config.RECEIVER_EMAIL,
                    message.as_string()
                )
            
            logger.info(f"Email sent successfully: Water level = {water_level} cm")
        
        except Exception as e:
            logger.error(f"Failed to send email: {e}")


class RainwaterMonitor:
    """Main monitoring system orchestrator"""
    
    def __init__(self, config: Config):
        self.config = config
        self.detector = WaterLevelDetector(config)
        self.notifier = EmailNotifier(config)
    
    def get_rtsp_url(self) -> str:
        """Construct RTSP URL from configuration"""
        return (
            f'rtsp://{self.config.CAMERA_USERNAME}:{self.config.CAMERA_PASSWORD}'
            f'@{self.config.CAMERA_IP}:{self.config.CAMERA_PORT}'
            f'/cam/realmonitor?channel=1&subtype=0'
        )
    
    def collect_readings(self, cap: cv2.VideoCapture, 
                        duration: int) -> List[int]:
        """Collect water level readings for specified duration"""
        readings = []
        start_time = cv2.getTickCount()
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                logger.warning("Failed to capture frame")
                break
            
            # Process frame
            reading, _ = self.detector.process_frame(frame)
            
            if reading is not None:
                readings.append(reading)
                logger.debug(f"Reading detected: {reading} cm")
            
            # Check duration
            elapsed = (cv2.getTickCount() - start_time) / cv2.getTickFrequency()
            if elapsed >= duration:
                logger.info(f"Recording completed: {duration} seconds")
                break
            
            # Allow early exit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                logger.info("Recording interrupted by user")
                break
        
        return readings
    
    def get_most_common_reading(self, readings: List[int]) -> Optional[int]:
        """Get most common reading from list (use max for consistency)"""
        if not readings:
            return None
        return max(set(readings))
    
    def run(self) -> None:
        """Main monitoring loop"""
        rtsp_url = self.get_rtsp_url()
        logger.info(f"Connecting to camera: {self.config.CAMERA_IP}")
        
        cap = cv2.VideoCapture(rtsp_url)
        
        if not cap.isOpened():
            logger.error("Failed to open RTSP stream")
            return
        
        try:
            logger.info(f"Starting monitoring for {self.config.RECORDING_DURATION} seconds")
            readings = self.collect_readings(cap, self.config.RECORDING_DURATION)
            
            if readings:
                water_level = self.get_most_common_reading(readings)
                logger.info(f"Most common reading: {water_level} cm")
                logger.info(f"Total readings collected: {len(readings)}")
            else:
                water_level = None
                logger.warning("No readings collected")
            
            # Send notification
            self.notifier.send_notification(water_level)
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            logger.info("Monitoring session completed")


def main():
    """Entry point for the monitoring system"""
    try:
        config = Config()
        monitor = RainwaterMonitor(config)
        monitor.run()
    except Exception as e:
        logger.error(f"System error: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
