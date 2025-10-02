#!/bin/bash

# Enhanced Website Cloner - Linux Build Script
# This script builds the application for Linux systems

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "=========================================="
echo "  Enhanced Website Cloner - Linux Builder"
echo "=========================================="
echo -e "${NC}"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}ERROR: Python 3 is not installed${NC}"
    echo "Please install Python 3.8 or higher:"
    echo "  Ubuntu/Debian: sudo apt-get install python3 python3-pip python3-venv"
    echo "  CentOS/RHEL: sudo yum install python3 python3-pip"
    echo "  Arch: sudo pacman -S python python-pip"
    exit 1
fi

echo -e "${GREEN}[1/6] Python 3 detected successfully${NC}"

# Check if Chrome/Chromium is installed
if ! command -v google-chrome &> /dev/null && ! command -v chromium-browser &> /dev/null && ! command -v chromium &> /dev/null; then
    echo -e "${YELLOW}WARNING: Chrome/Chromium not detected${NC}"
    echo "Please install Chrome or Chromium:"
    echo "  Ubuntu/Debian: sudo apt-get install google-chrome-stable"
    echo "  or: sudo apt-get install chromium-browser"
    echo "  CentOS/RHEL: Install from Google Chrome website"
    echo "  Arch: sudo pacman -S chromium"
    echo ""
    read -p "Continue anyway? (y/n): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo -e "${GREEN}[2/6] Creating virtual environment...${NC}"
python3 -m venv build_env
source build_env/bin/activate

echo -e "${GREEN}[3/6] Installing required packages...${NC}"
pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller>=6.0.0 pillow>=10.0.0 webdriver-manager>=4.0.0

echo -e "${GREEN}[4/6] Building executable...${NC}"
echo "This may take several minutes..."

# Build with PyInstaller
pyinstaller --name="Enhanced-Website-Cloner" \
            --onefile \
            --windowed \
            --add-data="requirements.txt:." \
            --hidden-import=PIL \
            --hidden-import=customtkinter \
            --hidden-import=requests \
            --hidden-import=bs4 \
            --hidden-import=selenium \
            --hidden-import=selenium.webdriver \
            --hidden-import=selenium.webdriver.chrome.options \
            --hidden-import=selenium.webdriver.common.by \
            --hidden-import=selenium.webdriver.support \
            --hidden-import=webdriver_manager \
            --hidden-import=webdriver_manager.chrome \
            --collect-all=customtkinter \
            --collect-all=selenium \
            --collect-all=webdriver_manager \
            --clean \
            --noconfirm \
            enhanced_web_cloner.py

echo -e "${GREEN}[5/6] Creating AppImage structure...${NC}"

# Create AppDir structure
mkdir -p Enhanced-Website-Cloner.AppDir/usr/bin
mkdir -p Enhanced-Website-Cloner.AppDir/usr/share/applications
mkdir -p Enhanced-Website-Cloner.AppDir/usr/share/icons/hicolor/256x256/apps

# Copy files
cp dist/Enhanced-Website-Cloner Enhanced-Website-Cloner.AppDir/usr/bin/
chmod +x Enhanced-Website-Cloner.AppDir/usr/bin/Enhanced-Website-Cloner

# Create icon (simple text-based icon for compatibility)
echo "Creating application icon..."
python3 -c "
try:
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([20, 20, 236, 236], fill=(65, 105, 225, 255), outline=(0, 0, 0, 255), width=4)
    draw.rectangle([60, 110, 196, 130], fill=(255, 255, 255, 255))
    draw.rectangle([60, 140, 196, 160], fill=(255, 255, 255, 255))
    img.save('Enhanced-Website-Cloner.AppDir/enhanced-website-cloner.png')
    img.save('Enhanced-Website-Cloner.AppDir/usr/share/icons/hicolor/256x256/apps/enhanced-website-cloner.png')
    print('Icon created successfully')
except Exception as e:
    print(f'Could not create icon: {e}')
"

# Create .desktop file
cat > Enhanced-Website-Cloner.AppDir/enhanced-website-cloner.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=Enhanced Website Cloner
Comment=Professional website cloning tool with deep crawling capabilities
Exec=Enhanced-Website-Cloner
Icon=enhanced-website-cloner
Categories=Network;WebDevelopment;Utility;
Keywords=website;clone;download;scraper;
StartupNotify=true
EOF

