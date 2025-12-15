"""
UI components for the photo editing application
"""

from nicegui import ui
from typing import Callable, Optional
import threading


def create_toolbar(
    on_open: Callable,
    on_zoom_in: Callable,
    on_zoom_out: Callable,
    on_zoom_fit: Callable,
    on_save: Callable,
    zoom_label_ref: Optional[ui.label] = None
) -> dict:
    """Create the top toolbar with controls"""
    with ui.element('div').classes('toolbar'):
        upload_button = ui.button('Open', icon='folder_open').props('flat dense').classes('text-white')
        
        with ui.row().classes('gap-2'):
            zoom_out_btn = ui.button('−', icon='remove').props('flat dense').classes('text-white')
            zoom_label = ui.label('100%').classes('text-white text-caption')
            zoom_in_btn = ui.button('+', icon='add').props('flat dense').classes('text-white')
            zoom_fit_btn = ui.button('Fit', icon='fit_screen').props('flat dense').classes('text-white')
        
        download_button = ui.button('Save', icon='save').props('flat dense').classes('text-white ml-auto')
        download_button.set_enabled(False)
    
    # Connect handlers
    upload_button.on('click', on_open)
    zoom_in_btn.on('click', on_zoom_in)
    zoom_out_btn.on('click', on_zoom_out)
    zoom_fit_btn.on('click', on_zoom_fit)
    download_button.on('click', on_save)
    
    return {
        'upload_button': upload_button,
        'zoom_in_btn': zoom_in_btn,
        'zoom_out_btn': zoom_out_btn,
        'zoom_fit_btn': zoom_fit_btn,
        'zoom_label': zoom_label,
        'download_button': download_button
    }


def create_canvas() -> dict:
    """Create the main canvas container for image display"""
    with ui.element('div').classes('canvas-container') as canvas_container:
        canvas_container.style('padding-top: 40px;')
        
        canvas_div = ui.element('div').style('''
            position: absolute;
            top: 40px;
            left: 0;
            width: 100%;
            height: calc(100% - 40px);
            overflow: hidden;
            cursor: grab;
        ''')
        
        image_display = ui.image('').style('''
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%) scale(1);
            max-width: none;
            max-height: none;
            user-select: none;
            pointer-events: auto;
        ''').props('id="canvas-image"')
        image_display.set_visibility(False)
    
    return {
        'canvas_container': canvas_container,
        'canvas_div': canvas_div,
        'image_display': image_display
    }


def create_denoise_panel(
    editor,
    on_update: Callable,
    on_reset: Callable
) -> dict:
    """Create the floating denoise control panel"""
    with ui.card().classes('floating-panel').style('top: 50px; right: 20px; width: 300px;') as denoise_panel:
        denoise_panel.set_visibility(False)
        
        with ui.card_section():
            ui.label('Denoise').classes('text-h6 text-white')
        
        with ui.card_section():
            # Shared debounce timer
            update_timer = [None]  # Use list to allow modification in nested functions
            
            def debounced_update():
                """Schedule update after user stops sliding"""
                # Cancel previous timer if exists
                if update_timer[0] is not None:
                    update_timer[0].cancel()
                # Create new timer
                update_timer[0] = threading.Timer(0.3, on_update)  # 300ms delay
                update_timer[0].start()
            
            # Denoise strength
            strength_label = ui.label(f'Strength: {editor.denoise_strength}').classes('text-white text-caption')
            strength_slider = ui.slider(min=0, max=30, step=1, value=editor.denoise_strength).classes('w-full').style('width: 100%; min-width: 100%;')
            
            def on_strength_change(e):
                editor.denoise_strength = e.args
                strength_label.text = f'Strength: {editor.denoise_strength}'
                debounced_update()
            
            strength_slider.on('update:model-value', on_strength_change)
            
            # Template window size
            template_label = ui.label(f'Template: {editor.denoise_template_size}').classes('text-white text-caption q-mt-md')
            template_slider = ui.slider(min=0, max=15, step=1, value=editor.denoise_template_size).classes('w-full').style('width: 100%; min-width: 100%;')
            
            def on_template_change(e):
                editor.denoise_template_size = e.args
                template_label.text = f'Template: {editor.denoise_template_size}'
                debounced_update()
            
            template_slider.on('update:model-value', on_template_change)
            
            # Search window size
            search_label = ui.label(f'Search: {editor.denoise_search_size}').classes('text-white text-caption q-mt-md')
            search_slider = ui.slider(min=0, max=35, step=1, value=editor.denoise_search_size).classes('w-full').style('width: 100%; min-width: 100%;')
            
            def on_search_change(e):
                editor.denoise_search_size = e.args
                search_label.text = f'Search: {editor.denoise_search_size}'
                debounced_update()
            
            search_slider.on('update:model-value', on_search_change)
            
            # Reset button
            reset_btn = ui.button('Reset', on_click=on_reset).classes('q-mt-md w-full').props('flat')
    
    return {
        'panel': denoise_panel,
        'strength_slider': strength_slider,
        'template_slider': template_slider,
        'search_slider': search_slider,
        'reset_btn': reset_btn
    }


