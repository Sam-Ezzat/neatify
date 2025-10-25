"""
Neatify - AI Folder Organizer
FastAPI Backend Server (Phase 3 Enhanced)

This module provides REST API endpoints and WebSocket support for the web interface
and serves as the backend service for Neatify.
"""

import sys
import os
import json
import asyncio
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Set
import logging
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
# Look for .env file in the project root (parent of backend)
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

# FastAPI imports
from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

# Add shared and backend modules to path
# When running from backend directory, __file__ is backend/api/main.py
# So parent.parent gives us backend, and parent.parent.parent gives us project root
current_file = Path(__file__)
backend_path = str(current_file.parent.parent)  # backend directory
shared_path = str(current_file.parent.parent.parent / "shared")  # shared directory

# Add both paths to ensure imports work
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)
if shared_path not in sys.path:
    sys.path.insert(0, shared_path)

from models import FileMetadata, ScanResult, FolderGroup, AppConfig
from core.scan_engine import FolderScanner, load_config
from ai.similarity import SimilarityAnalyzer
from core.cluster_manager import ClusterManager

# Enhanced Pydantic models for API
class ScanRequest(BaseModel):
    path: str
    max_depth: Optional[int] = None
    include_hidden: Optional[bool] = None
    enable_ai: Optional[bool] = True

class AnalysisRequest(BaseModel):
    scan_result_id: str
    similarity_threshold: Optional[float] = None
    use_gpt_naming: Optional[bool] = True

class ConfigUpdateRequest(BaseModel):
    ai_settings: Optional[Dict] = None
    scan_settings: Optional[Dict] = None
    similarity_settings: Optional[Dict] = None

class ScanResponse(BaseModel):
    scan_id: str
    status: str
    message: str
    total_items: Optional[int] = None
    progress: Optional[float] = None

class GroupsResponse(BaseModel):
    scan_id: str
    groups: List[Dict]
    statistics: Dict
    ai_enhanced: Optional[bool] = False

class ProgressUpdate(BaseModel):
    scan_id: str
    progress: float
    status: str
    current_item: Optional[str] = None
    message: Optional[str] = None

class AIStatusResponse(BaseModel):
    embeddings_available: bool
    gpt_available: bool
    image_analysis_available: bool
    models_loaded: bool
    api_key_configured: bool

class DuplicateResponse(BaseModel):
    scan_id: str
    duplicate_groups: List[Dict]
    total_duplicates: int
    potential_savings_bytes: int

# Initialize FastAPI app
app = FastAPI(
    title="Neatify - AI Folder Organizer",
    description="Enhanced AI-powered folder organization backend",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Add CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://127.0.0.1:3000", 
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global storage for scan results (in production, use a database)
scan_results_storage: Dict[str, ScanResult] = {}
analysis_storage: Dict[str, List[FolderGroup]] = {}
duplicate_storage: Dict[str, List[Dict]] = {}

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logging.error(f"Error sending message: {e}")

    async def broadcast(self, message: dict):
        if not self.active_connections:
            return
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except Exception:
                disconnected.append(connection)
        for conn in disconnected:
            self.disconnect(conn)

connection_manager = ConnectionManager()

# Helper function for progress broadcasting
async def broadcast_progress(scan_id: str, progress: float, status: str, message: str = ""):
    update = {
        "type": "progress",
        "scan_id": scan_id,
        "progress": round(progress, 2),
        "status": status,
        "message": message,
        "timestamp": datetime.now().isoformat()
    }
    await connection_manager.broadcast(update)

# Load configuration
config = None
scanner = None
similarity_analyzer = None
cluster_manager = None

def get_config():
    """Dependency to get application config"""
    global config
    if config is None:
        try:
            config = load_config("config.json")
        except Exception as e:
            # Create default config if none exists
            config = AppConfig(
                app_name="Neatify",
                version="1.0.0",
                scan_settings={
                    "max_depth": 10,
                    "include_hidden_files": False,
                    "excluded_extensions": [".tmp", ".cache"],
                    "excluded_directories": ["node_modules", "__pycache__"]
                },
                similarity_settings={
                    "name_similarity_threshold": 0.7,
                    "fuzzy_match_threshold": 80,
                    "clustering_algorithm": "kmeans"
                },
                ai_settings={
                    "use_openai": False
                },
                output_settings={
                    "output_format": "json"
                }
            )
    return config

def get_services():
    """Initialize backend services"""
    global scanner, similarity_analyzer, cluster_manager
    config = get_config()
    
    if scanner is None:
        scanner = FolderScanner(config)
    if similarity_analyzer is None:
        similarity_analyzer = SimilarityAnalyzer(config)
    if cluster_manager is None:
        cluster_manager = ClusterManager(config)
    
    return scanner, similarity_analyzer, cluster_manager

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Neatify AI Folder Organizer API", 
        "version": "1.0.0",
        "docs": "/api/docs",
        "websocket": "/ws"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy", 
        "timestamp": datetime.now().isoformat(),
        "active_connections": len(connection_manager.active_connections)
    }

