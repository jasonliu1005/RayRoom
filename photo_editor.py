"""
Core photo editing logic and image processing
"""

import cv2
import numpy as np
from PIL import Image
import io
import base64
from typing import Optional

# Register HEIF opener for HEIC support
try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
    HEIF_SUPPORT = True
except ImportError:
    HEIF_SUPPORT = False
    print("Warning: pillow-heif not available. HEIC format support disabled.")


class PhotoEditor:
    """Main photo editing application class"""
    
    def __init__(self):
        self.original_image: Optional[np.ndarray] = None
        self.processed_image: Optional[np.ndarray] = None
        self.denoise_strength: int = 0
        self.denoise_template_size: int = 0
        self.denoise_search_size: int = 0
        self.zoom_level: float = 1.0
        self.pan_x: float = 0.0
        self.pan_y: float = 0.0
        
    def load_image_from_bytes(self, image_bytes: bytes) -> np.ndarray:
        """
        Load image from bytes and convert to OpenCV format.
        Supports common formats (JPEG, PNG, etc.) via OpenCV and HEIC via PIL.
        """
        # First, try OpenCV for common formats (JPEG, PNG, etc.)
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is not None:
            return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # If OpenCV fails, try PIL (which supports HEIC via pillow-heif)
        try:
            pil_image = Image.open(io.BytesIO(image_bytes))
            # Convert PIL image to RGB if needed (handles RGBA, P, etc.)
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            # Convert PIL Image to numpy array
            img_array = np.array(pil_image)
            return img_array
        except Exception as e:
            raise ValueError(f"Could not decode image. OpenCV and PIL both failed. Error: {str(e)}")
    
    def denoise_image(self, image: np.ndarray) -> np.ndarray:
        """Apply denoising to the image using OpenCV's fastNlMeansDenoisingColored"""
        if image is None:
            return None
        
        # If all parameters are 0, return original image
        if self.denoise_strength == 0:
            return image.copy()
        
        # Convert RGB to BGR for OpenCV processing
        img_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        # Use default values if parameters are 0
        template_size = self.denoise_template_size if self.denoise_template_size > 0 else 7
        search_size = self.denoise_search_size if self.denoise_search_size > 0 else 21
        
        # Apply denoising
        denoised = cv2.fastNlMeansDenoisingColored(
            img_bgr,
            None,
            h=self.denoise_strength,
            hColor=self.denoise_strength,
            templateWindowSize=template_size,
            searchWindowSize=search_size
        )
        
        # Convert back to RGB
        return cv2.cvtColor(denoised, cv2.COLOR_BGR2RGB)
    
    def numpy_to_base64(self, image: np.ndarray) -> str:
        """Convert numpy array image to base64 string for display"""
        if image is None:
            return ""
        
        # Convert to PIL Image
        pil_image = Image.fromarray(image)
        
        # Convert to bytes
        buffer = io.BytesIO()
        pil_image.save(buffer, format='PNG')
        img_bytes = buffer.getvalue()
        
        # Encode to base64
        img_base64 = base64.b64encode(img_bytes).decode('utf-8')
        return f"data:image/png;base64,{img_base64}"
    
    def numpy_to_bytes(self, image: np.ndarray, format: str = 'PNG') -> bytes:
        """Convert numpy array image to bytes for download"""
        if image is None:
            return b""
        
        pil_image = Image.fromarray(image)
        buffer = io.BytesIO()
        pil_image.save(buffer, format=format)
        return buffer.getvalue()
    
    def reset_to_original(self):
        """Reset processed image to original"""
        if self.original_image is not None:
            self.processed_image = self.original_image.copy()
            self.denoise_strength = 0
            self.denoise_template_size = 0
            self.denoise_search_size = 0
    
    def calculate_fit_zoom(self, container_width: int, container_height: int) -> float:
        """Calculate zoom level to fit image in container"""
        if self.processed_image is None:
            return 1.0
        
        img_height, img_width = self.processed_image.shape[:2]
        zoom_w = container_width / img_width
        zoom_h = container_height / img_height
        return min(zoom_w, zoom_h, 1.0) * 0.9  # 90% to add some padding

