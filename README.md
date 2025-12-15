# Photo Editing Tool

A web-based photo editing tool built with NiceGUI and OpenCV. This tool provides a clean, extensible interface for photo editing with real-time preview capabilities.

## Features

- **Upload & Download**: Upload photos and download edited versions
- **Format Support**: Supports common image formats (JPEG, PNG, etc.) and HEIC/HEIF format
- **Denoise Function**: Advanced denoising using OpenCV's fastNlMeansDenoisingColored algorithm
- **Real-time Preview**: See changes instantly with side-by-side original/processed preview
- **Adjustable Parameters**: Control denoise strength, template window size, and search window size
- **Photoshop-like Interface**: Full-page canvas with zoom, pan, and floating panels
- **Extensible Architecture**: Easy to add more photo editing features

## Installation

1. Install Python 3.8 or higher

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the application:
```bash
python app.py
```

2. Open your browser and navigate to `http://localhost:8080`

3. Upload a photo using the upload button

4. Adjust denoise parameters using the sliders

5. Preview the results in real-time

6. Download the edited photo when satisfied

## Denoise Parameters

- **Denoise Strength**: Controls the amount of denoising (1-30). Higher values remove more noise but may blur details.
- **Template Window Size**: Size of the template patch used for denoising (3-15, odd numbers only)
- **Search Window Size**: Size of the search window for finding similar patches (7-35, odd numbers only)

## Architecture

The application is structured for easy expansion:

- `PhotoEditor` class: Core image processing logic
- Modular UI components: Easy to add new editing features
- Separation of concerns: Image processing, UI, and file handling are separated

## Adding New Features

To add new photo editing features:

1. Add new methods to the `PhotoEditor` class for image processing
2. Create UI controls in the `create_ui()` function
3. Connect controls to processing methods with real-time preview updates

Example features that can be easily added:
- Brightness/Contrast adjustment
- Color correction
- Filters and effects
- Crop and resize
- Rotate and flip
- And more...

## Requirements

- Python 3.8+
- nicegui>=1.4.0
- opencv-python>=4.8.0
- numpy>=1.24.0
- Pillow>=10.0.0
- pillow-heif>=0.13.0 (for HEIC/HEIF format support)

**Note**: On some systems, pillow-heif may require additional system libraries. For macOS, you may need to install libheif via Homebrew:
```bash
brew install libheif
```

## License

This project is open source and available for use and modification.


