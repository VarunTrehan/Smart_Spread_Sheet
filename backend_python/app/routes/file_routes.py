"""
File operations API routes
Handles Excel file upload, processing, and download
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from typing import Optional
import os
import uuid
import aiofiles

from app.services.excel_service import ExcelService
from app.ai.query_parser import query_parser
from app.models.schemas import (
    OperationRequest,
    OperationResponse,
    FileUploadResponse,
    FileInfoResponse,
    AIQueryRequest,
    ErrorResponse
)
from app.utils.file_validator import validate_excel_file, validate_file_size, save_uploaded_file
from app.utils.errors import (
    ExcelProcessingError,
    InvalidColumnError,
    EmptyFileError,
    InvalidOperationError,
    AIQueryParsingError
)
from app.config import settings

router = APIRouter()

# In-memory storage for file sessions (in production, use database or Redis)
file_sessions: dict = {}


@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload Excel file
    
    - **file**: Excel file (.xlsx or .xls)
    - Returns file_id to use for subsequent operations
    """
    try:
        # Validate file
        is_valid, error_msg = validate_excel_file(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Read file size
        content = await file.read()
        file_size = len(content)
        await file.seek(0)  # Reset file pointer
        
        # Validate file size
        is_valid_size, size_error = validate_file_size(file_size)
        if not is_valid_size:
            raise HTTPException(status_code=400, detail=size_error)
        
        # Save file
        file_path = await save_uploaded_file(file, settings.UPLOAD_DIR)
        
        # Generate file ID
        file_id = str(uuid.uuid4())
        
        # Initialize Excel service and load file
        excel_service = ExcelService(file_path)
        file_info = excel_service.load_file()
        
        # Store session
        file_sessions[file_id] = {
            "service": excel_service,
            "file_path": file_path,
            "original_filename": file.filename
        }
        
        return FileUploadResponse(
            success=True,
            message="File uploaded successfully",
            file_id=file_id,
            file_info=file_info
        )
        
    except EmptyFileError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")


@router.get("/info/{file_id}", response_model=FileInfoResponse)
async def get_file_info(file_id: str, sheet_name: Optional[str] = None):
    """
    Get file information and preview
    
    - **file_id**: File ID from upload endpoint
    - **sheet_name**: Optional sheet name to load
    """
    if file_id not in file_sessions:
        raise HTTPException(status_code=404, detail="File not found. Please upload file first.")
    
    try:
        excel_service = file_sessions[file_id]["service"]
        file_info = excel_service.load_file(sheet_name)
        
        return FileInfoResponse(**file_info)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading file: {str(e)}")


@router.post("/process/{file_id}", response_model=OperationResponse)
async def process_operation(file_id: str, request: OperationRequest):
    """
    Process Excel operation
    
    - **file_id**: File ID from upload endpoint
    - **operation**: Operation to perform (sum, average, min, max, count, add, subtract, etc.)
    - **columns**: Column name(s) for operation
    - **lookup_value**: Lookup value for vlookup/match operations
    - **condition**: Condition string for countif (e.g., '>50')
    - **sheet_name**: Optional sheet name
    """
    if file_id not in file_sessions:
        raise HTTPException(status_code=404, detail="File not found. Please upload file first.")
    
    try:
        excel_service = file_sessions[file_id]["service"]
        
        # Load sheet if specified
        if request.sheet_name:
            excel_service.load_file(request.sheet_name)
        
        # Process operation
        result = excel_service.process_operation(
            operation=request.operation,
            columns=request.columns,
            lookup_value=request.lookup_value,
            condition=request.condition,
            custom_expression=request.custom_expression,
            column_mapping=request.column_mapping
        )
        
        return OperationResponse(**result)
        
    except InvalidColumnError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidOperationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except EmptyFileError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ExcelProcessingError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing operation: {str(e)}")


@router.post("/ai-query/{file_id}", response_model=OperationResponse)
async def process_ai_query(file_id: str, request: AIQueryRequest):
    """
    Process natural language AI query
    
    - **file_id**: File ID from upload endpoint
    - **query**: Natural language query (e.g., "Find average of column A", "Add column B and C")
    - **sheet_name**: Optional sheet name
    """
    if file_id not in file_sessions:
        raise HTTPException(status_code=404, detail="File not found. Please upload file first.")
    
    try:
        excel_service = file_sessions[file_id]["service"]
        
        # Load sheet if specified
        if request.sheet_name:
            excel_service.load_file(request.sheet_name)
        
        # Get available columns
        file_info = excel_service.load_file(request.sheet_name) if request.sheet_name else None
        available_columns = excel_service.df.columns.tolist() if excel_service.df is not None else []
        
        # Parse AI query
        parsed = query_parser.parse_query(request.query, available_columns)
        
        # Extract operation details
        operation = parsed["operation"]
        columns = parsed.get("columns")
        lookup_value = parsed.get("lookup_value")
        condition = parsed.get("condition")
        
        # Handle subtract operation with column order
        if operation == "subtract" and isinstance(columns, list) and len(columns) == 2:
            if parsed.get("column_order") == "reversed":
                columns = [columns[1], columns[0]]  # Reverse order
        
        # Process operation
        result = excel_service.process_operation(
            operation=operation,
            columns=columns,
            lookup_value=lookup_value,
            condition=condition
        )
        
        # Add AI metadata
        result["ai_parsed"] = True
        result["original_query"] = request.query
        result["confidence"] = parsed.get("confidence", 0.8)
        
        return OperationResponse(**result)
        
    except AIQueryParsingError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidColumnError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidOperationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ExcelProcessingError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing AI query: {str(e)}")


@router.post("/download/{file_id}")
async def download_processed_file(file_id: str, request: OperationRequest):
    """
    Download processed Excel file with results
    
    - **file_id**: File ID from upload endpoint
    - **operation**: Operation to perform and include in result file
    - **columns**: Column name(s) for operation
    - Other parameters same as process endpoint
    """
    if file_id not in file_sessions:
        raise HTTPException(status_code=404, detail="File not found. Please upload file first.")
    
    try:
        excel_service = file_sessions[file_id]["service"]
        original_filename = file_sessions[file_id]["original_filename"]
        
        # Load sheet if specified
        if request.sheet_name:
            excel_service.load_file(request.sheet_name)
        
        # Process operation
        result = excel_service.process_operation(
            operation=request.operation,
            columns=request.columns,
            lookup_value=request.lookup_value,
            condition=request.condition,
            custom_expression=request.custom_expression,
            column_mapping=request.column_mapping
        )
        
        # Generate output filename
        base_name = os.path.splitext(original_filename)[0]
        output_filename = f"{base_name}_processed_{uuid.uuid4().hex[:8]}.xlsx"
        output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
        
        # Save result
        excel_service.save_result(output_path, result)
        
        # Return file for download
        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=output_filename
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating download file: {str(e)}")


@router.delete("/{file_id}")
async def delete_file(file_id: str):
    """
    Delete uploaded file and clear session
    
    - **file_id**: File ID from upload endpoint
    """
    if file_id not in file_sessions:
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        session = file_sessions[file_id]
        file_path = session["file_path"]
        
        # Delete file
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # Remove session
        del file_sessions[file_id]
        
        return {"success": True, "message": "File deleted successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting file: {str(e)}")


# Compatibility endpoint for existing frontend
@router.post("/process")
async def process_excel_compat(request: dict):
    """
    Compatibility endpoint for existing frontend
    Processes Excel data sent from frontend (not uploaded file)
    Accepts JSON body with: formula, column, lookupValue, fileName, fileData
    """
    try:
        # Extract parameters from request body
        formula = request.get("formula", "")
        column = request.get("column")
        lookupValue = request.get("lookupValue")
        fileName = request.get("fileName")
        fileData = request.get("fileData")
        
        if not fileData or not isinstance(fileData, list):
            raise HTTPException(status_code=400, detail="Invalid file data. fileData must be an array.")
        
        if not formula:
            raise HTTPException(status_code=400, detail="formula is required")
        
        import pandas as pd
        
        # Convert frontend data to DataFrame
        df = pd.DataFrame(fileData)
        
        if df.empty:
            raise HTTPException(status_code=400, detail="File data is empty")
        
        # Perform operation based on formula
        result = None
        
        if formula == "sum":
            if not column:
                raise HTTPException(status_code=400, detail="column is required for sum operation")
            if column not in df.columns:
                raise HTTPException(status_code=400, detail=f"Column '{column}' not found in data")
            numeric = pd.to_numeric(df[column], errors='coerce')
            result = float(numeric.sum())
            
        elif formula == "average":
            if not column:
                raise HTTPException(status_code=400, detail="column is required for average operation")
            if column not in df.columns:
                raise HTTPException(status_code=400, detail=f"Column '{column}' not found in data")
            numeric = pd.to_numeric(df[column], errors='coerce')
            numeric = numeric.dropna()
            if len(numeric) == 0:
                result = 0.0
            else:
                result = float(numeric.mean())
                
        elif formula == "max":
            if not column:
                raise HTTPException(status_code=400, detail="column is required for max operation")
            if column not in df.columns:
                raise HTTPException(status_code=400, detail=f"Column '{column}' not found in data")
            numeric = pd.to_numeric(df[column], errors='coerce')
            numeric = numeric.dropna()
            if len(numeric) == 0:
                result = None
            else:
                result = float(numeric.max())
                
        elif formula == "min":
            if not column:
                raise HTTPException(status_code=400, detail="column is required for min operation")
            if column not in df.columns:
                raise HTTPException(status_code=400, detail=f"Column '{column}' not found in data")
            numeric = pd.to_numeric(df[column], errors='coerce')
            numeric = numeric.dropna()
            if len(numeric) == 0:
                result = None
            else:
                result = float(numeric.min())
                
        elif formula == "count":
            result = len(df)
            
        elif formula == "countif":
            if not column:
                raise HTTPException(status_code=400, detail="column is required for countif operation")
            if not lookupValue:
                raise HTTPException(status_code=400, detail="lookupValue (condition) is required for countif operation")
            if column not in df.columns:
                raise HTTPException(status_code=400, detail=f"Column '{column}' not found in data")
            numeric = pd.to_numeric(df[column], errors='coerce')
            try:
                condition_result = numeric[eval(f"numeric {lookupValue}", {"numeric": numeric, "__builtins__": {}})]
                result = len(condition_result)
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Invalid condition '{lookupValue}': {str(e)}")
                
        elif formula == "vlookup":
            if not column:
                raise HTTPException(status_code=400, detail="column is required for vlookup operation")
            if not lookupValue:
                raise HTTPException(status_code=400, detail="lookupValue is required for vlookup operation")
            if column not in df.columns:
                raise HTTPException(status_code=400, detail=f"Column '{column}' not found in data")
            match = df[df[column].astype(str) == str(lookupValue)]
            if match.empty:
                result = "Not found"
            else:
                result = match.iloc[0].to_dict()
                
        elif formula == "match":
            if not column:
                raise HTTPException(status_code=400, detail="column is required for match operation")
            if not lookupValue:
                raise HTTPException(status_code=400, detail="lookupValue is required for match operation")
            if column not in df.columns:
                raise HTTPException(status_code=400, detail=f"Column '{column}' not found in data")
            idx = df[df[column].astype(str) == str(lookupValue)].index
            result = int(idx[0]) + 1 if len(idx) > 0 else -1
            
        elif formula == "cell":
            if not column:
                raise HTTPException(status_code=400, detail="column is required for cell operation")
            if lookupValue is None or lookupValue == "":
                raise HTTPException(status_code=400, detail="lookupValue (row number) is required for cell operation")
            if column not in df.columns:
                raise HTTPException(status_code=400, detail=f"Column '{column}' not found in data")
            try:
                row_idx = int(lookupValue)
                if 0 <= row_idx < len(df):
                    cell_value = df.iloc[row_idx][column]
                    # Convert numpy types to Python types
                    if pd.isna(cell_value):
                        result = None
                    elif isinstance(cell_value, (pd.Timestamp, pd.DatetimeTZDtype)):
                        result = str(cell_value)
                    else:
                        result = cell_value.item() if hasattr(cell_value, 'item') else cell_value
                else:
                    result = "Invalid row number"
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid row number: {lookupValue}")
        else:
            raise HTTPException(status_code=400, detail=f"Unknown formula: {formula}")
        
        return {"result": result}
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing: {str(e)}")
