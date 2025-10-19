"""
Images to PDF conversion module using Pillow (PIL).
"""
import os
import logging
from PIL import Image

logger = logging.getLogger(__name__)


def convert_images_to_pdf(image_paths: list, output_path: str) -> bool:
    """
    Convert multiple images to a single PDF file.
    
    Args:
        image_paths: List of paths to image files (in order)
        output_path: Path where the PDF should be saved
        
    Returns:
        bool: True if conversion successful, False otherwise
    """
    if not image_paths:
        logger.error("No image files provided")
        return False
    
    if len(image_paths) < 1:
        logger.error("At least 1 image is required")
        return False
    
    try:
        logger.info(f"Starting images to PDF conversion with {len(image_paths)} images")
        
        # Open all images and convert to RGB
        images = []
        for img_path in image_paths:
            try:
                img = Image.open(img_path)
                
                # Convert to RGB if necessary (PDF requires RGB mode)
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                images.append(img)
                logger.info(f"Loaded image: {os.path.basename(img_path)} ({img.size[0]}x{img.size[1]})")
                
            except Exception as e:
                logger.error(f"Error loading image {img_path}: {str(e)}")
                continue
        
        if not images:
            logger.error("No valid images could be loaded")
            return False
        
        # Save the first image as PDF with remaining images appended
        first_image = images[0]
        remaining_images = images[1:] if len(images) > 1 else []
        
        if remaining_images:
            first_image.save(
                output_path,
                'PDF',
                resolution=300.0,  # 300 DPI
                save_all=True,
                append_images=remaining_images,
                quality=95
            )
        else:
            first_image.save(
                output_path,
                'PDF',
                resolution=300.0,
                quality=95
            )
        
        # Close all images
        for img in images:
            img.close()
        
        # Verify output file was created
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            output_size = os.path.getsize(output_path)
            logger.info(f"Images to PDF conversion successful: {output_path}")
            logger.info(f"Output size: {round(output_size / 1024 / 1024, 2)} MB")
            logger.info(f"Total images: {len(images)}")
            return True
        else:
            logger.error("Output PDF file was not created or is empty")
            return False
        
    except Exception as e:
        logger.error(f"Images to PDF conversion failed: {str(e)}")
        return False


def validate_image(file_path: str) -> bool:
    """
    Validate if file is a valid image.
    
    Args:
        file_path: Path to the image file
        
    Returns:
        bool: True if valid image, False otherwise
    """
    try:
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return False
            
        if os.path.getsize(file_path) == 0:
            logger.error(f"File is empty: {file_path}")
            return False
        
        # Try to open the image
        with Image.open(file_path) as img:
            img.verify()  # Verify it's a valid image
        
        # Re-open for format check (verify() closes the file)
        with Image.open(file_path) as img:
            # Check if it's a supported format
            if img.format not in ['JPEG', 'PNG', 'GIF', 'BMP', 'WEBP', 'TIFF']:
                logger.error(f"Unsupported image format: {img.format}")
                return False
        
        logger.info(f"Image validated successfully: {file_path}")
        return True
        
    except Exception as e:
        logger.error(f"Image validation failed for {file_path}: {str(e)}")
        return False


def get_image_info(file_path: str) -> dict:
    """
    Get information about an image file.
    
    Args:
        file_path: Path to the image file
        
    Returns:
        dict: Dictionary containing image information
    """
    try:
        if not validate_image(file_path):
            return {}
        
        with Image.open(file_path) as img:
            file_size = os.path.getsize(file_path)
            
            info = {
                'format': img.format,
                'mode': img.mode,
                'width': img.size[0],
                'height': img.size[1],
                'size_bytes': file_size,
                'size_mb': round(file_size / (1024 * 1024), 2),
            }
            
            return info
        
    except Exception as e:
        logger.error(f"Failed to get image info for {file_path}: {str(e)}")
        return {}
