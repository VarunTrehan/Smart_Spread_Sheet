# Project Structure

Complete overview of the Excel AI Processing System backend structure.

## Directory Tree

```
backend_python/
│
├── app/                          # Main application package
│   ├── __init__.py
│   ├── config.py                # Configuration settings
│   │
│   ├── models/                   # Pydantic models
│   │   ├── __init__.py
│   │   └── schemas.py           # Request/Response schemas
│   │
│   ├── routes/                   # API routes
│   │   ├── __init__.py
│   │   ├── file_routes.py       # File operation endpoints
│   │   └── health_routes.py     # Health check endpoints
│   │
│   ├── services/                 # Business logic layer
│   │   ├── __init__.py
│   │   └── excel_service.py     # Excel processing service
│   │
│   ├── ai/                       # AI/NLP module
│   │   ├── __init__.py
│   │   └── query_parser.py      # Natural language query parser
│   │
│   └── utils/                    # Utility functions
│       ├── __init__.py
│       ├── file_validator.py    # File validation utilities
│       └── errors.py            # Custom exception classes
│
├── uploads/                      # Uploaded files (auto-created)
├── outputs/                      # Processed files (auto-created)
│
├── main.py                       # FastAPI application entry point
├── run.py                        # Alternative run script
├── example_usage.py              # Example usage script
│
├── requirements.txt              # Python dependencies
├── .gitignore                   # Git ignore rules
├── .env.example                 # Environment variables template
│
├── README.md                    # Main documentation
├── QUICKSTART.md                # Quick start guide
├── FRONTEND_INTEGRATION.md      # Frontend integration guide
└── PROJECT_STRUCTURE.md         # This file
```

## File Descriptions

### Core Application Files

- **main.py**: FastAPI application initialization, CORS setup, route registration
- **run.py**: Simple script to run the server with uvicorn
- **app/config.py**: Centralized configuration using Pydantic settings

### Models (Pydantic Schemas)

- **app/models/schemas.py**: 
  - `FileUploadResponse`: Response for file upload
  - `OperationRequest`: Request for Excel operations
  - `OperationResponse`: Response for operations
  - `AIQueryRequest`: Request for AI queries
  - `FileInfoResponse`: File information response
  - `ErrorResponse`: Error response format

### Routes (API Endpoints)

- **app/routes/file_routes.py**:
  - `POST /api/file/upload`: Upload Excel file
  - `GET /api/file/info/{file_id}`: Get file information
  - `POST /api/file/process/{file_id}`: Process Excel operation
  - `POST /api/file/ai-query/{file_id}`: Process AI natural language query
  - `POST /api/file/download/{file_id}`: Download processed file
  - `DELETE /api/file/{file_id}`: Delete file
  - `POST /api/file/process`: Compatibility endpoint for existing frontend

- **app/routes/health_routes.py**:
  - `GET /api/health`: Health check endpoint
  - `GET /api/`: Root endpoint

### Services (Business Logic)

- **app/services/excel_service.py**:
  - `ExcelService`: Main service class for Excel operations
    - File loading and validation
    - Column operations (sum, average, min, max, count)
    - Multi-column operations (add, subtract)
    - Lookup operations (vlookup, match)
    - Custom calculations
    - Result file generation

### AI Module

- **app/ai/query_parser.py**:
  - `QueryParser`: Natural language query parser
    - Operation detection
    - Column extraction
    - Condition parsing
    - Column name mapping
    - Intent classification

### Utilities

- **app/utils/file_validator.py**:
  - File type validation
  - File size validation
  - File saving utilities

- **app/utils/errors.py**:
  - Custom exception classes
  - `ExcelProcessingError`: Base exception
  - `InvalidColumnError`: Invalid column specified
  - `EmptyFileError`: Empty file error
  - `InvalidOperationError`: Invalid operation error
  - `AIQueryParsingError`: AI parsing error

## Data Flow

1. **File Upload**:
   ```
   Client → POST /api/file/upload
   → File Validator → Save File → ExcelService.load_file()
   → Return file_id and file_info
   ```

2. **Operation Processing**:
   ```
   Client → POST /api/file/process/{file_id}
   → ExcelService.process_operation()
   → Return result
   ```

3. **AI Query Processing**:
   ```
   Client → POST /api/file/ai-query/{file_id}
   → QueryParser.parse_query() → ExcelService.process_operation()
   → Return result with AI metadata
   ```

4. **File Download**:
   ```
   Client → POST /api/file/download/{file_id}
   → ExcelService.process_operation() → ExcelService.save_result()
   → Return file for download
   ```

## Key Design Patterns

1. **Service Layer Pattern**: Business logic separated from API routes
2. **Repository Pattern**: Excel operations abstracted in ExcelService
3. **Strategy Pattern**: Different operations handled via switch/if statements
4. **Factory Pattern**: QueryParser creates operation structures
5. **Singleton Pattern**: QueryParser instance reused

## Extension Points

### Adding New Operations

1. Add operation method to `ExcelService` class
2. Add case to `process_operation()` method
3. Add operation keywords to `QueryParser.OPERATION_KEYWORDS`
4. Update API documentation

### Adding Authentication

1. Create `app/middleware/auth.py`
2. Add authentication dependency to routes
3. Implement JWT token validation
4. Add user context to file sessions

### Adding Database

1. Create `app/models/database.py`
2. Add database models for file sessions, history
3. Replace in-memory `file_sessions` dict with database queries
4. Add migration scripts

### Adding Caching

1. Install Redis client
2. Create `app/utils/cache.py`
3. Cache file metadata and results
4. Add cache invalidation logic

## Dependencies

### Core
- `fastapi`: Web framework
- `uvicorn`: ASGI server
- `pandas`: Data processing
- `openpyxl`: Excel file handling

### Validation
- `pydantic`: Data validation
- `python-multipart`: File upload support

### Utilities
- `python-dotenv`: Environment variables
- `aiofiles`: Async file operations

### Optional (for enhanced features)
- `python-jose`: JWT authentication
- `nltk`: Advanced NLP (if needed)
- `scikit-learn`: Machine learning (for advanced AI)

## Testing Structure (Recommended)

```
tests/
├── __init__.py
├── test_routes/
│   ├── test_file_routes.py
│   └── test_health_routes.py
├── test_services/
│   └── test_excel_service.py
├── test_ai/
│   └── test_query_parser.py
└── test_utils/
    └── test_file_validator.py
```

## Production Considerations

1. **Database**: Replace in-memory storage with database
2. **Caching**: Add Redis for file metadata caching
3. **Authentication**: Implement JWT or OAuth2
4. **Rate Limiting**: Add rate limiting middleware
5. **Logging**: Implement structured logging
6. **Monitoring**: Add health checks and metrics
7. **File Cleanup**: Implement background job for file cleanup
8. **Error Tracking**: Integrate Sentry or similar
9. **Load Balancing**: Use multiple workers in production
10. **Security**: Add input sanitization, file virus scanning