@app.get("/api/ai/status", response_model=AIStatusResponse)
async def get_ai_status():
    """Get AI capabilities status"""
    try:
        # Initialize services to ensure similarity_analyzer is available
        _, analyzer, _ = get_services()
        
        # Check if analyzer has AI status method
        if hasattr(analyzer, 'get_ai_status'):
            ai_status = analyzer.get_ai_status()
            return AIStatusResponse(
                embeddings_available=ai_status.get("embeddings_available", False),
                gpt_available=ai_status.get("gpt_available", False),
                image_analysis_available=ai_status.get("image_analysis_available", False),
                models_loaded=ai_status.get("models_loaded", False),
                api_key_configured=ai_status.get("api_key_configured", False)
            )
        else:
            # Check if OpenAI API key is configured
            openai_key = os.getenv("OPENAI_API_KEY", "")
            api_key_configured = bool(openai_key and openai_key.startswith("sk-"))
            
            return AIStatusResponse(
                embeddings_available=False,
                gpt_available=api_key_configured,
                image_analysis_available=False,
                models_loaded=False,
                api_key_configured=api_key_configured
            )
    except Exception as e:
        logging.error(f"Error getting AI status: {e}")
        return AIStatusResponse(
            embeddings_available=False,
            gpt_available=False,
            image_analysis_available=False,
            models_loaded=False,
            api_key_configured=False
        )

# Auto-organize request model
class AutoOrganizeRequest(BaseModel):
    files: List[Dict]  # List of file info dicts (more flexible typing)

class AIGroup(BaseModel):
    id: str
    name: str
    description: str
    files: List[Dict]  # More flexible typing to accept int/string values
    reasoning: str
    confidence: float

class AutoOrganizeResponse(BaseModel):
    groups: List[AIGroup]
    processing_time: float

class OrganizeGroup(BaseModel):
    folder_name: str
    files: List[str]  # List of file paths

class OrganizeRequest(BaseModel):
    groups: List[OrganizeGroup]

class OrganizeResponse(BaseModel):
    success: bool
    message: str
    organized_count: int
    failed_files: List[str] = []
    failed_details: Dict[str, str] = {}