def create_tools_panel(on_toggle_denoise: Callable) -> dict:
    """Create the floating tools panel"""
    with ui.card().classes('floating-panel').style('top: 50px; left: 20px; width: 60px;') as tools_panel:
        tools_panel.set_visibility(False)
        
        with ui.column().classes('gap-2'):
            denoise_tool = ui.button('', icon='blur_on').props('flat round').classes('w-full')
            denoise_tool.on('click', on_toggle_denoise)
    
    return {
        'panel': tools_panel,
        'denoise_tool': denoise_tool
    }


def setup_styles():
    """Setup CSS styles for the application"""
    ui.add_head_html('''
        <style>
            body {
                background-color: #2b2b2b;
                color: #e0e0e0;
                margin: 0;
                padding: 0;
                overflow: hidden;
            }
            .canvas-container {
                position: relative;
                width: 100vw;
                height: 100vh;
                overflow: hidden;
                background: #1e1e1e;
                background-image: 
                    linear-gradient(45deg, #2a2a2a 25%, transparent 25%),
                    linear-gradient(-45deg, #2a2a2a 25%, transparent 25%),
                    linear-gradient(45deg, transparent 75%, #2a2a2a 75%),
                    linear-gradient(-45deg, transparent 75%, #2a2a2a 75%);
                background-size: 20px 20px;
                background-position: 0 0, 0 10px, 10px -10px, -10px 0px;
            }
            .floating-panel {
                position: fixed;
                background: rgba(40, 40, 40, 0.95);
                border: 1px solid #555;
                border-radius: 4px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
                z-index: 1000;
            }
            .toolbar {
                position: fixed;
                top: 0;
                left: 0;
                right: 0;
                height: 40px;
                background: #2b2b2b;
                border-bottom: 1px solid #555;
                z-index: 1001;
                display: flex;
                align-items: center;
                padding: 0 10px;
                gap: 10px;
            }
            .floating-panel .q-slider {
                width: 100% !important;
                min-width: 100% !important;
            }
            .floating-panel .q-slider__track-container {
                width: 100% !important;
            }
        </style>
    ''')


def setup_zoom_pan_javascript():
    """Setup JavaScript for zoom and pan functionality"""
    ui.add_head_html('''
        <script>
            let isDragging = false;
            let lastX = 0;
            let lastY = 0;
            let panX = 0;
            let panY = 0;
            let zoomLevel = 1.0;
            
            function updateImageTransform() {
                const img = document.getElementById('canvas-image') || 
                           document.querySelector('img[src*="data:image"]');
                if (img) {
                    const transform = `translate(calc(-50% + ${panX}px), calc(-50% + ${panY}px)) scale(${zoomLevel})`;
                    img.style.transform = transform;
                    img.style.cursor = isDragging ? 'grabbing' : 'grab';
                }
            }
            
            function setupCanvasEvents() {
                const canvas = document.querySelector('.canvas-container > div');
                if (!canvas) return;
                
                canvas.addEventListener('mousedown', (e) => {
                    const img = document.getElementById('canvas-image');
                    if (img && (e.target === img || img.contains(e.target))) {
                        isDragging = true;
                        lastX = e.clientX;
                        lastY = e.clientY;
                        canvas.style.cursor = 'grabbing';
                        e.preventDefault();
                    }
                });
                
                canvas.addEventListener('mousemove', (e) => {
                    if (isDragging) {
                        panX += (e.clientX - lastX);
                        panY += (e.clientY - lastY);
                        lastX = e.clientX;
                        lastY = e.clientY;
                        updateImageTransform();
                        // Update Python state
                        if (window.updatePanZoom) {
                            window.updatePanZoom(panX, panY, zoomLevel);
                        }
                    }
                });
                
                canvas.addEventListener('mouseup', () => {
                    isDragging = false;
                    canvas.style.cursor = 'grab';
                });
                
                canvas.addEventListener('mouseleave', () => {
                    isDragging = false;
                    canvas.style.cursor = 'grab';
                });
                
                canvas.addEventListener('wheel', (e) => {
                    e.preventDefault();
                    const delta = e.deltaY;
                    if (delta < 0) {
                        zoomLevel = Math.min(zoomLevel * 1.1, 10.0);
                    } else {
                        zoomLevel = Math.max(zoomLevel / 1.1, 0.1);
                    }
                    updateImageTransform();
                    // Update Python state
                    if (window.updatePanZoom) {
                        window.updatePanZoom(panX, panY, zoomLevel);
                    }
                    if (window.updateZoomLabel) {
                        window.updateZoomLabel(Math.round(zoomLevel * 100));
                    }
                });
            }
            
            // Setup when DOM is ready
            if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', setupCanvasEvents);
            } else {
                setupCanvasEvents();
            }
            
            // Re-setup after dynamic content loads
            setTimeout(setupCanvasEvents, 1000);
            
            // Functions to sync with Python
            window.setZoomLevel = function(zoom) {
                zoomLevel = zoom;
                updateImageTransform();
            };
            
            window.setPan = function(x, y) {
                panX = x;
                panY = y;
                updateImageTransform();
            };
        </script>
    ''')

