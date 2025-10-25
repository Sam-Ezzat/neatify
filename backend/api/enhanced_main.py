"""
Neatify - AI Folder Organizer
Enhanced FastAPI Backend Server (Phase 3)

This module provides REST API endpoints and WebSocket support for the web interface
with real-time progress updates and enhanced AI features.
"""

import sys
import os
import json
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Set
import logging
from datetime import datetime
import uuid

# FastAPI imports
from fastapi import FastAPI, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn

# Add shared and backend modules to path
backend_path = str(Path(__file__).parent.parent)
shared_path = str(Path(__file__).parent.parent.parent / "shared")
sys.path.extend([backend_path, shared_path])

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
    use_gpt_naming: Optional[bool] = True

class AnalysisRequest(BaseModel):
    scan_result_id: str
    similarity_threshold: Optional[float] = None
    use_gpt_naming: Optional[bool] = True
    clustering_algorithm: Optional[str] = None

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
    ai_enhanced: bool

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
    enhanced_ai_available: bool

class DuplicateResponse(BaseModel):
    scan_id: str
    duplicate_groups: List[Dict]
    total_duplicates: int
    potential_savings_bytes: int

# Global variables
active_scans: Dict[str, Dict] = {}
scan_results_storage: Dict[str, ScanResult] = {}
analysis_storage: Dict[str, List[FolderGroup]] = {}
duplicate_storage: Dict[str, List[Dict]] = {}

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Neatify - AI Folder Organizer",
    description="Enhanced backend API for the AI-powered folder organization tool",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://127.0.0.1:3000", 
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize global components
config = load_config()
scanner = FolderScanner(config)
analyzer = SimilarityAnalyzer(config)
cluster_manager = ClusterManager(config)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")

    async def broadcast(self, message: dict):
        if not self.active_connections:
            return
            
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error broadcasting message: {e}")
                disconnected.append(connection)
        
        # Remove disconnected connections
        for conn in disconnected:
            self.disconnect(conn)

connection_manager = ConnectionManager()

# Helper functions
def generate_scan_id() -> str:
    """Generate a unique scan ID"""
    return f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{str(uuid.uuid4())[:8]}"

async def broadcast_progress(scan_id: str, progress: float, status: str, message: str = "", current_item: str = None):
    """Broadcast progress update to all connected WebSocket clients"""
    update = {
        "type": "progress",
        "scan_id": scan_id,
        "progress": round(progress, 2),
        "status": status,
        "message": message,
        "current_item": current_item,
        "timestamp": datetime.now().isoformat()
    }
    await connection_manager.broadcast(update)

# API Routes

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
        "ai_enabled": config.get("ai", {}).get("enabled", False),
        "active_connections": len(connection_manager.active_connections),
        "active_scans": len(active_scans)
    }

@app.get("/api/ai/status", response_model=AIStatusResponse)
async def get_ai_status():
    """Get AI capabilities status"""
    try:
        # Check if analyzer has AI status method
        if hasattr(analyzer, 'get_ai_status'):
            ai_status = analyzer.get_ai_status()
            return AIStatusResponse(
                embeddings_available=ai_status.get("embeddings_available", False),
                gpt_available=ai_status.get("gpt_available", False),
                image_analysis_available=ai_status.get("image_analysis_available", False),
                models_loaded=ai_status.get("models_loaded", False),
                api_key_configured=ai_status.get("api_key_configured", False),
                enhanced_ai_available=ai_status.get("enhanced_ai_available", False)
            )
        else:
            # Fallback for basic analyzer
            return AIStatusResponse(
                embeddings_available=False,
                gpt_available=False,
                image_analysis_available=False,
                models_loaded=False,
                api_key_configured=bool(config.get("ai", {}).get("openai_api_key")),
                enhanced_ai_available=False
            )
    except Exception as e:
        logger.error(f"Error getting AI status: {e}")
        return AIStatusResponse(
            embeddings_available=False,
            gpt_available=False,
            image_analysis_available=False,
            models_loaded=False,
            api_key_configured=False,
            enhanced_ai_available=False
        )

