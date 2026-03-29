from PIL import Image
import io
import os

def compress_image_to_target_size(input_path: str, output_path: str, target_size_bytes: int):
    img = Image.open(input_path)
    
    if img.mode in ('RGBA', 'LA', 'P'):
        img = img.convert('RGB')
    
    quality = 95
    min_quality = 10
    max_iterations = 20
    
    while quality >= min_quality:
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG', quality=quality, optimize=True)
        current_size = buffer.tell()
        
        if current_size <= target_size_bytes:
            with open(output_path, 'wb') as f:
                f.write(buffer.getvalue())
            return
        
        quality -= 5
    
    if current_size > target_size_bytes:
        width, height = img.size
        scale_factor = (target_size_bytes / current_size) ** 0.5
        new_width = int(width * scale_factor)
        new_height = int(height * scale_factor)
        
        img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        quality = 95
        while quality >= min_quality:
            buffer = io.BytesIO()
            img_resized.save(buffer, format='JPEG', quality=quality, optimize=True)
            current_size = buffer.tell()
            
            if current_size <= target_size_bytes:
                with open(output_path, 'wb') as f:
                    f.write(buffer.getvalue())
                return
            
            quality -= 5
    
    with open(output_path, 'wb') as f:
        f.write(buffer.getvalue())
