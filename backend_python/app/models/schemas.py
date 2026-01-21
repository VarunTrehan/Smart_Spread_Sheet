"""
Pydantic schemas for API request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Union


class FileUploadResponse(BaseModel):
    """Response model for file upload"""
    success: bool
    message: str
    file_id: str
    file_info: Dict[str, Any]


class OperationRequest(BaseModel):
    """Request model for Excel operations"""
    operation: str = Field(..., description="Operation to perform (sum, average, min, max, count, etc.)")
    columns: Optional[Union[str, List[str]]] = Field(None, description="Column name(s) for operation")
    lookup_value: Optional[Any] = Field(None, description="Lookup value for vlookup/match operations")
    condition: Optional[str] = Field(None, description="Condition string for countif (e.g., '>50')")
    custom_expression: Optional[str] = Field(None, description="Custom calculation expression")
    column_mapping: Optional[Dict[str, str]] = Field(None, description="Column mapping for custom calculations")
    sheet_name: Optional[str] = Field(None, description="Sheet name (if not provided, first sheet is used)")


class AIQueryRequest(BaseModel):
    """Request model for AI natural language query"""
    query: str = Field(..., description="Natural language query (e.g., 'Find average of column A')")
    sheet_name: Optional[str] = Field(None, description="Sheet name (if not provided, first sheet is used)")


class OperationResponse(BaseModel):
    """Response model for operation results"""
    success: bool
    result: Any
    operation: str
    columns: Optional[Union[str, List[str]]] = None
    message: Optional[str] = None


class FileInfoResponse(BaseModel):
    """Response model for file information"""
    sheet_names: List[str]
    current_sheet: str
    rows: int
    columns: List[str]
    preview: List[Dict[str, Any]]


class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    error: str
    detail: Optional[str] = None
