#!/usr/bin/env python3
import sys
import os
from pathlib import Path

# Add the backend directory to the Python path
backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))

# Now try to import
try:
    from api.main import app
    import uvicorn
    
    print("Starting server...")
    uvicorn.run(app, host="127.0.0.1", port=8001)
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()