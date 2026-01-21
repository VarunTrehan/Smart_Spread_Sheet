# Excel AI Processing System - Python Backend

A production-ready Python backend for AI-powered Excel file processing and automation. This system allows users to upload Excel files and perform various operations using natural language queries or direct API calls.

## Features

- ✅ **Excel File Upload** - Secure file upload with validation (.xlsx, .xls)
- ✅ **Multiple Operations** - Sum, Average, Min, Max, Count, Add, Subtract, VLOOKUP, MATCH, and more
- ✅ **AI Natural Language Processing** - Understand queries like "Find average of column A" or "Add column B and C"
- ✅ **Column-wise and Row-wise Calculations** - Support for complex Excel operations
- ✅ **Custom Calculations** - User-defined expressions
- ✅ **File Download** - Generate and download processed Excel files
- ✅ **Multi-sheet Support** - Work with multiple sheets in Excel files
- ✅ **RESTful API** - Clean, well-documented API endpoints
- ✅ **Error Handling** - Comprehensive error handling and validation
- ✅ **Production Ready** - Scalable architecture with proper separation of concerns

## Tech Stack

- **FastAPI** - Modern, fast web framework for building APIs
- **pandas** - Powerful data analysis and manipulation library
- **openpyxl** - Excel file reading/writing
- **xlrd** - Legacy Excel file support
- **Pydantic** - Data validation using Python type annotations
- **Uvicorn** - ASGI server for running FastAPI

## Project Structure

```
backend_python/
├── app/
│   ├── __init__.py
│   ├── config.py              # Configuration settings
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py         # Pydantic models for request/response
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── file_routes.py     # File operation endpoints
│   │   └── health_routes.py   # Health check endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   └── excel_service.py   # Excel processing logic
│   ├── ai/
│   │   ├── __init__.py
│   │   └── query_parser.py    # AI/NLP query parsing
│   └── utils/
│       ├── __init__.py
│       ├── file_validator.py  # File validation utilities
│       └── errors.py          # Custom error classes
├── uploads/                   # Uploaded files (created automatically)
├── outputs/                   # Processed files (created automatically)
├── main.py                    # FastAPI application entry point
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Navigate to backend directory:**
   ```bash
   cd backend_python
   ```

2. **Create virtual environment (recommended):**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create environment file:**
   ```bash
   # Copy example file
   copy .env.example .env   # Windows
   cp .env.example .env     # Linux/Mac
   ```

5. **Edit `.env` file** (optional - defaults work for development):
   ```env
   PORT=8000
   DEBUG=True
   ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5000
   ```

## Running the Server

### Development Mode (with auto-reload)

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

The server will start at `http://localhost:8000`

## API Documentation

Once the server is running, you can access:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/health

## API Endpoints

### 1. Upload Excel File
```
POST /api/file/upload
Content-Type: multipart/form-data

Body: file (Excel file)
Response: { file_id, file_info }
```

### 2. Get File Information
```
GET /api/file/info/{file_id}?sheet_name=Sheet1
Response: { sheet_names, current_sheet, rows, columns, preview }
```

### 3. Process Operation
```
POST /api/file/process/{file_id}
Content-Type: application/json

Body: {
  "operation": "sum|average|min|max|count|add|subtract|vlookup|match",
  "columns": "ColumnName" or ["Col1", "Col2"],
  "lookup_value": "value",  // for vlookup/match
  "condition": ">50",        // for countif
  "sheet_name": "Sheet1"     // optional
}
```

### 4. AI Natural Language Query
```
POST /api/file/ai-query/{file_id}
Content-Type: application/json

Body: {
  "query": "Find average of column A",
  "sheet_name": "Sheet1"  // optional
}
```

### 5. Download Processed File
```
POST /api/file/download/{file_id}
Content-Type: application/json

Body: Same as process operation
Response: Excel file download
```

### 6. Delete File
```
DELETE /api/file/{file_id}
```

