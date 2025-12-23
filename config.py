# Configuration Template for Rainwater Monitoring System
# Copy this file to config.py and update with your values

class Config:
    """Configuration settings for the monitoring system"""
    
    # ===== TESSERACT CONFIGURATION =====
    # Path to Tesseract executable
    # Linux: /usr/bin/tesseract
    # Windows: C:/Program Files/Tesseract-OCR/tesseract.exe
    TESSERACT_CMD = '/usr/bin/tesseract'
    
    # ===== REGION OF INTEREST (ROI) =====
    # These coordinates define the area where the measuring scale is located
    # Adjust based on your camera position and field of view
    ROI_X = 800          # X-coordinate of top-left corner
    ROI_Y = 10           # Y-coordinate of top-left corner
    ROI_WIDTH = 300      # Width of the region
    ROI_HEIGHT = 1050    # Height of the region
    
    # ===== EMAIL CONFIGURATION =====
    # Gmail configuration (use App Password, not regular password)
    # To generate App Password: Google Account > Security > 2-Step Verification > App Passwords
    SENDER_EMAIL = "your-email@gmail.com"
    RECEIVER_EMAIL = "recipient@gmail.com"
    EMAIL_PASSWORD = "xxxx xxxx xxxx xxxx"  # 16-character app password
    SMTP_SERVER = "smtp.gmail.com"
    SMTP_PORT = 587
    
    # ===== CAMERA CONFIGURATION =====
    # IP camera RTSP settings
    CAMERA_USERNAME = "admin"              # Default is often 'admin'
    CAMERA_PASSWORD = "your-password"      # Camera password
    CAMERA_IP = "192.168.0.20"            # Camera IP address on local network
    CAMERA_PORT = 554                      # RTSP port (usually 554)
    
    # ===== MONITORING SETTINGS =====
    # Duration to collect readings (in seconds)
    RECORDING_DURATION = 15
    
    # ===== IMAGE PROCESSING PARAMETERS =====
    # Gaussian blur kernel size (must be odd numbers)
    GAUSSIAN_BLUR_KERNEL = (3, 3)
    
    # Canny edge detection thresholds
    # Lower threshold: edges with intensity gradient below this are discarded
    # Higher threshold: edges with intensity gradient above this are retained
    CANNY_THRESHOLD_LOW = 10
    CANNY_THRESHOLD_HIGH = 20
    
    # Hough Lines transformation parameters
    HOUGH_THRESHOLD = 50              # Minimum votes to detect a line
    HOUGH_MIN_LINE_LENGTH = 100       # Minimum line length in pixels
    HOUGH_MAX_LINE_GAP = 10          # Maximum gap between line segments
    
    # ===== OCR SETTINGS =====
    # Tesseract OCR configuration
    # --oem 3: Use default OCR Engine Mode
    # --psm 6: Assume a single uniform block of text
    # outputbase digits: Only recognize numeric digits
    OCR_CONFIG = r'--oem 3 --psm 6 outputbase digits'
    
    # Reading calibration offset (adjust based on scale markings)
    # If scale reads 2cm higher than actual, set to 2
    OCR_READING_OFFSET = 2


# ===== CALIBRATION GUIDE =====
"""
ROI Calibration:
1. Run the system with debug mode to view camera feed
2. Note the pixel coordinates of your measuring scale
3. Adjust ROI_X, ROI_Y, ROI_WIDTH, ROI_HEIGHT accordingly

Email Setup (Gmail):
1. Enable 2-Step Verification on your Google Account
2. Go to: https://myaccount.google.com/apppasswords
3. Generate app password for "Mail"
4. Use the 16-character password (no spaces) in EMAIL_PASSWORD

Camera RTSP URL Format:
rtsp://USERNAME:PASSWORD@IP:PORT/cam/realmonitor?channel=1&subtype=0

Common RTSP Paths:
- Dahua: /cam/realmonitor?channel=1&subtype=0
- Hikvision: /Streaming/Channels/101
- Generic: /live/ch00_0

Finding Camera IP:
1. Check router DHCP client list
2. Use network scanner: sudo nmap -sn 192.168.1.0/24
3. Check camera manufacturer's tool

Image Processing Tuning:
- If detecting too many false edges: increase CANNY_THRESHOLD_LOW
- If missing water line: decrease HOUGH_THRESHOLD
- If detecting noise as lines: increase HOUGH_MIN_LINE_LENGTH

OCR Troubleshooting:
- Poor readings: adjust ROI to focus on numbers only
- Incorrect offset: measure actual vs detected level, adjust OCR_READING_OFFSET
- No detection: ensure adequate lighting or use IR camera
"""