@app.post("/api/scan", response_model=ScanResponse)
async def start_scan(request: ScanRequest, background_tasks: BackgroundTasks):
    """Start a directory scan with real-time progress"""
    try:
        # Validate path
        if not os.path.exists(request.path):
            raise HTTPException(status_code=400, detail=f"Path does not exist: {request.path}")
        
        # Generate scan ID
        scan_id = generate_scan_id()
        
        # Initialize scan tracking
        active_scans[scan_id] = {
            "status": "starting",
            "progress": 0,
            "start_time": datetime.now(),
            "path": request.path,
            "settings": request.dict()
        }
        
        # Start background scan
        background_tasks.add_task(perform_enhanced_scan, scan_id, request)
        
        return ScanResponse(
            scan_id=scan_id,
            status="started",
            message=f"Scan started for path: {request.path}",
            progress=0
        )
        
    except Exception as e:
        logger.error(f"Error starting scan: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def perform_enhanced_scan(scan_id: str, request: ScanRequest):
    """Perform the actual scan with progress updates"""
    try:
        # Update status
        active_scans[scan_id]["status"] = "scanning"
        await broadcast_progress(scan_id, 0, "scanning", "Starting directory scan...")
        
        # Create a custom scanner with progress callback
        async def progress_callback(current: int, total: int, current_path: str = ""):
            progress = (current / total * 100) if total > 0 else 0
            await broadcast_progress(
                scan_id, 
                progress, 
                "scanning", 
                f"Scanning files... {current}/{total}",
                current_path
            )
        
        # Override scanner settings if provided
        scan_settings = {}
        if request.max_depth is not None:
            scan_settings["max_depth"] = request.max_depth
        if request.include_hidden is not None:
            scan_settings["include_hidden_files"] = request.include_hidden
        
        # Perform scan (note: actual progress callback integration would require modifying scan_engine.py)
        result = scanner.scan_directory(request.path, **scan_settings)
        
        # Store result
        scan_results_storage[scan_id] = result
        active_scans[scan_id]["status"] = "completed"
        active_scans[scan_id]["progress"] = 100
        active_scans[scan_id]["total_items"] = result.total_items
        
        await broadcast_progress(
            scan_id, 
            100, 
            "completed", 
            f"Scan completed! Found {result.total_items} items"
        )
        
        logger.info(f"Scan {scan_id} completed with {result.total_items} items")
        
    except Exception as e:
        logger.error(f"Scan {scan_id} failed: {e}")
        active_scans[scan_id]["status"] = "failed"
        active_scans[scan_id]["error"] = str(e)
        await broadcast_progress(scan_id, 0, "failed", f"Scan failed: {str(e)}")

@app.get("/api/scan/{scan_id}/status")
async def get_scan_status(scan_id: str):
    """Get scan status and progress"""
    if scan_id not in active_scans:
        raise HTTPException(status_code=404, detail="Scan ID not found")
    
    scan_info = active_scans[scan_id]
    result = scan_results_storage.get(scan_id)
    
    return {
        "scan_id": scan_id,
        "status": scan_info["status"],
        "progress": scan_info.get("progress", 0),
        "path": scan_info["path"],
        "start_time": scan_info["start_time"].isoformat(),
        "total_items": scan_info.get("total_items"),
        "error": scan_info.get("error"),
        "has_results": result is not None,
        "has_analysis": scan_id in analysis_storage
    }

@app.get("/api/scan/{scan_id}/results")
async def get_scan_results(scan_id: str):
    """Get complete scan results"""
    if scan_id not in scan_results_storage:
        raise HTTPException(status_code=404, detail="Scan results not found")
    
    result = scan_results_storage[scan_id]
    if result is None:
        raise HTTPException(status_code=500, detail="Scan failed")
    
    return {
        "scan_id": scan_id,
        "result": result.to_dict(),
        "summary": {
            "total_items": result.total_items,
            "root_path": result.root_path,
            "scan_timestamp": result.scan_timestamp,
            "total_size_bytes": sum(item.size_bytes for item in result.items if item.size_bytes),
            "file_types": list(set(Path(item.path).suffix.lower() for item in result.items if Path(item.path).suffix))
        }
    }

@app.post("/api/analyze/{scan_id}")
async def analyze_similarities(scan_id: str, request: AnalysisRequest, background_tasks: BackgroundTasks):
    """Analyze similarities and create groups with AI enhancement"""
    if scan_id not in scan_results_storage:
        raise HTTPException(status_code=404, detail="Scan results not found")
    
    result = scan_results_storage[scan_id]
    if result is None:
        raise HTTPException(status_code=500, detail="Scan failed")
    
    try:
        # Start background analysis
        background_tasks.add_task(perform_enhanced_analysis, scan_id, request)
        
        return {"message": "Analysis started", "scan_id": scan_id}
        
    except Exception as e:
        logger.error(f"Error starting analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def perform_enhanced_analysis(scan_id: str, request: AnalysisRequest):
    """Perform similarity analysis with AI enhancement and progress updates"""
    try:
        await broadcast_progress(scan_id, 0, "analyzing", "Starting similarity analysis...")
        
        result = scan_results_storage[scan_id]
        items = result.items
        
        # Step 1: Basic similarity analysis
        await broadcast_progress(scan_id, 20, "analyzing", "Finding similar items...")
        threshold = request.similarity_threshold or analyzer.name_threshold
        similarity_results = analyzer.find_similar_items(items, threshold)
        
        # Step 2: AI enhancement if enabled
        ai_enhanced = False
        if request.use_gpt_naming and hasattr(analyzer, 'get_ai_status'):
            ai_status = analyzer.get_ai_status()
            if ai_status.get("enhanced_ai_available", False):
                await broadcast_progress(scan_id, 40, "analyzing", "Applying AI enhancements...")
                # Enhanced AI analysis would go here
                ai_enhanced = True
        
        # Step 3: Clustering
        await broadcast_progress(scan_id, 60, "analyzing", "Creating folder groups...")
        algorithm = request.clustering_algorithm or "kmeans"
        
        if hasattr(cluster_manager, 'set_algorithm'):
            cluster_manager.set_algorithm(algorithm)
        
        groups = cluster_manager.create_folder_groups(
            items, 
            similarity_results,
            analyzer.suggest_merge_name
        )
        
        # Step 4: AI naming if available
        if ai_enhanced and hasattr(analyzer, 'enhance_group_names'):
            await broadcast_progress(scan_id, 80, "analyzing", "Generating AI-powered names...")
            groups = analyzer.enhance_group_names(groups)
        
        # Store analysis results
        analysis_storage[scan_id] = groups
        
        await broadcast_progress(
            scan_id, 
            100, 
            "completed", 
            f"Analysis completed! Created {len(groups)} groups"
        )
        
        logger.info(f"Analysis for {scan_id} completed with {len(groups)} groups")
        
    except Exception as e:
        logger.error(f"Analysis for {scan_id} failed: {e}")
        await broadcast_progress(scan_id, 0, "failed", f"Analysis failed: {str(e)}")

@app.get("/api/analyze/{scan_id}/groups", response_model=GroupsResponse)
async def get_analysis_groups(scan_id: str):
    """Get analysis groups with enhanced information"""
    if scan_id not in analysis_storage:
        raise HTTPException(status_code=404, detail="Analysis not found or not completed")
    
    groups = analysis_storage[scan_id]
    
    # Convert groups to enhanced dict format
    groups_dict = []
    for group in groups:
        group_dict = {
            "group_id": group.group_id,
            "suggested_name": group.suggested_name,
            "items": [item.to_dict() for item in group.items],
            "total_size_bytes": group.total_size_bytes,
            "confidence_score": group.confidence_score,
            "merge_recommendation": group.merge_recommendation,
            "item_count": len(group.items),
            "file_types": list(set(Path(item.path).suffix.lower() for item in group.items if Path(item.path).suffix)),
            "avg_file_size": group.total_size_bytes / len(group.items) if group.items else 0,
            "creation_date_range": {
                "min": min((item.created_date for item in group.items if item.created_date), default=None),
                "max": max((item.created_date for item in group.items if item.created_date), default=None)
            }
        }
        groups_dict.append(group_dict)
    
    # Get enhanced statistics
    statistics = cluster_manager.get_clustering_statistics(groups)
    statistics.update({
        "ai_enhanced": any(hasattr(group, 'ai_enhanced') for group in groups),
        "total_files": sum(len(group.items) for group in groups),
        "total_size_gb": sum(group.total_size_bytes for group in groups) / (1024**3),
        "avg_confidence": sum(group.confidence_score for group in groups) / len(groups) if groups else 0
    })
    
    return GroupsResponse(
        scan_id=scan_id,
        groups=groups_dict,
        statistics=statistics,
        ai_enhanced=statistics.get("ai_enhanced", False)
    )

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
            key = (item.size_bytes, Path(item.path).name.lower())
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

@app.get("/api/config")
async def get_config_endpoint():
    """Get current configuration"""
    return {
        "app_name": config.get("app_name", "Neatify"),
        "version": config.get("version", "1.0.0"),
        "scan_settings": config.get("scan_settings", {}),
        "similarity_settings": config.get("similarity_settings", {}),
        "ai_settings": {k: v for k, v in config.get("ai_settings", {}).items() if k != "openai_api_key"},
        "output_settings": config.get("output_settings", {})
    }

@app.post("/api/config")
async def update_config(request: ConfigUpdateRequest):
    """Update configuration settings"""
    try:
        config_path = Path("config.json")
        
        if config_path.exists():
            with open(config_path, 'r') as f:
                current_config = json.load(f)
        else:
            current_config = {}
        
        # Update sections
        if request.ai_settings:
            current_config.setdefault("ai_settings", {}).update(request.ai_settings)
        if request.scan_settings:
            current_config.setdefault("scan_settings", {}).update(request.scan_settings)
        if request.similarity_settings:
            current_config.setdefault("similarity_settings", {}).update(request.similarity_settings)
        
        # Save updated config
        with open(config_path, 'w') as f:
            json.dump(current_config, f, indent=2)
        
        # Reload global config
        global config, scanner, analyzer, cluster_manager
        config = load_config()
        scanner = FolderScanner(config)
        analyzer = SimilarityAnalyzer(config)
        cluster_manager = ClusterManager(config)
        
        return {"message": "Configuration updated successfully"}
        
    except Exception as e:
        logger.error(f"Error updating config: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/scan/{scan_id}")
async def delete_scan(scan_id: str):
    """Delete scan and analysis results"""
    deleted_items = []
    
    if scan_id in active_scans:
        del active_scans[scan_id]
        deleted_items.append("scan_info")
    
    if scan_id in scan_results_storage:
        del scan_results_storage[scan_id]
        deleted_items.append("scan_results")
    
    if scan_id in analysis_storage:
        del analysis_storage[scan_id]
        deleted_items.append("analysis_results")
    
    if scan_id in duplicate_storage:
        del duplicate_storage[scan_id]
        deleted_items.append("duplicate_results")
    
    if not deleted_items:
        raise HTTPException(status_code=404, detail="Scan ID not found")
    
    return {"message": f"Deleted {', '.join(deleted_items)} for scan {scan_id}"}

@app.get("/api/scans")
async def list_scans():
    """List all scans with their status"""
    scans = []
    for scan_id in set(list(active_scans.keys()) + list(scan_results_storage.keys())):
        scan_info = active_scans.get(scan_id, {})
        result = scan_results_storage.get(scan_id)
        
        scan_data = {
            "scan_id": scan_id,
            "status": scan_info.get("status", "unknown"),
            "path": scan_info.get("path", "unknown"),
            "start_time": scan_info.get("start_time", datetime.now()).isoformat(),
            "progress": scan_info.get("progress", 0),
            "total_items": scan_info.get("total_items") or (result.total_items if result else None),
            "has_results": result is not None,
            "has_analysis": scan_id in analysis_storage,
            "has_duplicates": scan_id in duplicate_storage
        }
        scans.append(scan_data)
    
    return {"scans": scans, "total": len(scans)}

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
        logger.error(f"WebSocket error: {e}")
        connection_manager.disconnect(websocket)

if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run the server
    uvicorn.run(
        "enhanced_main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )