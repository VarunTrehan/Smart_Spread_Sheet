"""
File validation utilities for Excel files
"""
from typing import Tuple
import os
from fastapi import UploadFile, HTTPException
from app.config import settings


def validate_excel_file(file: UploadFile) -> Tuple[bool, str]:
    """
    Validate uploaded Excel file
    
    Args:
        file: Uploaded file object
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check if file is provided
    if not file:
        return False, "No file provided"
    
    # Check file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.ALLOWED_EXTENSIONS:
        return False, f"Invalid file type. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
    
    # Check file content type (if available)
    if hasattr(file, 'content_type') and file.content_type:
        allowed_types = [
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",  # .xlsx
            "application/vnd.ms-excel",  # .xls
        ]
        if file.content_type not in allowed_types and "spreadsheet" not in file.content_type.lower():
            return False, "Invalid file content type"
    
    return True, ""


def validate_file_size(file_size: int) -> Tuple[bool, str]:
    """
    Validate file size
    
    Args:
        file_size: Size of file in bytes
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if file_size > settings.MAX_FILE_SIZE:
        max_size_mb = settings.MAX_FILE_SIZE / (1024 * 1024)
        return False, f"File size exceeds maximum allowed size of {max_size_mb}MB"
    
    return True, ""


async def save_uploaded_file(file: UploadFile, upload_dir: str) -> str:
    """
    Save uploaded file to disk
    
    Args:
        file: Uploaded file object
        upload_dir: Directory to save file
        
    Returns:
        Path to saved file
    """
    import aiofiles
    import uuid
    import os
    
    # Generate unique filename
    file_ext = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Save file
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    return file_path
