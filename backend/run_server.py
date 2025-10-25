#!/usr/bin/env python3
"""
Server startup script for Neatify backend.
This script properly configures the Python path and starts the FastAPI server.
"""

import sys
import os
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Now we can import and run the server
if __name__ == "__main__":
    import uvicorn
    
    print("Starting Neatify backend server...")
    print(f"Backend directory: {backend_dir}")
    print(f"Python path: {sys.path[:3]}...")  # Show first 3 entries
    
    # Start the server
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=[str(backend_dir)],
        log_level="info"
    )