cp Enhanced-Website-Cloner.AppDir/enhanced-website-cloner.desktop Enhanced-Website-Cloner.AppDir/usr/share/applications/

# Create AppRun script
cat > Enhanced-Website-Cloner.AppDir/AppRun << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
export PATH="$PATH:$APPDIR/usr/bin"
export LD_LIBRARY_PATH="$LD_LIBRARY_PATH:$APPDIR/usr/lib"
exec "$APPDIR/usr/bin/Enhanced-Website-Cloner" "$@"
EOF

chmod +x Enhanced-Website-Cloner.AppDir/AppRun

echo -e "${GREEN}[6/6] Creating AppImage...${NC}"

# Download appimagetool if it doesn't exist
if [ ! -f appimagetool-x86_64.AppImage ]; then
    echo "Downloading AppImageTool..."
    wget -q "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage"
    chmod +x appimagetool-x86_64.AppImage
fi

# Create AppImage
./appimagetool-x86_64.AppImage Enhanced-Website-Cloner.AppDir Enhanced-Website-Cloner-x86_64.AppImage

# Create installation instructions
cat > Installation_Instructions_Linux.txt << 'EOF'
Enhanced Website Cloner - Linux Installation Instructions
========================================================

REQUIREMENTS:
- Google Chrome or Chromium browser must be installed
- Linux (64-bit)
- Internet connection for website cloning

INSTALLATION OPTIONS:

Option 1 - AppImage (Recommended):
1. Make the AppImage executable: chmod +x Enhanced-Website-Cloner-x86_64.AppImage
2. Run directly: ./Enhanced-Website-Cloner-x86_64.AppImage
3. (Optional) Integrate with desktop: right-click → "Integrate and run"

Option 2 - Standalone Binary:
1. Copy the binary from dist/Enhanced-Website-Cloner to any location
2. Make it executable: chmod +x Enhanced-Website-Cloner
3. Run from terminal: ./Enhanced-Website-Cloner

USAGE:
1. Launch the application
2. Enter the complete URL of the website you want to clone
3. Choose an output directory where files will be saved
4. Click "Start Cloning" to begin the process
5. Wait for completion and use the preview options

FEATURES:
- Deep cloning of all website pages and internal links
- Automatic download of images, CSS, JavaScript, and media files
- ZIP archive creation for easy sharing and backup
- Built-in preview server for testing cloned websites
- Modern, user-friendly interface with dark/light themes
- Selenium-powered dynamic content loading

TROUBLESHOOTING:
- Ensure Chrome/Chromium is installed and in PATH
- For permission errors, check file permissions
- If GUI doesn't start, install required GUI libraries:
  Ubuntu/Debian: sudo apt-get install python3-tk
  CentOS/RHEL: sudo yum install tkinter
  Arch: sudo pacman -S tk

DEPENDENCIES:
The following packages should be installed on your system:
- google-chrome-stable OR chromium-browser OR chromium
- python3-tk (for GUI support)
- libgtk-3-0 (for modern GUI themes)

Contact: Visit the project repository for support and updates
EOF

# Cleanup
deactivate
echo "Cleaning up build environment..."
rm -rf build_env

# Check build results
echo ""
echo -e "${BLUE}=========================================="
echo "           BUILD COMPLETED!"
echo -e "==========================================${NC}"
echo ""

if [ -f "Enhanced-Website-Cloner-x86_64.AppImage" ]; then
    echo -e "${GREEN}✓ AppImage created: Enhanced-Website-Cloner-x86_64.AppImage${NC}"
fi

if [ -f "dist/Enhanced-Website-Cloner" ]; then
    echo -e "${GREEN}✓ Standalone binary: dist/Enhanced-Website-Cloner${NC}"
fi

echo -e "${GREEN}✓ Installation instructions: Installation_Instructions_Linux.txt${NC}"
echo ""
echo -e "${YELLOW}To run the AppImage:${NC}"
echo "  chmod +x Enhanced-Website-Cloner-x86_64.AppImage"
echo "  ./Enhanced-Website-Cloner-x86_64.AppImage"
echo ""
echo -e "${YELLOW}To run the standalone binary:${NC}"
echo "  chmod +x dist/Enhanced-Website-Cloner"
echo "  ./dist/Enhanced-Website-Cloner"
echo ""
echo -e "${BLUE}The application is ready for distribution!${NC}"