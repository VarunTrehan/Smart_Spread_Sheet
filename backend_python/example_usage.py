"""
Example script showing how to use the Excel processing API
"""
import requests
import os

BASE_URL = "http://localhost:8000/api"

def example_upload_and_process():
    """Example: Upload file and process operations"""
    
    # Example file path (replace with your file)
    file_path = "example.xlsx"
    
    if not os.path.exists(file_path):
        print(f"⚠️  File {file_path} not found. Please create or use an existing Excel file.")
        return
    
    print("📤 Uploading file...")
    # 1. Upload file
    with open(file_path, "rb") as f:
        response = requests.post(
            f"{BASE_URL}/file/upload",
            files={"file": f}
        )
    
    if response.status_code != 200:
        print(f"❌ Upload failed: {response.text}")
        return
    
    data = response.json()
    file_id = data["file_id"]
    print(f"✅ File uploaded. File ID: {file_id}")
    print(f"   Sheets: {data['file_info']['sheet_names']}")
    print(f"   Columns: {data['file_info']['columns'][:5]}...")  # Show first 5
    
    # 2. Process operation - SUM
    print("\n🔢 Processing SUM operation...")
    response = requests.post(
        f"{BASE_URL}/file/process/{file_id}",
        json={
            "operation": "sum",
            "columns": data["file_info"]["columns"][0] if data["file_info"]["columns"] else None
        }
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Result: {result['result']}")
    
    # 3. AI Query
    print("\n🤖 Processing AI Query...")
    if data["file_info"]["columns"]:
        first_col = data["file_info"]["columns"][0]
        response = requests.post(
            f"{BASE_URL}/file/ai-query/{file_id}",
            json={
                "query": f"Find average of column {first_col}"
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ AI Query Result: {result['result']}")
            print(f"   Confidence: {result.get('confidence', 'N/A')}")
        else:
            print(f"❌ AI Query failed: {response.text}")

if __name__ == "__main__":
    print("🚀 Excel Processing API Example\n")
    print("Make sure the server is running on http://localhost:8000")
    print("Run: python main.py\n")
    
    try:
        example_upload_and_process()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure it's running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Error: {e}")