@app.post("/api/ai/auto-organize", response_model=AutoOrganizeResponse)
async def auto_organize_files(request: AutoOrganizeRequest):
    """Use AI to automatically organize files into groups"""
    try:
        import time
        start_time = time.time()
        
        # Check if OpenAI API key is configured
        openai_key = os.getenv("OPENAI_API_KEY", "")
        if not openai_key or not openai_key.startswith("sk-"):
            raise HTTPException(
                status_code=400, 
                detail="OpenAI API key not configured. Please add OPENAI_API_KEY to your environment variables."
            )
        
        # Import OpenAI (only when needed)
        try:
            import openai
            openai.api_key = openai_key
        except ImportError:
            raise HTTPException(
                status_code=500,
                detail="OpenAI library not installed. Please install it with: pip install openai"
            )
        
        if not request.files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        # Prepare file information for AI
        file_info = []
        for file in request.files:
            file_info.append({
                "name": file.get("name", ""),
                "extension": file.get("extension", ""),
                "size": file.get("size", 0),
                "path": file.get("path", "")
            })
        
        # Create AI prompt for file organization
        prompt = f"""
You are an AI assistant that organizes files intelligently. I have {len(file_info)} files that need to be organized into logical groups.

Files to organize:
{json.dumps(file_info, indent=2)}

Please create 2-5 logical groups for these files. For each group, provide:
1. A clear, descriptive name
2. A brief description of what the group contains
3. The reasoning behind grouping these files together
4. A confidence score (0.0 to 1.0) for how certain you are about this grouping

Consider factors like:
- File extensions and types
- File names and patterns
- File sizes (for detecting duplicates or similar content)
- Logical relationships between files

Return your response as a JSON object with this structure:
{{
  "groups": [
    {{
      "name": "Group Name",
      "description": "Brief description",
      "reasoning": "Why these files belong together",
      "confidence": 0.85,
      "files": ["file1.txt", "file2.txt"]
    }}
  ]
}}
"""

        try:
            # Make API call to OpenAI
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful file organization assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.3
            )
            
            # Parse AI response
            ai_response = response.choices[0].message.content
            try:
                ai_data = json.loads(ai_response)
                groups_data = ai_data.get("groups", [])
            except json.JSONDecodeError:
                # Fallback: create simple groups by file extension
                groups_data = create_fallback_groups(file_info)
            
        except Exception as openai_error:
            logging.error(f"OpenAI API error: {openai_error}")
            # Fallback: create simple groups by file extension
            groups_data = create_fallback_groups(file_info)
        
        # Convert to AIGroup objects
        ai_groups = []
        for i, group_data in enumerate(groups_data):
            # Map file names back to full file objects
            group_files = []
            group_file_names = group_data.get("files", [])
            
            for file in request.files:
                if file.get("name", "") in group_file_names:
                    group_files.append(file)
            
            ai_group = AIGroup(
                id=f"group_{i}_{int(time.time())}",
                name=group_data.get("name", f"Group {i+1}"),
                description=group_data.get("description", ""),
                files=group_files,
                reasoning=group_data.get("reasoning", ""),
                confidence=float(group_data.get("confidence", 0.7))
            )
            ai_groups.append(ai_group)
        
        processing_time = time.time() - start_time
        
        return AutoOrganizeResponse(
            groups=ai_groups,
            processing_time=processing_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error in auto-organize: {e}")
        raise HTTPException(status_code=500, detail=f"Auto-organization failed: {str(e)}")

def create_fallback_groups(file_info: List[Dict]) -> List[Dict]:
    """Create simple groups by file extension when AI fails"""
    groups = {}
    
    for file in file_info:
        ext = file.get("extension", "").lower()
        if not ext:
            ext = "other"
        
        if ext not in groups:
            groups[ext] = {
                "name": f"{ext.upper()} Files" if ext != "other" else "Other Files",
                "description": f"Files with .{ext} extension" if ext != "other" else "Files without clear extensions",
                "reasoning": f"Grouped by file extension: .{ext}" if ext != "other" else "Grouped files without clear extensions",
                "confidence": 0.9,
                "files": []
            }
        
        groups[ext]["files"].append(file.get("name", ""))
    
    return list(groups.values())

@app.post("/api/organize", response_model=OrganizeResponse)
async def organize_files(request: OrganizeRequest):
    """Organize files into folders based on AI groups"""
    try:
        import shutil
        organized_count = 0
        failed_files = []
        failed_details = {}
        for group in request.groups:
            # Create the target folder if it doesn't exist
            # Use the first file's parent directory as the base
            if not group.files:
                continue
            base_dir = os.path.dirname(group.files[0])
            target_folder = os.path.join(base_dir, group.folder_name)
            # Create folder if it doesn't exist
            try:
                os.makedirs(target_folder, exist_ok=True)
            except Exception as e:
                logging.error(f"Failed to create folder {target_folder}: {e}")
                for f in group.files:
                    failed_files.append(f)
                    failed_details[f] = f"Failed to create folder: {e}"
                continue
            # Move each file to the target folder
            for file_path in group.files:
                try:
                    if not os.path.exists(file_path):
                        msg = "File not found"
                        logging.warning(f"{msg}: {file_path}")
                        failed_files.append(file_path)
                        failed_details[file_path] = msg
                        continue
                    file_name = os.path.basename(file_path)
                    target_path = os.path.join(target_folder, file_name)
                    # If file already exists at target, add a number
                    if os.path.exists(target_path):
                        base, ext = os.path.splitext(file_name)
                        counter = 1
                        while os.path.exists(target_path):
                            target_path = os.path.join(target_folder, f"{base}_{counter}{ext}")
                            counter += 1
                    # Move the file
                    shutil.move(file_path, target_path)
                    organized_count += 1
                    logging.info(f"Moved {file_path} to {target_path}")
                except Exception as e:
                    msg = f"Failed to move: {e}"
                    logging.error(f"{msg} for {file_path}")
                    failed_files.append(file_path)
                    failed_details[file_path] = msg
        success = organized_count > 0
        message = f"Successfully organized {organized_count} files"
        if failed_files:
            message += f", {len(failed_files)} files failed"
        return OrganizeResponse(
            success=success,
            message=message,
            organized_count=organized_count,
            failed_files=failed_files,
            failed_details=failed_details
        )
    except Exception as e:
        logging.error(f"Error in organize endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/scan", response_model=ScanResponse)
async def start_scan(request: ScanRequest, background_tasks: BackgroundTasks):
    """Start a directory scan with real-time progress"""
    try:
        # Validate path
        if not os.path.exists(request.path):
            raise HTTPException(status_code=400, detail=f"Path does not exist: {request.path}")
        
        # Generate scan ID with UUID for uniqueness
        scan_id = f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{str(uuid.uuid4())[:8]}"
        
        # Start background scan with progress updates
        background_tasks.add_task(perform_enhanced_scan, scan_id, request)
        
        return ScanResponse(
            scan_id=scan_id,
            status="started",
            message=f"Scan started for path: {request.path}",
            progress=0
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def perform_enhanced_scan(scan_id: str, request: ScanRequest):
    """Perform the actual scan with progress updates"""
    try:
        await broadcast_progress(scan_id, 0, "scanning", "Starting directory scan...")
        
        scanner, _, _ = get_services()
        
        # Override config settings if provided
        if request.max_depth is not None:
            scanner.max_depth = request.max_depth
        if request.include_hidden is not None:
            scanner.include_hidden = request.include_hidden
        
        # Perform scan
        result = scanner.scan_directory(request.path)
        
        # Store result
        scan_results_storage[scan_id] = result
        
        await broadcast_progress(
            scan_id, 
            100, 
            "completed", 
            f"Scan completed! Found {result.total_items} items"
        )
        
        logging.info(f"Scan {scan_id} completed with {result.total_items} items")
        
    except Exception as e:
        logging.error(f"Scan {scan_id} failed: {e}")
        await broadcast_progress(scan_id, 0, "failed", f"Scan failed: {str(e)}")

@app.get("/api/scans")
async def get_scans():
    """Get list of all scans"""
    try:
        scans = []
        for scan_id, result in scan_results_storage.items():
            # Extract basic scan info
            scan_status = {
                "scan_id": scan_id,
                "status": "completed",  # Assume completed if in storage
                "progress": 100,
                "path": getattr(result, 'root_path', '/unknown'),
                "total_items": getattr(result, 'total_items', 0),
                "has_results": True,
                "has_analysis": True  # TODO: Check if analysis was performed
            }
            scans.append(scan_status)
        
        return {"scans": scans}
    except Exception as e:
        logging.error(f"Error getting scans: {e}")
        return {"scans": []}

@app.get("/api/scan/{scan_id}/status")
async def get_scan_status(scan_id: str):
    """Get scan status"""
    if scan_id not in scan_results_storage:
        raise HTTPException(status_code=404, detail="Scan ID not found")
    
    result = scan_results_storage[scan_id]
    if result is None:
        return {"scan_id": scan_id, "status": "failed"}
    elif result:
        return {
            "scan_id": scan_id,
            "status": "completed",
            "total_items": result.total_items,
            "scan_timestamp": result.scan_timestamp
        }
    else:
        return {"scan_id": scan_id, "status": "running"}

@app.get("/api/scan/{scan_id}/results")
async def get_scan_results(scan_id: str):
    """Get complete scan results"""
    if scan_id not in scan_results_storage:
        raise HTTPException(status_code=404, detail="Scan ID not found")
    
    result = scan_results_storage[scan_id]
    if result is None:
        raise HTTPException(status_code=500, detail="Scan failed")
    
    return result.to_dict()

@app.post("/api/analyze/{scan_id}", response_model=GroupsResponse)
async def analyze_similarities(scan_id: str, request: AnalysisRequest, background_tasks: BackgroundTasks):
    """Analyze similarities and create groups"""
    if scan_id not in scan_results_storage:
        raise HTTPException(status_code=404, detail="Scan ID not found")
    
    result = scan_results_storage[scan_id]
    if result is None:
        raise HTTPException(status_code=500, detail="Scan failed")
    
    try:
        # Start background analysis
        background_tasks.add_task(perform_analysis, scan_id, request)
        
        return JSONResponse(
            content={"message": "Analysis started", "scan_id": scan_id}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def perform_analysis(scan_id: str, request: AnalysisRequest):
    """Perform similarity analysis and clustering with progress updates"""
    try:
        await broadcast_progress(scan_id, 0, "analyzing", "Starting similarity analysis...")
        
        _, similarity_analyzer, cluster_manager = get_services()
        
        result = scan_results_storage[scan_id]
        items = result.items
        
        # Find similar items
        await broadcast_progress(scan_id, 30, "analyzing", "Finding similar items...")
        threshold = request.similarity_threshold or similarity_analyzer.name_threshold
        similarity_results = similarity_analyzer.find_similar_items(items, threshold)
        
        # Create groups
        await broadcast_progress(scan_id, 70, "analyzing", "Creating folder groups...")
        groups = cluster_manager.create_folder_groups(
            items, 
            similarity_results,
            similarity_analyzer.suggest_merge_name
        )
        
        # Store analysis results
        analysis_storage[scan_id] = groups
        
        await broadcast_progress(
            scan_id, 
            100, 
            "completed", 
            f"Analysis completed! Created {len(groups)} groups"
        )
        
        logging.info(f"Analysis for {scan_id} completed with {len(groups)} groups")
        
    except Exception as e:
        logging.error(f"Analysis for {scan_id} failed: {e}")
        await broadcast_progress(scan_id, 0, "failed", f"Analysis failed: {str(e)}")

@app.get("/api/analyze/{scan_id}/status")
async def get_analysis_status(scan_id: str):
    """Get analysis status"""
    if scan_id not in scan_results_storage:
        raise HTTPException(status_code=404, detail="Scan ID not found")
    
    if scan_id in analysis_storage:
        groups = analysis_storage[scan_id]
        return {
            "scan_id": scan_id,
            "status": "completed",
            "total_groups": len(groups)
        }
    else:
        return {"scan_id": scan_id, "status": "running"}

@app.get("/api/analyze/{scan_id}/groups", response_model=GroupsResponse)
async def get_analysis_groups(scan_id: str):
    """Get analysis groups"""
    if scan_id not in analysis_storage:
        raise HTTPException(status_code=404, detail="Analysis not found or not completed")
    
    groups = analysis_storage[scan_id]
    
    # Convert groups to dict format
    groups_dict = []
    for group in groups:
        group_dict = {
            "group_id": group.group_id,
            "suggested_name": group.suggested_name,
            "items": [item.to_dict() for item in group.items],
            "total_size_bytes": group.total_size_bytes,
            "confidence_score": group.confidence_score,
            "merge_recommendation": group.merge_recommendation,
            "item_count": len(group.items)
        }
        groups_dict.append(group_dict)
    
    # Get statistics
    cluster_manager = get_services()[2]
    statistics = cluster_manager.get_clustering_statistics(groups)
    
    return GroupsResponse(
        scan_id=scan_id,
        groups=groups_dict,
        statistics=statistics
    )

@app.get("/config")
async def get_config_endpoint():
    """Get current configuration"""
    config = get_config()
    return {
        "app_name": config.app_name,
        "version": config.version,
        "scan_settings": config.scan_settings,
        "similarity_settings": config.similarity_settings,
        "ai_settings": config.ai_settings,
        "output_settings": config.output_settings
    }

@app.delete("/scan/{scan_id}")
async def delete_scan(scan_id: str):
    """Delete scan results"""
    if scan_id in scan_results_storage:
        del scan_results_storage[scan_id]
    if scan_id in analysis_storage:
        del analysis_storage[scan_id]
    
    return {"message": f"Scan {scan_id} deleted"}

@app.get("/api/scan/{scan_id}/duplicates", response_model=DuplicateResponse)
async def find_duplicates(scan_id: str):
    """Find potential duplicate files"""
    if scan_id not in scan_results_storage:
        raise HTTPException(status_code=404, detail="Scan results not found")
    
    result = scan_results_storage[scan_id]
    items = result.items
    
    # Find duplicates by size and name similarity
    duplicates = {}
    potential_savings = 0
    
    for item in items:
        if item.size_bytes and item.size_bytes > 0:
            key = (item.size_bytes, item.name.lower())
            if key not in duplicates:
                duplicates[key] = []
            duplicates[key].append(item)
    
    # Filter to actual duplicates (more than one file)
    duplicate_groups = []
    for (size, name), group_items in duplicates.items():
        if len(group_items) > 1:
            duplicate_groups.append({
                "size_bytes": size,
                "filename": name,
                "items": [item.to_dict() for item in group_items],
                "count": len(group_items),
                "potential_savings": size * (len(group_items) - 1)
            })
            potential_savings += size * (len(group_items) - 1)
    
    # Sort by potential savings
    duplicate_groups.sort(key=lambda x: x["potential_savings"], reverse=True)
    
    # Store duplicate results
    duplicate_storage[scan_id] = duplicate_groups
    
    return DuplicateResponse(
        scan_id=scan_id,
        duplicate_groups=duplicate_groups,
        total_duplicates=len(duplicate_groups),
        potential_savings_bytes=potential_savings
    )

@app.get("/api/files/browse")
async def browse_files(path: str = "/"):
    """Browse files and directories"""
    try:
        import os
        from pathlib import Path
        
        # Security: Ensure path is safe and exists
        if path == "/":
            # On Windows, start with available drives
            if os.name == 'nt':
                import string
                drives = []
                for letter in string.ascii_uppercase:
                    drive_path = f"{letter}:\\"
                    if os.path.exists(drive_path):
                        drives.append({
                            "name": f"Drive {letter}:",
                            "path": drive_path,
                            "type": "directory",
                            "size": None,
                            "modified": None,
                            "extension": None
                        })
                return {"files": drives, "current_path": path}
            else:
                path = "/"
        
        # Convert to Path object for safe handling
        try:
            browse_path = Path(path).resolve()
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid path")
        
        # Check if path exists and is accessible
        if not browse_path.exists():
            raise HTTPException(status_code=404, detail="Path not found")
        
        if not browse_path.is_dir():
            raise HTTPException(status_code=400, detail="Path is not a directory")
        
        files = []
        
        try:
            for item in browse_path.iterdir():
                try:
                    stat = item.stat()
                    file_info = {
                        "name": item.name,
                        "path": str(item),
                        "type": "directory" if item.is_dir() else "file",
                        "size": stat.st_size if item.is_file() else None,
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "extension": item.suffix.lower().lstrip('.') if item.is_file() and item.suffix else None
                    }
                    files.append(file_info)
                except (PermissionError, OSError):
                    # Skip files/directories we can't access
                    continue
        except PermissionError:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        # Sort: directories first, then files, both alphabetically
        files.sort(key=lambda x: (x["type"] == "file", x["name"].lower()))
        
        return {
            "files": files,
            "current_path": str(browse_path)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"File browsing error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# WebSocket endpoint for real-time updates
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time progress updates"""
    await connection_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and handle any incoming messages
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle ping/pong for connection health
            if message.get("type") == "ping":
                await connection_manager.send_personal_message(
                    {"type": "pong", "timestamp": datetime.now().isoformat()}, 
                    websocket
                )
            
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)
    except Exception as e:
        logging.error(f"WebSocket error: {e}")
        connection_manager.disconnect(websocket)

if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Run the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )