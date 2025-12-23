#!/bin/bash
# Installation script for Rainwater Monitoring System
# Run with: bash install.sh

set -e  # Exit on error

echo "========================================="
echo "Rainwater Monitoring System Installation"
echo "========================================="
echo ""

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if running on Raspberry Pi
if ! grep -q "Raspberry Pi" /proc/cpuinfo 2>/dev/null; then
    echo -e "${YELLOW}Warning: This doesn't appear to be a Raspberry Pi${NC}"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo -e "${GREEN}[1/6] Updating system packages...${NC}"
sudo apt update
sudo apt upgrade -y

echo -e "${GREEN}[2/6] Installing system dependencies...${NC}"
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    tesseract-ocr \
    libleptonica-dev \
    ffmpeg \
    vlc \
    libjpeg-dev \
    libtiff-dev \
    libpng-dev

echo -e "${GREEN}[3/6] Creating virtual environment...${NC}"
python3 -m venv ~/rainwater_env
source ~/rainwater_env/bin/activate

echo -e "${GREEN}[4/6] Installing Python packages...${NC}"
pip install --upgrade pip
pip install opencv-python numpy pytesseract

echo -e "${GREEN}[5/6] Setting up project directory...${NC}"
PROJECT_DIR="$HOME/rainwater_monitor"
mkdir -p "$PROJECT_DIR"
cd "$PROJECT_DIR"

# Copy files if they exist in current directory
if [ -f "rainwater_monitor_refactored.py" ]; then
    cp rainwater_monitor_refactored.py "$PROJECT_DIR/"
fi

if [ -f "config_template.py" ]; then
    cp config_template.py "$PROJECT_DIR/"
    if [ ! -f "config.py" ]; then
        cp config_template.py "$PROJECT_DIR/config.py"
        echo -e "${YELLOW}Created config.py - Please edit with your settings!${NC}"
    fi
fi

echo -e "${GREEN}[6/6] Verifying installation...${NC}"

# Check Tesseract
if command -v tesseract &> /dev/null; then
    echo -e "✓ Tesseract OCR: $(tesseract --version | head -n1)"
else
    echo -e "${RED}✗ Tesseract not found${NC}"
fi

# Check Python packages
python3 -c "import cv2; print('✓ OpenCV:', cv2.__version__)"
python3 -c "import numpy; print('✓ NumPy:', numpy.__version__)"
python3 -c "import pytesseract; print('✓ PyTesseract installed')"

echo ""
echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}Installation Complete!${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo "Next steps:"
echo "1. Edit configuration:"
echo "   nano $PROJECT_DIR/config.py"
echo ""
echo "2. Test the camera connection:"
echo "   vlc rtsp://admin:password@CAMERA_IP:554/cam/realmonitor?channel=1&subtype=0"
echo ""
echo "3. Run the monitoring system:"
echo "   source ~/rainwater_env/bin/activate"
echo "   cd $PROJECT_DIR"
echo "   python rainwater_monitor_refactored.py"
echo ""
echo "4. Set up automated scheduling (optional):"
echo "   crontab -e"
echo "   # Add: 0 */1 * * * $HOME/rainwater_env/bin/python $PROJECT_DIR/rainwater_monitor_refactored.py >> $PROJECT_DIR/monitor.log 2>&1"
echo ""
echo -e "${YELLOW}Important: Edit config.py with your camera and email settings before running!${NC}"
echo ""