### 7. Compatibility Endpoint (for existing frontend)
```
POST /api/file/process
Content-Type: application/json

Body: {
  "formula": "sum|average|min|max|count|countif|vlookup|match|cell",
  "column": "ColumnName",
  "lookupValue": "value",
  "fileName": "file.xlsx",
  "fileData": [...]  // Array of row objects
}
```

## Example Usage

### Using Python (requests)

```python
import requests

# 1. Upload file
with open("data.xlsx", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/file/upload",
        files={"file": f}
    )
file_id = response.json()["file_id"]

# 2. Process operation
result = requests.post(
    f"http://localhost:8000/api/file/process/{file_id}",
    json={
        "operation": "sum",
        "columns": "Sales"
    }
)
print(result.json())

# 3. AI Query
ai_result = requests.post(
    f"http://localhost:8000/api/file/ai-query/{file_id}",
    json={
        "query": "Find average of column Sales"
    }
)
print(ai_result.json())
```

### Using JavaScript (Fetch API)

```javascript
// 1. Upload file
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const uploadResponse = await fetch('http://localhost:8000/api/file/upload', {
    method: 'POST',
    body: formData
});
const { file_id } = await uploadResponse.json();

// 2. Process operation
const processResponse = await fetch(`http://localhost:8000/api/file/process/${file_id}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        operation: 'sum',
        columns: 'Sales'
    })
});
const result = await processResponse.json();

// 3. AI Query
const aiResponse = await fetch(`http://localhost:8000/api/file/ai-query/${file_id}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        query: 'Find average of column Sales'
    })
});
const aiResult = await aiResponse.json();
```

## Supported Operations

| Operation | Description | Example |
|-----------|-------------|---------|
| `sum` | Sum of column values | "Sum of Sales" |
| `average` | Average of column values | "Average of Revenue" |
| `min` | Minimum value in column | "Min of Price" |
| `max` | Maximum value in column | "Max of Price" |
| `count` | Count rows or non-null values | "Count all rows" |
| `countif` | Count matching condition | "Count Sales > 1000" |
| `add` | Add two columns | "Add Sales and Revenue" |
| `subtract` | Subtract columns | "Subtract Cost from Revenue" |
| `vlookup` | Find row by value | "Find Sales for Product A" |
| `match` | Find index of value | "Match Product A" |
| `cell` | Get cell value | Cell at row 5, column "Sales" |
| `custom` | Custom expression | "Sales * 0.1 + Tax" |

## AI Query Examples

The AI parser understands natural language queries:

- "Find average of column A"
- "Add column B and C"
- "Subtract sales from revenue"
- "Sum of Revenue column"
- "Count rows where Sales > 50"
- "Find minimum value in Price column"
- "What is the total of column Sales?"

## Error Handling

The API returns proper HTTP status codes:

- `200` - Success
- `400` - Bad Request (invalid input, missing parameters)
- `404` - Not Found (file not found)
- `500` - Internal Server Error

Error response format:
```json
{
  "detail": "Error message here"
}
```

## Security Considerations

1. **File Validation**: All uploaded files are validated for type and size
2. **CORS**: Configured to allow only specified origins
3. **File Cleanup**: Implement cleanup for temporary files (recommended)
4. **Authentication**: Add authentication middleware for production use
5. **Rate Limiting**: Consider adding rate limiting for production

## Performance Optimization

- Files are processed in-memory using pandas for fast operations
- Consider adding caching for frequently accessed files
- For large files, implement streaming/chunked processing
- Use async file operations for better concurrency

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Code Style

```bash
# Install formatting tools
pip install black flake8

# Format code
black .

# Check linting
flake8 app/
```

## Troubleshooting

### Port Already in Use
```bash
# Change port in .env or use different port
uvicorn main:app --port 8001
```

### Module Not Found
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

### File Upload Issues
- Check file size limits in `config.py`
- Ensure `uploads/` directory has write permissions
- Verify file is valid Excel format

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License

## Support

For issues and questions:
- Check API documentation at `/docs`
- Review error messages in response
- Check server logs for detailed errors
