"""Utility functions for PDF ingestion."""

import os
from pathlib import Path
from typing import Optional


class FileValidator:
    """Validates uploaded files."""
    
    # Supported file extensions
    ALLOWED_EXTENSIONS = {'.pdf'}
    
    # Maximum file size (50MB default)
    MAX_FILE_SIZE_MB = 50
    MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
    
    @staticmethod
    def validate_file(filepath: str) -> tuple[bool, Optional[str]]:
        """Validate a file for processing.
        
        Args:
            filepath: Path to the file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        filepath_obj = Path(filepath)
        
        # Check if file exists
        if not filepath_obj.exists():
            return False, f"File does not exist: {filepath}"
        
        # Check if it's a file (not directory)
        if not filepath_obj.is_file():
            return False, f"Path is not a file: {filepath}"
        
        # Check file extension
        if filepath_obj.suffix.lower() not in FileValidator.ALLOWED_EXTENSIONS:
            return False, (
                f"Invalid file type: {filepath_obj.suffix}. "
                f"Allowed: {', '.join(FileValidator.ALLOWED_EXTENSIONS)}"
            )
        
        # Check file size
        try:
            file_size = filepath_obj.stat().st_size
            
            if file_size == 0:
                return False, "File is empty (0 bytes)"
            
            if file_size > FileValidator.MAX_FILE_SIZE_BYTES:
                size_mb = file_size / (1024 * 1024)
                return False, (
                    f"File too large: {size_mb:.2f}MB. "
                    f"Maximum allowed: {FileValidator.MAX_FILE_SIZE_MB}MB"
                )
        except Exception as e:
            return False, f"Cannot access file: {e}"
        
        return True, None
    
    @staticmethod
    def get_safe_filename(filename: str) -> str:
        """Get a safe version of filename for storage.
        
        Args:
            filename: Original filename
            
        Returns:
            Safe filename without path traversal
        """
        # Remove any directory components
        return Path(filename).name


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable form.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def ensure_directory(directory: str) -> Path:
    """Ensure directory exists, create if not.
    
    Args:
        directory: Path to directory
        
    Returns:
        Path object to directory
    """
    dir_path = Path(directory)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path
