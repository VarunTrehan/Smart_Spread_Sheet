"""
Excel processing service
Handles all Excel file operations using pandas
"""
import pandas as pd
import numpy as np
import os
from typing import Dict, List, Any, Optional, Union
from app.utils.errors import (
    ExcelProcessingError,
    InvalidColumnError,
    EmptyFileError,
    InvalidOperationError
)


class ExcelService:
    """Service class for Excel operations"""
    
    def __init__(self, file_path: str):
        """
        Initialize Excel service with file path
        
        Args:
            file_path: Path to Excel file
        """
        self.file_path = file_path
        self.df = None
        self.sheet_name = None
        
    def load_file(self, sheet_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Load Excel file into DataFrame
        
        Args:
            sheet_name: Name of sheet to load (None for first sheet)
            
        Returns:
            Dictionary with file info
        """
        try:
            # Read Excel file
            excel_file = pd.ExcelFile(self.file_path)
            sheet_names = excel_file.sheet_names
            
            if not sheet_names:
                raise EmptyFileError("Excel file has no sheets")
            
            # Use first sheet if none specified
            if sheet_name is None:
                sheet_name = sheet_names[0]
            elif sheet_name not in sheet_names:
                raise ExcelProcessingError(f"Sheet '{sheet_name}' not found")
            
            self.sheet_name = sheet_name
            self.df = pd.read_excel(self.file_path, sheet_name=sheet_name)
            
            # Clean DataFrame - remove completely empty rows and columns
            self.df = self.df.dropna(how='all').dropna(axis=1, how='all')
            
            if self.df.empty:
                raise EmptyFileError("Excel file has no data")
            
            return {
                "sheet_names": sheet_names,
                "current_sheet": sheet_name,
                "rows": len(self.df),
                "columns": list(self.df.columns),
                "preview": self.df.head(10).to_dict(orient='records')
            }
            
        except EmptyFileError:
            raise
        except Exception as e:
            raise ExcelProcessingError(f"Error loading file: {str(e)}")
    
    def validate_column(self, column: str) -> None:
        """
        Validate column exists in DataFrame
        
        Args:
            column: Column name to validate
        """
        if self.df is None:
            raise ExcelProcessingError("File not loaded. Call load_file() first")
        
        if column not in self.df.columns:
            available = ", ".join(self.df.columns[:5])
            raise InvalidColumnError(
                f"Column '{column}' not found. Available columns: {available}..."
            )
    
    def _get_numeric_column(self, column: str) -> pd.Series:
        """
        Get numeric values from column
        
        Args:
            column: Column name
            
        Returns:
            Series with numeric values
        """
        self.validate_column(column)
        # Convert to numeric, coercing errors to NaN
        numeric_values = pd.to_numeric(self.df[column], errors='coerce')
        # Remove NaN values
        return numeric_values.dropna()
    
    def sum_column(self, column: str) -> float:
        """Calculate sum of column"""
        numeric_values = self._get_numeric_column(column)
        if len(numeric_values) == 0:
            return 0.0
        return float(numeric_values.sum())
    
    def average_column(self, column: str) -> float:
        """Calculate average of column"""
        numeric_values = self._get_numeric_column(column)
        if len(numeric_values) == 0:
            raise ExcelProcessingError(f"Column '{column}' has no numeric values")
        return float(numeric_values.mean())
    
    def min_column(self, column: str) -> float:
        """Find minimum value in column"""
        numeric_values = self._get_numeric_column(column)
        if len(numeric_values) == 0:
            raise ExcelProcessingError(f"Column '{column}' has no numeric values")
        return float(numeric_values.min())
    
    def max_column(self, column: str) -> float:
        """Find maximum value in column"""
        numeric_values = self._get_numeric_column(column)
        if len(numeric_values) == 0:
            raise ExcelProcessingError(f"Column '{column}' has no numeric values")
        return float(numeric_values.max())
    
    def count_column(self, column: Optional[str] = None) -> int:
        """
        Count rows or non-null values in column
        
        Args:
            column: Column name (None for total row count)
        """
        if self.df is None:
            raise ExcelProcessingError("File not loaded")
        
        if column is None:
            return len(self.df)
        
        self.validate_column(column)
        return int(self.df[column].notna().sum())
    
    def count_if(self, column: str, condition: str) -> int:
        """
        Count rows matching condition (e.g., ">50", "==100", "<0")
        
        Args:
            column: Column name
            condition: Condition string (e.g., ">50", "==100")
        """
        self.validate_column(column)
        numeric_values = self._get_numeric_column(column)
        
        try:
            # Evaluate condition safely
            condition_str = f"numeric_values {condition}"
            result = numeric_values[eval(condition_str, {"numeric_values": numeric_values})]
            return len(result)
        except Exception as e:
            raise InvalidOperationError(f"Invalid condition '{condition}': {str(e)}")
    
    def add_columns(self, columns: List[str]) -> float:
        """
        Add values from multiple columns row-wise
        
        Args:
            columns: List of column names
        """
        if len(columns) < 2:
            raise InvalidOperationError("At least 2 columns required for addition")
        
        for col in columns:
            self.validate_column(col)
        
        # Convert all columns to numeric
        numeric_dfs = [pd.to_numeric(self.df[col], errors='coerce') for col in columns]
        # Sum row-wise
        result = sum(numeric_dfs)
        return float(result.sum())
    
    def subtract_columns(self, column1: str, column2: str) -> float:
        """
        Subtract column2 from column1
        
        Args:
            column1: First column (minuend)
            column2: Second column (subtrahend)
        """
        self.validate_column(column1)
        self.validate_column(column2)
        
        col1_values = pd.to_numeric(self.df[column1], errors='coerce')
        col2_values = pd.to_numeric(self.df[column2], errors='coerce')
        
        result = col1_values - col2_values
        return float(result.sum())
    
    def vlookup(self, column: str, lookup_value: Any) -> Dict[str, Any]:
        """
        VLOOKUP equivalent - find row matching lookup value
        
        Args:
            column: Column to search in
            lookup_value: Value to search for
        """
        self.validate_column(column)
        
        # Find matching row
        match = self.df[self.df[column].astype(str) == str(lookup_value)]
        
        if match.empty:
            return {"found": False, "message": "Not found"}
        
        return {
            "found": True,
            "row": match.iloc[0].to_dict(),
            "row_index": int(match.index[0])
        }
    
    def match(self, column: str, lookup_value: Any) -> int:
        """
        Find index of first matching value (1-based)
        
        Args:
            column: Column to search in
            lookup_value: Value to search for
        """
        self.validate_column(column)
        
        try:
            idx = self.df[self.df[column].astype(str) == str(lookup_value)].index[0]
            return int(idx) + 1  # 1-based index
        except IndexError:
            return -1
    
    def get_cell_value(self, column: str, row_index: int) -> Any:
        """
        Get cell value at specific row and column
        
        Args:
            column: Column name
            row_index: Row index (0-based)
        """
        self.validate_column(column)
        
        if row_index < 0 or row_index >= len(self.df):
            raise ExcelProcessingError(f"Row index {row_index} out of range")
        
        return self.df.iloc[row_index][column]
    
    def custom_calculation(self, expression: str, column_mapping: Dict[str, str]) -> Any:
        """
        Perform custom calculation using expression
        
        Args:
            expression: Mathematical expression (e.g., "A + B", "A * 2")
            column_mapping: Mapping of variables to column names (e.g., {"A": "Revenue", "B": "Cost"})
        """
        # Replace column mappings in expression
        safe_expression = expression
        eval_dict = {}
        
        for var, col_name in column_mapping.items():
            self.validate_column(col_name)
            numeric_values = pd.to_numeric(self.df[col_name], errors='coerce')
            eval_dict[var] = numeric_values
        
        # Evaluate expression safely
        try:
            result = eval(expression, {"__builtins__": {}}, eval_dict)
            if isinstance(result, pd.Series):
                return float(result.sum())
            return float(result) if isinstance(result, (int, float, np.number)) else result
        except Exception as e:
            raise InvalidOperationError(f"Error evaluating expression '{expression}': {str(e)}")
    
    def process_operation(
        self,
        operation: str,
        columns: Optional[Union[str, List[str]]] = None,
        lookup_value: Optional[Any] = None,
        condition: Optional[str] = None,
        custom_expression: Optional[str] = None,
        column_mapping: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Process operation and return result
        
        Args:
            operation: Operation name (sum, average, min, max, count, etc.)
            columns: Column name(s)
            lookup_value: Value for lookup operations
            condition: Condition string for countif
            custom_expression: Custom calculation expression
            column_mapping: Column mapping for custom calculations
        """
        try:
            if operation == "sum":
                if isinstance(columns, list):
                    result = self.add_columns(columns)
                else:
                    result = self.sum_column(columns)
                    
            elif operation == "average":
                result = self.average_column(columns)
                
            elif operation == "min":
                result = self.min_column(columns)
                
            elif operation == "max":
                result = self.max_column(columns)
                
            elif operation == "count":
                result = self.count_column(columns)
                
            elif operation == "countif":
                result = self.count_if(columns, condition)
                
            elif operation == "add":
                if isinstance(columns, list):
                    result = self.add_columns(columns)
                else:
                    raise InvalidOperationError("Add operation requires list of columns")
                    
            elif operation == "subtract":
                if isinstance(columns, list) and len(columns) == 2:
                    result = self.subtract_columns(columns[0], columns[1])
                else:
                    raise InvalidOperationError("Subtract operation requires 2 columns")
                    
            elif operation == "vlookup":
                result = self.vlookup(columns, lookup_value)
                
            elif operation == "match":
                result = self.match(columns, lookup_value)
                
            elif operation == "cell":
                row_idx = int(lookup_value) if lookup_value else 0
                result = self.get_cell_value(columns, row_idx)
                
            elif operation == "custom":
                if not custom_expression or not column_mapping:
                    raise InvalidOperationError("Custom operation requires expression and column_mapping")
                result = self.custom_calculation(custom_expression, column_mapping)
                
            else:
                raise InvalidOperationError(f"Unknown operation: {operation}")
            
            return {
                "success": True,
                "result": result,
                "operation": operation,
                "columns": columns
            }
            
        except (InvalidColumnError, InvalidOperationError, ExcelProcessingError):
            raise
        except Exception as e:
            raise ExcelProcessingError(f"Error processing operation: {str(e)}")
    
    def save_result(self, output_path: str, result_data: Dict[str, Any]) -> str:
        """
        Save processed result to new Excel file
        
        Args:
            output_path: Path to save output file
            result_data: Result data to include
            
        Returns:
            Path to saved file
        """
        try:
            # Create a copy of the original DataFrame
            result_df = self.df.copy()
            
            # Create a new Excel writer
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # Write original data
                result_df.to_excel(writer, sheet_name='Data', index=False)
                
                # Create results sheet
                results_df = pd.DataFrame([{
                    "Operation": result_data.get("operation", ""),
                    "Columns": str(result_data.get("columns", "")),
                    "Result": str(result_data.get("result", ""))
                }])
                results_df.to_excel(writer, sheet_name='Results', index=False)
            
            return output_path
            
        except Exception as e:
            raise ExcelProcessingError(f"Error saving result file: {str(e)}")
