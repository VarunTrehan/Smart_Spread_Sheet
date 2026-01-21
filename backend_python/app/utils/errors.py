"""
Custom error classes for better error handling
"""


class ExcelProcessingError(Exception):
    """Base exception for Excel processing errors"""
    pass


class InvalidColumnError(ExcelProcessingError):
    """Raised when an invalid column is specified"""
    pass


class EmptyFileError(ExcelProcessingError):
    """Raised when file is empty or has no data"""
    pass


class InvalidOperationError(ExcelProcessingError):
    """Raised when an invalid operation is requested"""
    pass


class AIQueryParsingError(ExcelProcessingError):
    """Raised when AI cannot parse the user query"""
    pass
