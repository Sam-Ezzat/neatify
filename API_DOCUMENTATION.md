# API Documentation

## Base URL
```
http://localhost:8000
```

## Endpoints

### Core System

#### GET /
Root endpoint with API information
```json
{
  "message": "Neatify AI Folder Organizer API",
  "version": "1.0.0",
  "docs": "/api/docs",
  "websocket": "/ws"
}
```

#### GET /health
Health check endpoint
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "active_connections": 0
}
```

### Scanning Operations

#### POST /api/scan
Start a new folder scan

**Request Body:**
```json
{
  "path": "/path/to/scan",
  "enable_ai": true,
  "use_gpt_naming": true,
  "scan_depth": 5,
  "exclude_hidden": true
}
```

**Response:**
```json
{
  "scan_id": "scan_20240115_103000_abc123",
  "status": "started",
  "path": "/path/to/scan",
  "message": "Scan started successfully"
}
```

#### GET /api/scans
List all scans

**Response:**
```json
{
  "scans": [
    {
      "scan_id": "scan_20240115_103000_abc123",
      "status": "completed",
      "progress": 100,
      "path": "/path/to/scan",
      "total_items": 1250,
      "has_results": true,
      "has_analysis": true
    }
  ]
}
```

#### GET /api/scan/{scan_id}
Get scan details

**Response:**
```json
{
  "scan_id": "scan_20240115_103000_abc123",
  "status": "completed",
  "progress": 100,
  "path": "/path/to/scan",
  "started_at": "2024-01-15T10:30:00Z",
  "completed_at": "2024-01-15T10:35:00Z",
  "total_items": 1250,
  "processed_items": 1250,
  "results": {
    "total_files": 1250,
    "total_directories": 85,
    "total_size_bytes": 5368709120,
    "file_types": {
      ".jpg": 450,
      ".pdf": 120,
      ".doc": 80
    }
  }
}
```

### Analysis Operations

#### GET /api/duplicates/{scan_id}
Get duplicate analysis for a scan

**Response:**
```json
{
  "scan_id": "scan_20240115_103000_abc123",
  "analysis_complete": true,
  "duplicate_groups": [
    {
      "group_id": "dup_001",
      "similarity_score": 0.95,
      "files": [
        {
          "path": "/path/to/file1.jpg",
          "size": 2048576,
          "hash": "abc123..."
        },
        {
          "path": "/path/to/file2.jpg", 
          "size": 2048576,
          "hash": "abc123..."
        }
      ]
    }
  ],
  "total_duplicates": 45,
  "potential_savings_bytes": 92274688
}
```

#### POST /api/analyze/{scan_id}
Start AI analysis for a completed scan

**Request Body:**
```json
{
  "enable_clustering": true,
  "enable_gpt_naming": true,
  "similarity_threshold": 0.85
}
```

**Response:**
```json
{
  "scan_id": "scan_20240115_103000_abc123",
  "analysis_id": "analysis_20240115_103500_def456",
  "status": "started",
  "message": "AI analysis started"
}
```

### AI Services

#### GET /api/ai/status
Get AI capabilities status

**Response:**
```json
{
  "embeddings_available": true,
  "gpt_available": true,
  "image_analysis_available": false,
  "models_loaded": true,
  "api_key_configured": true
}
```

#### POST /api/ai/config
Update AI configuration

**Request Body:**
```json
{
  "enable_embeddings": true,
  "enable_gpt_naming": true,
  "enable_image_analysis": false,
  "max_tokens": 1000,
  "temperature": 0.7
}
```

### File Operations

#### GET /api/files/browse
Browse files and directories

**Query Parameters:**
- `path` (string): Directory path to browse (default: "/")

**Response:**
```json
{
  "files": [
    {
      "name": "Documents",
      "path": "/Users/john/Documents", 
      "type": "directory",
      "size": null,
      "modified": "2024-01-15T10:00:00Z",
      "extension": null
    },
    {
      "name": "photo.jpg",
      "path": "/Users/john/photo.jpg",
      "type": "file", 
      "size": 2048576,
      "modified": "2024-01-14T15:30:00Z",
      "extension": "jpg"
    }
  ],
  "current_path": "/Users/john"
}
```

## WebSocket API

### Connection
```
ws://localhost:8000/ws
```

### Events

#### scan_progress
Real-time scan progress updates
```json
{
  "type": "scan_progress",
  "scan_id": "scan_20240115_103000_abc123",
  "progress": 45,
  "current_item": "/path/to/current/file.txt",
  "items_processed": 562,
  "total_items": 1250,
  "timestamp": "2024-01-15T10:32:30Z"
}
```

#### scan_complete
Scan completion notification
```json
{
  "type": "scan_complete",
  "scan_id": "scan_20240115_103000_abc123", 
  "status": "completed",
  "total_items": 1250,
  "duration_seconds": 300,
  "timestamp": "2024-01-15T10:35:00Z"
}
```

#### analysis_progress
AI analysis progress updates
```json
{
  "type": "analysis_progress",
  "scan_id": "scan_20240115_103000_abc123",
  "analysis_id": "analysis_20240115_103500_def456",
  "stage": "clustering",
  "progress": 75,
  "timestamp": "2024-01-15T10:37:15Z"
}
```

#### error
Error notifications
```json
{
  "type": "error",
  "scan_id": "scan_20240115_103000_abc123",
  "error_code": "PERMISSION_DENIED",
  "message": "Access denied to /restricted/folder",
  "timestamp": "2024-01-15T10:33:00Z"
}
```

#### ping/pong
Connection health monitoring
```json
{
  "type": "ping",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

Response:
```json
{
  "type": "pong", 
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Error Responses

### Standard Error Format
```json
{
  "detail": "Error message description",
  "error_code": "ERROR_TYPE",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common HTTP Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error

### Error Codes

- `INVALID_PATH` - Provided path is invalid or inaccessible
- `SCAN_NOT_FOUND` - Scan ID does not exist
- `SCAN_IN_PROGRESS` - Operation not allowed while scan is running
- `AI_SERVICE_UNAVAILABLE` - AI services are not available
- `PERMISSION_DENIED` - Insufficient permissions to access resource
- `VALIDATION_ERROR` - Request validation failed

## Rate Limiting

- **Scan Operations**: 5 concurrent scans maximum
- **API Requests**: 100 requests per minute per IP
- **WebSocket**: 1 connection per client

## Authentication

Currently, the API does not require authentication. In future versions:

- JWT token-based authentication
- API key support for programmatic access
- Role-based access control

## SDKs and Examples

### Python Client Example
```python
import requests
import websocket

# Start a scan
response = requests.post('http://localhost:8000/api/scan', json={
    'path': '/home/user/Documents',
    'enable_ai': True
})
scan_data = response.json()
scan_id = scan_data['scan_id']

# Monitor progress via WebSocket
def on_message(ws, message):
    data = json.loads(message)
    if data['type'] == 'scan_progress':
        print(f"Progress: {data['progress']}%")

ws = websocket.WebSocketApp("ws://localhost:8000/ws")
ws.on_message = on_message
ws.run_forever()
```

### JavaScript Client Example
```javascript
// Start a scan
const response = await fetch('http://localhost:8000/api/scan', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    path: '/home/user/Documents',
    enable_ai: true
  })
});
const scanData = await response.json();

// Monitor progress
const ws = new WebSocket('ws://localhost:8000/ws');
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === 'scan_progress') {
    console.log(`Progress: ${data.progress}%`);
  }
};
```

## OpenAPI/Swagger Documentation

Interactive API documentation is available at:
```
http://localhost:8000/docs
```

JSON schema available at:
```
http://localhost:8000/openapi.json
```