# Real-Time Rainwater Monitoring System

A smart rainwater monitoring system using Raspberry Pi, IP cameras, and machine learning to track water levels with automated email notifications.

## Overview

This system monitors rainwater collection using computer vision and OCR technology to:
- Capture images of water tubs with measuring scales
- Detect water levels using edge detection and line detection
- Extract numerical readings using OCR
- Send automated email notifications with water level data
- Operate efficiently with scheduled power management

## Features

- ✅ Real-time water level detection using computer vision
- ✅ Works in both day and night conditions (with IR camera)
- ✅ Automated email notifications
- ✅ Power-efficient operation (10-minute cycles)
- ✅ Accurate OCR-based reading extraction
- ✅ Robust edge and line detection algorithms

## Hardware Requirements

- **Raspberry Pi 3 Model B+** (or newer)
- **2MP HD Night Vision IP Camera**
- **Wi-Fi Router**
- **CAT 5 Ethernet Cable**
- **45 WAH Battery** (for backup power)
- **Solar Panel** (optional, for sustainable power)
- **Power Scheduler** (for automated on/off cycles)
- **Mounting Pole**
- **Measuring Scale** (waterproof, visible markings)
- **12V 1A AC to DC Adapter**

## Software Requirements

### Operating System
- Raspbian OS 32-bit (or Raspberry Pi OS)
- LXDE Desktop Environment

### Python Dependencies
```bash
pip install opencv-python numpy pytesseract
```

### System Packages
```bash
sudo apt update
sudo apt install tesseract-ocr ffmpeg vlc
```

## Installation

### 1. Raspberry Pi Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3 and virtual environment
sudo apt install python3 python3-venv python3-pip

# Create virtual environment
python3 -m venv ~/rainwater_env
source ~/rainwater_env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Tesseract OCR Setup

```bash
# Install Tesseract
sudo apt install tesseract-ocr libleptonica-dev

# Verify installation
tesseract --version
```

### 3. Network Configuration

#### Configure Static IP (Optional but Recommended)

```bash
sudo nano /etc/dhcpcd.conf
```

Add these lines:
```
interface eth0
static ip_address=192.168.1.2/24
static routers=192.168.1.1
static domain_name_servers=192.168.1.1
```

#### Configure Wi-Fi

```bash
sudo nano /etc/wpa_supplicant/wpa_supplicant.conf
```

Add:
```
network={
    ssid="your_wifi_name"
    psk="your_wifi_password"
}
```

### 4. Camera Setup

1. Physically install the IP camera with a clear view of the water tub
2. Connect camera to power (12V 1A DC adapter)
3. Configure camera network settings
4. Note the camera's RTSP URL format

### 5. Configure the System

Edit the `Config` class in `rainwater_monitor_refactored.py`:

```python
class Config:
    # Update these with your settings
    SENDER_EMAIL = "your-email@gmail.com"
    RECEIVER_EMAIL = "recipient@gmail.com"
    EMAIL_PASSWORD = "your-app-password"  # Gmail App Password
    
    CAMERA_USERNAME = "admin"
    CAMERA_PASSWORD = "your-camera-password"
    CAMERA_IP = "192.168.0.20"
    
    TESSERACT_CMD = '/usr/bin/tesseract'  # Adjust if needed
    
    # Adjust ROI coordinates based on your camera setup
    ROI_X = 800
    ROI_Y = 10
    ROI_WIDTH = 300
    ROI_HEIGHT = 1050
```

## Usage

### Manual Run

```bash
# Activate virtual environment
source ~/rainwater_env/bin/activate

# Run the monitoring system
python rainwater_monitor_refactored.py
```

### Automated Scheduling

#### Using Cron (Recommended)

```bash
# Edit crontab
crontab -e

# Run every 90 minutes
0 */1 * * * /home/pi/rainwater_env/bin/python /home/pi/rainwater_monitor_refactored.py >> /home/pi/monitor.log 2>&1
```

