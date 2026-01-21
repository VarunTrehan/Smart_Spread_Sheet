# Quick Start Guide

Get up and running with the Excel AI Processing System in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Installation

1. **Navigate to backend directory:**
   ```bash
   cd backend_python
   ```

2. **Create and activate virtual environment:**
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

4. **Start the server:**
   ```bash
   python main.py
   ```

   Or:
   ```bash
   python run.py
   ```

That's it! The server should now be running at `http://localhost:8000`

## Test the API

### Option 1: Use Swagger UI
Open your browser and go to: http://localhost:8000/docs

You can test all endpoints directly from the Swagger interface!

### Option 2: Use curl

1. **Check health:**
   ```bash
   curl http://localhost:8000/api/health
   ```

2. **Upload a file:**
   ```bash
   curl -X POST "http://localhost:8000/api/file/upload" \
     -F "file=@your_file.xlsx"
   ```

3. **Process operation (replace {file_id} with actual ID from upload):**
   ```bash
   curl -X POST "http://localhost:8000/api/file/process/{file_id}" \
     -H "Content-Type: application/json" \
     -d '{"operation": "sum", "columns": "ColumnName"}'
   ```

4. **AI Query:**
   ```bash
   curl -X POST "http://localhost:8000/api/file/ai-query/{file_id}" \
     -H "Content-Type: application/json" \
     -d '{"query": "Find average of column Sales"}'
   ```

### Option 3: Use Python Script

Run the example script:
```bash
python example_usage.py
```

(Note: You'll need to have an Excel file named `example.xlsx` in the directory)

## Frontend Integration

1. **Update frontend config** to point to Python backend:
   
   In `frontend/src/config.js`:
   ```javascript
   export const API_BASE_URL = "http://localhost:8000/api";
   ```

2. **Start your React frontend:**
   ```bash
   cd ../frontend
   npm start
   ```

3. The frontend will now communicate with the Python backend!

## Common Issues

### Port Already in Use
```bash
# Use a different port
uvicorn main:app --port 8001
```

### Module Not Found
Make sure you:
1. Activated the virtual environment
2. Installed all dependencies: `pip install -r requirements.txt`

### CORS Errors
Check that your frontend URL is in the `ALLOWED_ORIGINS` list in `app/config.py`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [FRONTEND_INTEGRATION.md](FRONTEND_INTEGRATION.md) for frontend integration examples
- Explore the API at http://localhost:8000/docs

## Need Help?

- Check server logs for detailed error messages
- Review API documentation at `/docs`
- Verify file format (should be .xlsx or .xls)

Happy coding! 🚀
