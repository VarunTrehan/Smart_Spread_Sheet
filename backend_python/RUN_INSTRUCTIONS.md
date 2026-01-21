# How to Run the Backend Server

## Quick Steps (Windows PowerShell)

### 1. Navigate to Backend Directory
```powershell
cd backend_python
```

### 2. Activate Virtual Environment
```powershell
venv\Scripts\activate
```

You should see `(venv)` at the beginning of your prompt, like:
```
(venv) PS D:\Excel_project-main\backend_python>
```

### 3. Verify Dependencies are Installed
```powershell
pip list
```

If packages are missing, install them:
```powershell
pip install -r requirements.txt
```

### 4. Start the Server

**Method 1: Using main.py (Recommended)**
```powershell
python main.py
```

**Method 2: Using run.py**
```powershell
python run.py
```

**Method 3: Using uvicorn directly**
```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Verify Server is Running

You should see output like:
```
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
✅ Server started successfully
📁 Upload directory: D:\Excel_project-main\backend_python\uploads
📁 Output directory: D:\Excel_project-main\backend_python\outputs
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### 6. Test the Server

Open your browser and go to:
- **API Documentation (Swagger)**: http://localhost:8000/docs
- **Alternative Docs (ReDoc)**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/health

## Complete Example Session

```powershell
# Step 1: Navigate to backend
cd D:\Excel_project-main\backend_python

# Step 2: Activate virtual environment
venv\Scripts\activate

# Step 3: Start server
python main.py
```

## Running Frontend + Backend Together

### Terminal 1 - Backend (Python)
```powershell
cd backend_python
venv\Scripts\activate
python main.py
```

### Terminal 2 - Frontend (React)
```powershell
cd frontend
npm start
```

The frontend will typically run on `http://localhost:3000` and the backend on `http://localhost:8000`.

## Troubleshooting

### Issue: "ModuleNotFoundError"
**Solution:** Make sure virtual environment is activated and dependencies are installed:
```powershell
venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: "Port 8000 already in use"
**Solution:** Use a different port:
```powershell
uvicorn main:app --port 8001
```

Or kill the process using port 8000:
```powershell
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F
```

### Issue: "Command not recognized: python"
**Solution:** Try using `py` instead:
```powershell
py main.py
```

### Issue: Virtual environment not found
**Solution:** Create a new virtual environment:
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Stopping the Server

Press `CTRL + C` in the terminal where the server is running.

## Verify Installation

Quick test to verify everything works:
```powershell
python -c "import fastapi; import pandas; print('✅ All packages installed correctly!')"
```