#### Using Power Scheduler
- Configure hardware scheduler to power on for 10 minutes every 90 minutes
- System will automatically run on boot

## System Architecture

### Processing Pipeline

1. **Frame Capture**: RTSP stream from IP camera
2. **Edge Detection**: Canny edge detector identifies edges
3. **ROI Definition**: Focus on measuring scale area
4. **Line Detection**: Hough transform finds water level line
5. **OCR Extraction**: PyTesseract reads numerical value
6. **Data Processing**: Collect readings over monitoring period
7. **Notification**: Email sent with most common reading

### Key Technologies

- **Canny Edge Detector**: Identifies intensity changes and edges
- **Hough Lines Transformation**: Detects straight lines (water level)
- **Region of Interest (ROI)**: Focuses processing on relevant areas
- **PyTesseract OCR**: Extracts numerical readings from images

## Configuration Parameters

### Image Processing
- **Gaussian Blur**: (3, 3) kernel for noise reduction
- **Canny Thresholds**: Low=10, High=20 for edge detection
- **Hough Parameters**: Threshold=50, MinLineLength=100, MaxLineGap=10

### Monitoring
- **Recording Duration**: 15 seconds per cycle
- **Reading Offset**: -2 cm calibration adjustment

## Troubleshooting

### Camera Connection Issues

```bash
# Test RTSP stream with VLC
vlc rtsp://admin:password@192.168.0.20:554/cam/realmonitor?channel=1&subtype=0

# Check network connectivity
ping 192.168.0.20
```

### OCR Not Working

```bash
# Verify Tesseract installation
which tesseract
tesseract --version

# Test OCR on sample image
tesseract test_image.png output
```

### Email Not Sending

- Ensure Gmail App Password is used (not regular password)
- Check SMTP settings and firewall
- Verify internet connectivity

### No Readings Detected

- Check camera positioning and focus
- Verify ROI coordinates match your setup
- Ensure adequate lighting (or use IR camera)
- Calibrate edge detection parameters

## Code Improvements from Original

### Refactoring Benefits

1. **Modular Design**: Separated concerns into classes
   - `WaterLevelDetector`: Computer vision logic
   - `EmailNotifier`: Email functionality
   - `RainwaterMonitor`: Main orchestration
   - `Config`: Centralized configuration

2. **Better Error Handling**: Try-catch blocks and logging

3. **Type Hints**: Improved code documentation and IDE support

4. **Logging**: Comprehensive logging for debugging

5. **Cleaner Code**:
   - Removed hardcoded values
   - Eliminated commented-out code
   - Better variable names
   - Reduced code duplication

6. **Improved Maintainability**:
   - Single Responsibility Principle
   - Easy to test individual components
   - Configuration separated from logic

## Performance Optimization

- ROI processing reduces computational load
- Efficient frame processing (single-pass algorithms)
- Minimal memory footprint
- Power-efficient scheduled operation

## Security Considerations

⚠️ **Important**: 
- Store credentials in environment variables or config files (not in code)
- Use app-specific passwords for email
- Secure camera with strong passwords
- Keep system updated

## Future Enhancements

- [ ] Database storage for historical data
- [ ] Web dashboard for visualization
- [ ] Multiple camera support
- [ ] SMS notifications
- [ ] Cloud storage integration
- [ ] Machine learning for anomaly detection
- [ ] Water quality monitoring

## License

This project is provided as-is for educational and personal use.

## Contributing

Contributions welcome! Please feel free to submit issues or pull requests.

## Acknowledgments

- OpenCV community
- Tesseract OCR project
- Raspberry Pi Foundation

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review system logs
3. Verify hardware connections
4. Test individual components

## Version History

- **v2.0** (Refactored): Modular design, improved error handling, logging
- **v1.0** (Original): Initial implementation

---

**Status**: Production Ready ✅

**Last Updated**: December 2024
