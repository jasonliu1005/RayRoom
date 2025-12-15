"""
Photo Editing Tool - Main Application
Photoshop-like interface with full-page canvas, zoom, pan, and floating panels
"""

from nicegui import ui
from photo_editor import PhotoEditor
from ui_components import (
    setup_styles,
    setup_zoom_pan_javascript,
    create_toolbar,
    create_canvas,
    create_denoise_panel,
    create_tools_panel
)


class PhotoEditorApp:
    """Main application class that coordinates UI and logic"""
    
    def __init__(self):
        self.editor = PhotoEditor()
        self.ui_elements = {}
        self.upload_element = None
        
    def update_image_display(self):
        """Update the canvas image display"""
        if self.editor.processed_image is not None:
            img_data = self.editor.numpy_to_base64(self.editor.processed_image)
            self.ui_elements['image_display'].source = img_data
            self.ui_elements['image_display'].set_visibility(True)
            self.update_transform()
    
    def update_transform(self):
        """Update CSS transform for zoom and pan"""
        if self.editor.processed_image is not None and self.ui_elements['image_display'].visible:
            transform = f'translate(calc(-50% + {self.editor.pan_x}px), calc(-50% + {self.editor.pan_y}px)) scale({self.editor.zoom_level})'
            self.ui_elements['image_display'].style(f'transform: {transform};')
    
    async def handle_upload(self, e):
        """Handle file upload - async to properly await file read"""
        try:
            # Read uploaded file - NiceGUI's read() is async for large files
            file_obj = e.file
            
            # Await the read() coroutine
            image_bytes = await file_obj.read()
            
            # Ensure we have bytes
            if not isinstance(image_bytes, bytes):
                raise ValueError(f"File content is not bytes, got {type(image_bytes)}")
            
            self.editor.original_image = self.editor.load_image_from_bytes(image_bytes)
            self.editor.processed_image = self.editor.original_image.copy()
            self.editor.zoom_level = 1.0
            self.editor.pan_x = 0.0
            self.editor.pan_y = 0.0
            
            # Update display
            self.update_image_display()
            self.ui_elements['zoom_label'].text = f'{int(self.editor.zoom_level * 100)}%'
            
            # Enable controls
            self.ui_elements['denoise_panel'].set_visibility(True)
            self.ui_elements['tools_panel'].set_visibility(True)
            self.ui_elements['download_button'].set_enabled(True)
            
            ui.notify('Photo loaded successfully!', type='positive')
        except Exception as ex:
            ui.notify(f'Error uploading image: {str(ex)}', type='negative')
            import traceback
            print(traceback.format_exc())
    
    def open_file(self):
        """Trigger file input click via JavaScript"""
        ui.run_javascript('''
            const input = document.querySelector('input[type="file"]');
            if (input) {
                input.click();
            }
        ''')
    
    def zoom_in(self):
        """Zoom in on the image"""
        self.editor.zoom_level = min(self.editor.zoom_level * 1.2, 10.0)
        self.ui_elements['zoom_label'].text = f'{int(self.editor.zoom_level * 100)}%'
        self.update_transform()
        # Sync with JavaScript
        ui.run_javascript(f'''
            if (typeof window.setZoomLevel === 'function') {{
                window.setZoomLevel({self.editor.zoom_level});
            }}
        ''')
    
    def zoom_out(self):
        """Zoom out on the image"""
        self.editor.zoom_level = max(self.editor.zoom_level / 1.2, 0.1)
        self.ui_elements['zoom_label'].text = f'{int(self.editor.zoom_level * 100)}%'
        self.update_transform()
        # Sync with JavaScript
        ui.run_javascript(f'''
            if (typeof window.setZoomLevel === 'function') {{
                window.setZoomLevel({self.editor.zoom_level});
            }}
        ''')
    
    def zoom_fit(self):
        """Fit image to viewport"""
        if self.editor.processed_image is not None:
            # Calculate fit zoom level
            container_width = 1920
            container_height = 1040  # 1080 - 40px toolbar
            self.editor.zoom_level = self.editor.calculate_fit_zoom(container_width, container_height)
            self.editor.pan_x = 0.0
            self.editor.pan_y = 0.0
            self.ui_elements['zoom_label'].text = f'{int(self.editor.zoom_level * 100)}%'
            self.update_transform()
            # Sync with JavaScript
            ui.run_javascript(f'''
                if (typeof window.setZoomLevel === 'function') {{
                    window.setZoomLevel({self.editor.zoom_level});
                }}
                if (typeof window.setPan === 'function') {{
                    window.setPan(0, 0);
                }}
            ''')
    
    def update_denoise(self):
        """Update denoise preview"""
        if self.editor.original_image is not None:
            self.editor.processed_image = self.editor.denoise_image(self.editor.original_image)
            self.update_image_display()
    
    def reset_denoise(self):
        """Reset to original image"""
        if self.editor.original_image is not None:
            self.editor.reset_to_original()
            # Reset sliders
            self.ui_elements['strength_slider'].value = 0
            self.ui_elements['template_slider'].value = 0
            self.ui_elements['search_slider'].value = 0
            self.update_image_display()
    
    def toggle_denoise_panel(self):
        """Toggle denoise panel visibility"""
        self.ui_elements['denoise_panel'].set_visibility(
            not self.ui_elements['denoise_panel'].visible
        )
    
    def download_image(self):
        """Download the processed image"""
        if self.editor.processed_image is not None:
            img_bytes = self.editor.numpy_to_bytes(self.editor.processed_image)
            ui.download(img_bytes, filename='edited_photo.png', media_type='image/png')
            ui.notify('Download started!', type='positive')
        else:
            ui.notify('No image to download', type='warning')
    
    def create_ui(self):
        """Create the complete UI"""
        # Setup styles and JavaScript
        setup_styles()
        setup_zoom_pan_javascript()
        
        # Create toolbar
        toolbar_elements = create_toolbar(
            on_open=self.open_file,
            on_zoom_in=self.zoom_in,
            on_zoom_out=self.zoom_out,
            on_zoom_fit=self.zoom_fit,
            on_save=self.download_image
        )
        self.ui_elements.update(toolbar_elements)
        
        # Create canvas
        canvas_elements = create_canvas()
        self.ui_elements.update(canvas_elements)
        
        # Create denoise panel
        denoise_elements = create_denoise_panel(
            editor=self.editor,
            on_update=self.update_denoise,
            on_reset=self.reset_denoise
        )
        self.ui_elements['denoise_panel'] = denoise_elements['panel']
        self.ui_elements['strength_slider'] = denoise_elements['strength_slider']
        self.ui_elements['template_slider'] = denoise_elements['template_slider']
        self.ui_elements['search_slider'] = denoise_elements['search_slider']
        
        # Create tools panel
        tools_elements = create_tools_panel(on_toggle_denoise=self.toggle_denoise_panel)
        self.ui_elements['tools_panel'] = tools_elements['panel']
        
        # Create upload element
        self.upload_element = ui.upload(
            on_upload=self.handle_upload,
            auto_upload=True,
            max_file_size=50 * 1024 * 1024  # 50MB
        ).props('accept="image/*,.heic,.heif"').style('display: none;')


def create_ui():
    """Main UI creation function"""
    app = PhotoEditorApp()
    app.create_ui()
    return app


if __name__ in {"__main__", "__mp_main__"}:
    create_ui()
    ui.run(title='Photo Editing Tool', port=8080, show=True, dark=True)
