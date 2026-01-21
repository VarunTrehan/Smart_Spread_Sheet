# Frontend Integration Guide

This guide shows how to integrate the Python backend with your existing React frontend.

## Update Frontend Config

Update your frontend config to point to the Python backend (port 8000):

**frontend/src/config.js:**
```javascript
export const API_BASE_URL = "http://localhost:8000/api";
```

## Updated ProcessFile Component

Here's an enhanced version that works with the new Python backend:

```javascript
import { useState } from "react";
import { API_BASE_URL } from "../config";

export default function ProcessFile() {
  const [file, setFile] = useState(null);
  const [fileId, setFileId] = useState(null);
  const [fileInfo, setFileInfo] = useState(null);
  const [columns, setColumns] = useState([]);
  const [sheets, setSheets] = useState([]);
  const [selectedSheet, setSelectedSheet] = useState("");
  const [operation, setOperation] = useState("sum");
  const [column, setColumn] = useState("");
  const [columnsForOperation, setColumnsForOperation] = useState([]);
  const [lookupValue, setLookupValue] = useState("");
  const [condition, setCondition] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [aiQuery, setAiQuery] = useState("");
  const [useAI, setUseAI] = useState(false);

  // Upload file
  const handleFileUpload = async (e) => {
    const uploadedFile = e.target.files[0];
    if (!uploadedFile) return;

    setFile(uploadedFile);
    setLoading(true);

    try {
      const formData = new FormData();
      formData.append("file", uploadedFile);

      const response = await fetch(`${API_BASE_URL}/file/upload`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) throw new Error("Upload failed");

      const data = await response.json();
      setFileId(data.file_id);
      setFileInfo(data.file_info);
      setColumns(data.file_info.columns || []);
      setSheets(data.file_info.sheet_names || []);
      setSelectedSheet(data.file_info.current_sheet || "");
    } catch (error) {
      alert(`Upload error: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  // Load different sheet
  const handleSheetChange = async (sheetName) => {
    if (!fileId) return;

    setLoading(true);
    try {
      const response = await fetch(
        `${API_BASE_URL}/file/info/${fileId}?sheet_name=${encodeURIComponent(sheetName)}`
      );

      if (!response.ok) throw new Error("Failed to load sheet");

      const data = await response.json();
      setFileInfo(data);
      setColumns(data.columns || []);
      setSelectedSheet(sheetName);
    } catch (error) {
      alert(`Error loading sheet: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  // Process operation
  const handleProcessOperation = async () => {
    if (!fileId) {
      alert("Please upload a file first");
      return;
    }

    setLoading(true);

    try {
      const requestBody = {
        operation: operation,
        sheet_name: selectedSheet || null,
      };

      // Add columns based on operation
      if (operation === "add") {
        if (columnsForOperation.length < 2) {
          alert("Add operation requires at least 2 columns");
          return;
        }
        requestBody.columns = columnsForOperation;
      } else if (operation === "subtract") {
        if (columnsForOperation.length !== 2) {
          alert("Subtract operation requires exactly 2 columns");
          return;
        }
        requestBody.columns = columnsForOperation;
      } else if (operation !== "count") {
        if (!column) {
          alert("Please select a column");
          return;
        }
        requestBody.columns = column;
      }

      // Add lookup value for vlookup/match/cell
      if (["vlookup", "match", "cell"].includes(operation) && lookupValue) {
        requestBody.lookup_value = lookupValue;
      }

      // Add condition for countif
      if (operation === "countif" && condition) {
        requestBody.condition = condition;
      }

      const response = await fetch(`${API_BASE_URL}/file/process/${fileId}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Processing failed");
      }

      const data = await response.json();
      setResult(data);
    } catch (error) {
      alert(`Error: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  // Process AI query
  const handleAIQuery = async () => {
    if (!fileId || !aiQuery.trim()) {
      alert("Please upload a file and enter a query");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/file/ai-query/${fileId}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          query: aiQuery,
          sheet_name: selectedSheet || null,
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "AI query failed");
      }

      const data = await response.json();
      setResult(data);
    } catch (error) {
      alert(`Error: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  // Download processed file
  const handleDownload = async () => {
    if (!fileId || !result) {
      alert("Please process an operation first");
      return;
    }

    try {
      const requestBody = {
        operation: operation,
        columns: column || columnsForOperation,
        lookup_value: lookupValue || null,
        condition: condition || null,
        sheet_name: selectedSheet || null,
      };

      const response = await fetch(`${API_BASE_URL}/file/download/${fileId}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) throw new Error("Download failed");

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `processed_${file.name || "file.xlsx"}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      alert(`Download error: ${error.message}`);
    }
  };

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <h2 className="text-2xl font-bold mb-4">Upload & Process Excel File</h2>

      {/* File Upload */}
      <div className="mb-4">
        <input
          type="file"
          accept=".xlsx,.xls"
          onChange={handleFileUpload}
          className="border p-2 rounded"
        />
        {loading && <span className="ml-2">Processing...</span>}
      </div>

      {/* Sheet Selection */}
      {sheets.length > 1 && (
        <div className="mb-4">
          <label className="block mb-2">Select Sheet:</label>
          <select
            className="border p-2 rounded w-full"
            value={selectedSheet}
            onChange={(e) => handleSheetChange(e.target.value)}
          >
            {sheets.map((sheet, idx) => (
              <option key={idx} value={sheet}>
                {sheet}
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Toggle AI/Manual Mode */}
      <div className="mb-4">
        <label className="flex items-center space-x-2">
          <input
            type="checkbox"
            checked={useAI}
            onChange={(e) => setUseAI(e.target.checked)}
            className="form-checkbox"
          />
          <span>Use AI Natural Language Query</span>
        </label>
      </div>

      {/* AI Query Interface */}
      {useAI ? (
        <div className="mb-4">
          <input
            type="text"
            className="border p-2 rounded w-full mb-2"
            placeholder="e.g., 'Find average of column Sales' or 'Add column A and B'"
            value={aiQuery}
            onChange={(e) => setAiQuery(e.target.value)}
          />
          <button
            className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
            onClick={handleAIQuery}
            disabled={loading}
          >
            Process AI Query
          </button>
        </div>
      ) : (
        <>
          {/* Operation Selection */}
          <div className="mb-4">
            <label className="block mb-2">Operation:</label>
            <select
              className="border p-2 rounded w-full"
              value={operation}
              onChange={(e) => setOperation(e.target.value)}
            >
              <option value="sum">SUM</option>
              <option value="average">AVERAGE</option>
              <option value="min">MIN</option>
              <option value="max">MAX</option>
              <option value="count">COUNT</option>
              <option value="countif">COUNTIF</option>
              <option value="add">ADD COLUMNS</option>
              <option value="subtract">SUBTRACT COLUMNS</option>
              <option value="vlookup">VLOOKUP</option>
              <option value="match">MATCH</option>
              <option value="cell">CELL VALUE</option>
            </select>
          </div>

          {/* Column Selection */}
          {operation !== "count" && (
            <div className="mb-4">
              <label className="block mb-2">
                {operation === "add" || operation === "subtract"
                  ? "Select Columns (2 required):"
                  : "Select Column:"}
              </label>
              {(operation === "add" || operation === "subtract") ? (
                <div className="space-y-2">
                  {columns.map((col) => (
                    <label key={col} className="flex items-center space-x-2">
                      <input
                        type="checkbox"
                        checked={columnsForOperation.includes(col)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setColumnsForOperation([...columnsForOperation, col]);
                          } else {
                            setColumnsForOperation(columnsForOperation.filter((c) => c !== col));
                          }
                        }}
                      />
                      <span>{col}</span>
                    </label>
                  ))}
                </div>
              ) : (
                <select
                  className="border p-2 rounded w-full"
                  value={column}
                  onChange={(e) => setColumn(e.target.value)}
                >
                  <option value="">Select Column</option>
                  {columns.map((col, idx) => (
                    <option key={idx} value={col}>
                      {col}
                    </option>
                  ))}
                </select>
              )}
            </div>
          )}

          {/* Additional Inputs */}
          {operation === "vlookup" && (
            <input
              type="text"
              className="border p-2 rounded w-full mb-4"
              placeholder="Enter lookup value"
              value={lookupValue}
              onChange={(e) => setLookupValue(e.target.value)}
            />
          )}

          {operation === "countif" && (
            <input
              type="text"
              className="border p-2 rounded w-full mb-4"
              placeholder="Condition (e.g., >50, ==100)"
              value={condition}
              onChange={(e) => setCondition(e.target.value)}
            />
          )}

          {/* Process Button */}
          <button
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 mb-4"
            onClick={handleProcessOperation}
            disabled={loading}
          >
            Process Operation
          </button>
        </>
      )}

      {/* Result Display */}
      {result && (
        <div className="mt-6 bg-gray-100 p-4 rounded">
          <h3 className="font-bold text-xl mb-2">Result:</h3>
          <div className="bg-white p-3 rounded shadow">
            <pre className="whitespace-pre-wrap">
              {JSON.stringify(result, null, 2)}
            </pre>
            {result.success && (
              <div className="mt-4">
                <strong>Result Value: </strong>
                {typeof result.result === "object"
                  ? JSON.stringify(result.result)
                  : result.result}
              </div>
            )}
          </div>
          {result.success && (
            <button
              className="mt-4 bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
              onClick={handleDownload}
            >
              Download Processed File
            </button>
          )}
        </div>
      )}

      {/* File Preview */}
      {fileInfo && fileInfo.preview && (
        <div className="mt-6">
          <h3 className="text-lg font-semibold mb-2">File Preview</h3>
          <div className="overflow-x-auto border rounded">
            <table className="min-w-full border-collapse">
              <thead className="bg-gray-200">
                <tr>
                  {columns.map((col) => (
                    <th key={col} className="border p-2 text-left">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {fileInfo.preview.slice(0, 10).map((row, i) => (
                  <tr key={i}>
                    {columns.map((col) => (
                      <td key={col} className="border p-2">
                        {row[col] ?? ""}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
```

## Example API Calls

### Upload File
```javascript
const formData = new FormData();
formData.append('file', file);

const response = await fetch('http://localhost:8000/api/file/upload', {
  method: 'POST',
  body: formData
});
const { file_id, file_info } = await response.json();
```

### Process Operation
```javascript
const response = await fetch(`http://localhost:8000/api/file/process/${file_id}`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    operation: 'sum',
    columns: 'Sales',
    sheet_name: 'Sheet1'  // optional
  })
});
const result = await response.json();
```

### AI Query
```javascript
const response = await fetch(`http://localhost:8000/api/file/ai-query/${file_id}`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    query: 'Find average of column Sales',
    sheet_name: 'Sheet1'  // optional
  })
});
const result = await response.json();
```

### Download File
```javascript
const response = await fetch(`http://localhost:8000/api/file/download/${file_id}`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    operation: 'sum',
    columns: 'Sales'
  })
});
const blob = await response.blob();
// Handle blob download
```

## CORS Configuration

Ensure the backend CORS settings in `app/config.py` include your frontend URL:

```python
ALLOWED_ORIGINS: List[str] = [
    "http://localhost:3000",  # React dev server
    "http://localhost:5000",  # Alternative port
]
```

## Error Handling

Always check response status and handle errors:

```javascript
const response = await fetch(url, options);
if (!response.ok) {
  const error = await response.json();
  throw new Error(error.detail || 'Request failed');
}
const data = await response.json();
```

## Compatibility Mode

The backend also supports the existing frontend format at `/api/file/process` (without file_id). This endpoint accepts the same format as your current Node.js backend for backward compatibility.
