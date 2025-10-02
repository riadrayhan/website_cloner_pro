import PyInstaller.__main__
import os
import sys
import subprocess
import requests
import zipfile
import shutil
from pathlib import Path

# Try to import PIL for icon creation
try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    print("Pillow library not found. Skipping icon creation. Please install with: pip install Pillow")
    PIL_AVAILABLE = False
    
def download_chromedriver():
    """Download ChromeDriver automatically using webdriver-manager."""
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        print("Attempting to download ChromeDriver...")
        driver_path = ChromeDriverManager().install()
        print(f"ChromeDriver installed at: {driver_path}")
        return os.path.dirname(driver_path)
    except Exception as e:
        print(f"Error downloading ChromeDriver: {e}")
        return None

def create_icon():
    """Create a simple icon file 'icon.ico' if it doesn't exist."""
    if not PIL_AVAILABLE:
        print("Pillow not available, skipping icon creation.")
        return
    
    # Check if the icon already exists
    if os.path.exists("icon.ico"):
        print("Icon 'icon.ico' already exists, skipping creation.")
        return

    try:
        size = (64, 64)
        img = Image.new("RGBA", size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Define a custom blue color
        blue_color = (65, 105, 225, 255)

        # Draw the main blue circle background
        draw.ellipse([4, 4, 60, 60], fill=blue_color, outline=(0, 0, 0, 255), width=2)

        # Load a font
        try:
            font = ImageFont.truetype("arial.ttf", 30)
        except IOError:
            print("Arial font not found, using default font.")
            font = ImageFont.load_default()

        # Draw a simple white web symbol
        draw.line([16, 32, 48, 32], fill=(255, 255, 255, 255), width=2)
        draw.line([16, 40, 48, 40], fill=(255, 255, 255, 255), width=2)

        # Calculate text position for "RWC"
        text = "RWC"
        try:
            # Use textbbox for modern PIL versions
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
        except AttributeError:
            # Fallback for older PIL versions
            text_width, text_height = draw.textsize(text, font=font)
        
        x = (size[0] - text_width) // 2
        y = ((size[1] - text_height) // 2) - 5

        # Draw the text in white
        draw.text((x, y), text, font=font, fill=(255, 255, 255, 255))
        
        # Save the image as an ICO file
        img.save("icon.ico", format="ICO", sizes=[(64, 64)])
        print("Icon 'icon.ico' created successfully.")
    except Exception as e:
        print(f"Error creating icon: {e}")

def build_executable():
    """Build the enhanced web cloner as a Windows executable."""
    print("Building Enhanced Website Cloner Executable...")
    print("=" * 50)
    
    # Create icon if it doesn't exist
    create_icon()
    
    # Download ChromeDriver
    driver_path = download_chromedriver()
    
    # PyInstaller arguments
    args = [
        'web-cloner.py',  # Your main Python file
        '--onefile',      # Create a single executable file
        '--windowed',     # Hide console window (GUI app)
        '--name=Enhanced-Website-Cloner',  # Name of the executable
        '--clean',        # Clean PyInstaller cache
        '--noconfirm',    # Overwrite output directory without confirmation
    ]
    
    # Add icon if it exists
    if os.path.exists("icon.ico"):
        args.extend(['--icon=icon.ico'])
    
    # Add ChromeDriver if downloaded
    if driver_path and os.path.exists(os.path.join(driver_path, "chromedriver.exe")):
        args.extend([f'--add-binary={os.path.join(driver_path, "chromedriver.exe")};.'])
    else:
        print("Warning: ChromeDriver not found. The application may not work correctly without it.")

    # Add hidden imports
    hidden_imports = [
        'PIL', 'PIL._tkinter_finder', 'customtkinter', 'requests', 'bs4',
        'selenium', 'selenium.webdriver', 'selenium.webdriver.chrome',
        'selenium.webdriver.chrome.options', 'selenium.webdriver.common.by',
        'selenium.webdriver.support', 'selenium.webdriver.support.ui',
        'selenium.webdriver.support.expected_conditions',
        'webdriver_manager', 'webdriver_manager.chrome'
    ]
    for lib in hidden_imports:
        args.append(f'--hidden-import={lib}')

    # Add collects
    collects = ['customtkinter', 'selenium', 'webdriver_manager']
    for lib in collects:
        args.append(f'--collect-all={lib}')

    # Run PyInstaller
    try:
        PyInstaller.__main__.run(args)
        print("\n" + "=" * 50)
        print("BUILD SUCCESSFUL!")
        print("=" * 50)
        print("Executable created: dist/Enhanced-Website-Cloner.exe")
        print("ChromeDriver included in the build" if driver_path else "ChromeDriver was not included.")
        print("\nThe executable is ready for distribution!")
        
        create_installer_info()
    except Exception as e:
        print(f"Build failed with error: {e}")
        return False
    
    return True

def create_installer_info():
    """Create installation instructions file."""
    info_content = """
Enhanced Website Cloner - Installation Instructions
=================================================

REQUIREMENTS:
- Google Chrome browser must be installed on the system
- Windows 10/11 (64-bit recommended)
- Internet connection for website cloning

INSTALLATION:
1. Copy Enhanced-Website-Cloner.exe to any folder
2. Run the executable (no installation required)

USAGE:
1. Enter the complete URL of the website you want to clone
2. Choose an output directory where files will be saved
3. Click "Start Cloning" to begin the process
4. Wait for completion and use the preview options

FEATURES:
- Deep cloning of all website pages and internal links
- Automatic download of images, CSS, JavaScript, and media files
- ZIP archive creation for easy sharing and backup
- Built-in preview server for testing cloned websites
- Modern, user-friendly interface with dark/light themes

TROUBLESHOOTING:
- If Chrome-related errors occur, ensure Chrome browser is installed
- For permission errors, run as administrator
- Antivirus software may flag the executable - add to exceptions if needed

Contact: Visit the project repository for support and updates
"""
    try:
        # Create 'dist' directory if it doesn't exist
        os.makedirs("dist", exist_ok=True)
        with open("dist/Installation_Instructions.txt", "w", encoding="utf-8") as f:
            f.write(info_content)
        print("Installation instructions created: dist/Installation_Instructions.txt")
    except Exception as e:
        print(f"Could not create installation instructions: {e}")

if __name__ == "__main__":
    success = build_executable()
    if success:
        input("\nPress Enter to exit...")
    else:
        input("\nBuild failed. Press Enter to exit...")