# Installation Fix for Python 3.13

## Issue
If you're getting compilation errors when installing pandas with Python 3.13, this is because older versions of pandas (2.1.3) are not compatible with Python 3.13.

## Solutions

### Solution 1: Use Updated Requirements (Recommended)
The `requirements.txt` has been updated with Python 3.13-compatible versions. Try installing again:

```bash
pip install -r requirements.txt
```

### Solution 2: Use Python 3.11 or 3.12 (Most Reliable)
If you still encounter issues, use Python 3.11 or 3.12 instead:

1. **Install Python 3.11 or 3.12:**
   - Download from: https://www.python.org/downloads/
   - During installation, check "Add Python to PATH"

2. **Create new virtual environment with Python 3.11/3.12:**
   ```bash
   # Windows - if you have multiple Python versions
   py -3.11 -m venv venv
   
   # Or specify full path
   C:\Python311\python.exe -m venv venv
   
   # Activate
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements-py311.txt
   ```

### Solution 3: Use Pre-built Wheels
If you must use Python 3.13, ensure pip is up to date and try installing with pre-built wheels:

```bash
pip install --upgrade pip
pip install --only-binary :all: -r requirements.txt
```

### Solution 4: Install Packages Individually
If bulk installation fails, try installing critical packages first:

```bash
pip install --upgrade pip
pip install numpy==2.1.1
pip install pandas==2.2.3
pip install fastapi==0.115.0
pip install uvicorn[standard]==0.32.0
pip install python-multipart==0.0.12
pip install openpyxl==3.1.5
pip install python-dotenv==1.0.1
pip install pydantic==2.9.2
pip install pydantic-settings==2.5.2
pip install aiofiles==24.1.0
```

## Verify Installation

After installation, verify everything works:

```bash
python -c "import pandas; import fastapi; print('✅ All packages imported successfully')"
```

## Troubleshooting

### If you get "Microsoft Visual C++ 14.0 or greater is required"
1. Install Microsoft C++ Build Tools: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Or use pre-built wheels (Solution 3)

### If you get permission errors
```bash
pip install --user -r requirements.txt
```

### If you get SSL errors
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

## Recommendation

**For best compatibility, use Python 3.11 or 3.12** with the `requirements-py311.txt` file. Python 3.13 is very new and some packages may still have compatibility issues.
