# Web Cloner - Build Instructions

## Building the Executable

### Method 1: Using the Batch File (Windows)
1. Double-click `build_exe.bat`
2. Wait for the build process to complete
3. Find `WebCloner.exe` in the `dist` folder

### Method 2: Manual Build
1. Install Python 3.8 or higher
2. Install required packages:
   \`\`\`
   pip install -r requirements-full.txt
   \`\`\`
3. Run the build script:
   \`\`\`
   python build_exe.py
   \`\`\`
4. The executable will be created in the `dist` folder

## Features

### Improved Image Handling
- **Data URI Support**: Converts inline base64 images to actual files
- **Better CSS Processing**: Enhanced regex patterns for extracting image URLs from CSS
- **Cross-reference Resolution**: Properly handles images referenced in stylesheets
- **Asset Organization**: Creates an `assets` folder for converted data URIs

### Enhanced Cloning Capabilities
- **Full Site Cloning**: Option to clone all internal pages
- **Resource Management**: Better handling of CSS, JS, and image files
- **Relative Path Conversion**: Properly converts absolute URLs to relative paths
- **Error Handling**: Improved error handling and progress reporting

### User Interface Improvements
- **Modern Design**: Dark/light theme toggle
- **Progress Tracking**: Real-time progress with detailed statistics
- **Preview Options**: Built-in local server for previewing cloned sites
- **Cancellation Support**: Ability to cancel long-running operations

## Troubleshooting

### Common Issues
1. **Missing Dependencies**: Make sure all packages in `requirements-full.txt` are installed
2. **Antivirus Warnings**: Some antivirus software may flag the executable as suspicious (false positive)
3. **Large File Sizes**: The executable includes all dependencies, so it may be 50-100MB

### Image Issues Fixed
- Data URIs are now properly converted to files
- CSS background images are correctly extracted and downloaded
- Inline styles with image references are processed
- Better handling of relative image paths

## Usage
1. Run `WebCloner.exe`
2. Enter the website URL you want to clone
3. Choose your options (include images, create ZIP, clone all pages)
4. Click "Start Cloning"
5. Preview the result in your browser or file explorer
