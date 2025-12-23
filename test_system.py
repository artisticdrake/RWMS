#!/usr/bin/env python3
"""
Test and Debug Script for Rainwater Monitoring System
Run this to verify your setup and debug issues
"""

import sys
import subprocess

def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def check_import(module_name, package_name=None):
    """Check if a Python module can be imported"""
    if package_name is None:
        package_name = module_name
    
    try:
        __import__(module_name)
        print(f"✓ {package_name} is installed")
        return True
    except ImportError:
        print(f"✗ {package_name} is NOT installed")
        print(f"  Install with: pip install {package_name}")
        return False

def check_command(command, name=None):
    """Check if a system command is available"""
    if name is None:
        name = command
    
    try:
        result = subprocess.run(
            [command, '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version = result.stdout.split('\n')[0]
            print(f"✓ {name}: {version}")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    
    print(f"✗ {name} is NOT installed")
    return False

def test_camera_connection(rtsp_url):
    """Test camera connection"""
    try:
        import cv2
        print(f"\nTesting camera connection: {rtsp_url}")
        cap = cv2.VideoCapture(rtsp_url)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"✓ Camera connected successfully")
                print(f"  Frame size: {frame.shape[1]}x{frame.shape[0]}")
                cap.release()
                return True
            else:
                print(f"✗ Failed to read frame from camera")
        else:
            print(f"✗ Failed to connect to camera")
        
        cap.release()
    except Exception as e:
        print(f"✗ Error testing camera: {e}")
    
    return False

def test_tesseract():
    """Test Tesseract OCR"""
    try:
        import pytesseract
        import numpy as np
        from PIL import Image
        
        # Create a simple test image with "123"
        test_img = np.ones((50, 150, 3), dtype=np.uint8) * 255
        import cv2
        cv2.putText(test_img, "123", (10, 35), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        
        # Try OCR
        text = pytesseract.image_to_string(
            test_img, 
            config=r'--oem 3 --psm 6 outputbase digits'
        )
        
        if '123' in text or '1' in text:
            print("✓ Tesseract OCR is working")
            print(f"  Detected: '{text.strip()}'")
            return True
        else:
            print("✗ Tesseract OCR may not be working correctly")
            print(f"  Expected: '123', Got: '{text.strip()}'")
    except Exception as e:
        print(f"✗ Error testing Tesseract: {e}")
    
    return False

def test_email_config():
    """Check email configuration"""
    try:
        from config import Config
        
        if Config.SENDER_EMAIL == "your-email@gmail.com":
            print("✗ Email not configured (still using template values)")
            return False
        
        if Config.EMAIL_PASSWORD == "your-app-password":
            print("✗ Email password not configured")
            return False
        
        print("✓ Email configuration appears to be set")
        print(f"  Sender: {Config.SENDER_EMAIL}")
        print(f"  Receiver: {Config.RECEIVER_EMAIL}")
        return True
    except ImportError:
        print("✗ config.py not found")
        print("  Copy config_template.py to config.py and edit it")
        return False
    except Exception as e:
        print(f"✗ Error reading config: {e}")
        return False

def main():
    """Run all tests"""
    print_header("Rainwater Monitoring System - Test Script")
    
    # System dependencies
    print_header("Checking System Dependencies")
    check_command('tesseract', 'Tesseract OCR')
    check_command('ffmpeg', 'FFmpeg')
    check_command('vlc', 'VLC')
    
    # Python packages
    print_header("Checking Python Packages")
    cv2_ok = check_import('cv2', 'opencv-python')
    numpy_ok = check_import('numpy', 'numpy')
    tesseract_ok = check_import('pytesseract', 'pytesseract')
    
    # Test Tesseract
    if tesseract_ok:
        print_header("Testing Tesseract OCR")
        test_tesseract()
    
    # Configuration
    print_header("Checking Configuration")
    config_ok = test_email_config()
    
    # Camera test (optional)
    print_header("Camera Connection Test")
    print("To test camera, enter RTSP URL or press Enter to skip:")
    print("Format: rtsp://username:password@ip:port/path")
    rtsp_url = input("> ").strip()
    
    if rtsp_url and cv2_ok:
        test_camera_connection(rtsp_url)
    elif rtsp_url:
        print("Cannot test camera - OpenCV not installed")
    else:
        print("Skipping camera test")
    
    # Summary
    print_header("Test Summary")
    
    all_ok = True
    
    if not (cv2_ok and numpy_ok and tesseract_ok):
        print("✗ Missing required Python packages")
        all_ok = False
    else:
        print("✓ All required Python packages installed")
    
    if not config_ok:
        print("✗ Configuration needs to be set up")
        all_ok = False
    else:
        print("✓ Configuration file found")
    
    print()
    if all_ok:
        print("✓ System appears ready to run!")
        print("\nTo start monitoring:")
        print("  python rainwater_monitor_refactored.py")
    else:
        print("✗ Please fix the issues above before running")
        print("\nRefer to README.md for detailed setup instructions")
    
    print()

if __name__ == "__main__":
    main()
