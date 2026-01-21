"""
AI Query Parser
Converts natural language queries into Excel operations
Uses rule-based NLP and intent classification
"""
import re
from typing import Dict, List, Optional, Tuple, Any
from app.utils.errors import AIQueryParsingError


class QueryParser:
    """Parses natural language queries into structured operations"""
    
    # Operation keywords mapping
    OPERATION_KEYWORDS = {
        "sum": ["sum", "total", "add up", "sum up", "calculate sum", "get sum"],
        "average": ["average", "mean", "avg", "calculate average", "find average"],
        "min": ["minimum", "min", "lowest", "smallest", "find minimum", "get min"],
        "max": ["maximum", "max", "highest", "largest", "find maximum", "get max"],
        "count": ["count", "number of", "how many", "total count", "count all"],
        "subtract": ["subtract", "minus", "subtraction", "difference", "deduct"],
        "add": ["add", "addition", "plus", "combine", "sum of"],
        "vlookup": ["find", "lookup", "search", "vlookup", "look up"],
        "match": ["match", "find position", "index of"],
    }
    
    # Column reference patterns
    COLUMN_PATTERNS = [
        r'column\s+([A-Z]+)',  # "column A", "column B"
        r'([A-Z]+)\s+column',  # "A column", "B column"
        r'\b([A-Z])\b',        # Single letter "A", "B"
        r'column\s+(\d+)',     # "column 1", "column 2"
    ]
    
    def __init__(self):
        """Initialize query parser"""
        self.column_names_cache = []  # Cache for available column names
    
    def set_available_columns(self, columns: List[str]) -> None:
        """
        Set available column names for better matching
        
        Args:
            columns: List of available column names
        """
        self.column_names_cache = columns
    
    def _normalize_query(self, query: str) -> str:
        """
        Normalize query for processing
        
        Args:
            query: Original query string
            
        Returns:
            Normalized query
        """
        # Convert to lowercase
        query = query.lower().strip()
        # Remove extra whitespace
        query = re.sub(r'\s+', ' ', query)
        # Remove punctuation except operators
        query = re.sub(r'[^\w\s+\-*/>=<]', ' ', query)
        return query
    
    def _detect_operation(self, query: str) -> Optional[str]:
        """
        Detect operation from query
        
        Args:
            query: Normalized query string
            
        Returns:
            Operation name or None
        """
        query_lower = query.lower()
        
        # Check each operation
        for operation, keywords in self.OPERATION_KEYWORDS.items():
            for keyword in keywords:
                if keyword in query_lower:
                    return operation
        
        return None
    
    def _extract_column_names(self, query: str) -> List[str]:
        """
        Extract column names from query
        
        Args:
            query: Query string
            
        Returns:
            List of extracted column names/identifiers
        """
        columns = []
        
        # Try to match column references (A, B, C, etc.)
        for pattern in self.COLUMN_PATTERNS:
            matches = re.findall(pattern, query, re.IGNORECASE)
            columns.extend(matches)
        
        # Try to match actual column names from cache
        query_lower = query.lower()
        for col_name in self.column_names_cache:
            col_lower = col_name.lower()
            # Check if column name appears in query
            if col_lower in query_lower or query_lower in col_lower:
                # Extract the part that matches
                if col_name not in columns:
                    columns.append(col_name)
        
        # Try to extract quoted strings (might be column names)
        quoted = re.findall(r'"([^"]+)"|\'([^\']+)\'', query)
        for match in quoted:
            col = match[0] or match[1]
            if col and col not in columns:
                columns.append(col)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_columns = []
        for col in columns:
            col_key = col.lower()
            if col_key not in seen:
                seen.add(col_key)
                unique_columns.append(col)
        
        return unique_columns
    
    def _extract_numbers(self, query: str) -> List[float]:
        """
        Extract numeric values from query
        
        Args:
            query: Query string
            
        Returns:
            List of extracted numbers
        """
        # Find all numbers (integers and decimals)
        numbers = re.findall(r'-?\d+\.?\d*', query)
        return [float(n) for n in numbers]
    
    def _extract_condition(self, query: str) -> Optional[str]:
        """
        Extract condition from query (for COUNTIF operations)
        
        Args:
            query: Query string
            
        Returns:
            Condition string or None
        """
        # Patterns for conditions
        condition_patterns = [
            r'(>|>=|==|!=|<|<=)\s*(\d+\.?\d*)',  # ">50", ">= 100"
            r'greater\s+than\s+(\d+\.?\d*)',      # "greater than 50"
            r'less\s+than\s+(\d+\.?\d*)',         # "less than 50"
            r'equal\s+to\s+(\d+\.?\d*)',          # "equal to 100"
        ]
        
        for pattern in condition_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                if len(match.groups()) == 2:
                    return f"{match.group(1)}{match.group(2)}"
                elif len(match.groups()) == 1:
                    op = ">" if "greater" in pattern else "<" if "less" in pattern else "=="
                    return f"{op}{match.group(1)}"
        
        return None
    
    def _map_column_letters_to_names(self, columns: List[str], available_columns: List[str]) -> List[str]:
        """
        Map column letters (A, B, C) to actual column names
        
        Args:
            columns: List of column identifiers (letters or names)
            available_columns: List of actual column names in the file
            
        Returns:
            List of mapped column names
        """
        mapped = []
        
        for col in columns:
            # If it's a single letter (A-Z), convert to index
            if len(col) == 1 and col.isalpha() and col.isupper():
                col_index = ord(col) - ord('A')
                if 0 <= col_index < len(available_columns):
                    mapped.append(available_columns[col_index])
                else:
                    mapped.append(col)  # Keep as-is if out of range
            elif col in available_columns:
                mapped.append(col)
            else:
                # Try fuzzy match
                col_lower = col.lower()
                for avail_col in available_columns:
                    if col_lower in avail_col.lower() or avail_col.lower() in col_lower:
                        mapped.append(avail_col)
                        break
                else:
                    mapped.append(col)  # Keep original if no match
        
        return mapped if mapped else columns
    
    def parse_query(
        self,
        query: str,
        available_columns: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Parse natural language query into operation structure
        
        Args:
            query: Natural language query (e.g., "Find average of column A")
            available_columns: List of available column names in the file
            
        Returns:
            Dictionary with parsed operation structure
        """
        if not query or not query.strip():
            raise AIQueryParsingError("Empty query provided")
        
        # Use provided columns or cache
        columns_to_use = available_columns or self.column_names_cache
        if columns_to_use:
            self.set_available_columns(columns_to_use)
        
        # Normalize query
        normalized = self._normalize_query(query)
        
        # Detect operation
        operation = self._detect_operation(normalized)
        if not operation:
            raise AIQueryParsingError(
                f"Could not determine operation from query: '{query}'. "
                f"Supported operations: sum, average, min, max, count, add, subtract, lookup"
            )
        
        # Extract columns
        extracted_columns = self._extract_column_names(query)
        
        # Map column letters to actual names if available
        if columns_to_use and extracted_columns:
            extracted_columns = self._map_column_letters_to_names(
                extracted_columns,
                columns_to_use
            )
        
        # Build result structure
        result = {
            "operation": operation,
            "query": query,
            "confidence": 0.8  # Basic confidence score
        }
        
        # Operation-specific processing
        if operation in ["sum", "average", "min", "max"]:
            if not extracted_columns:
                raise AIQueryParsingError(
                    f"Could not identify column for {operation} operation"
                )
            result["columns"] = extracted_columns[0] if len(extracted_columns) == 1 else extracted_columns
        
        elif operation == "count":
            # Count can work without column (total count) or with column
            if extracted_columns:
                result["columns"] = extracted_columns[0]
        
        elif operation == "countif":
            condition = self._extract_condition(normalized)
            if not condition:
                raise AIQueryParsingError("COUNTIF requires a condition (e.g., '>50')")
            if not extracted_columns:
                raise AIQueryParsingError("COUNTIF requires a column")
            result["columns"] = extracted_columns[0]
            result["condition"] = condition
        
        elif operation == "add":
            if len(extracted_columns) < 2:
                raise AIQueryParsingError(
                    "Add operation requires at least 2 columns. "
                    f"Found: {extracted_columns}"
                )
            result["columns"] = extracted_columns[:2]  # Take first 2
        
        elif operation == "subtract":
            if len(extracted_columns) < 2:
                raise AIQueryParsingError(
                    "Subtract operation requires 2 columns. "
                    f"Found: {extracted_columns}"
                )
            result["columns"] = extracted_columns[:2]
            # For subtract, we might need to determine order
            # Check for "from" keyword: "subtract B from A" -> A - B
            if "from" in normalized:
                from_idx = normalized.find("from")
                before_from = normalized[:from_idx]
                after_from = normalized[from_idx+4:]
                # Column mentioned after "from" is the minuend
                # Column mentioned before is the subtrahend
                result["column_order"] = "reversed"
        
        elif operation in ["vlookup", "match"]:
            if not extracted_columns:
                raise AIQueryParsingError(f"{operation} requires a column")
            result["columns"] = extracted_columns[0]
            # Extract lookup value
            numbers = self._extract_numbers(query)
            if numbers:
                result["lookup_value"] = numbers[0]
            else:
                # Try to extract quoted string or keyword
                quoted = re.findall(r'"([^"]+)"|\'([^\']+)\'|for\s+([\w\s]+)', query, re.IGNORECASE)
                if quoted:
                    result["lookup_value"] = quoted[0][0] or quoted[0][1] or quoted[0][2]
                else:
                    raise AIQueryParsingError(f"{operation} requires a lookup value")
        
        else:
            # Generic: try to extract columns
            if extracted_columns:
                result["columns"] = extracted_columns[0] if len(extracted_columns) == 1 else extracted_columns
        
        return result


# Singleton instance
query_parser = QueryParser()
