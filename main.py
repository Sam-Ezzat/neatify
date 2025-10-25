#!/usr/bin/env python3
"""
Neatify - AI Folder Organizer
Main Entry Point

This is the main entry point for the Neatify application.
It can run in CLI mode or start the web server.
"""

import sys
import os
from pathlib import Path

# Add all necessary paths
project_root = Path(__file__).parent
sys.path.extend([
    str(project_root / "backend"),
    str(project_root / "frontend"),
    str(project_root / "shared")
])

def main():
    """Main entry point"""
    print("🧠 Neatify - AI Folder Organizer v1.0.0")
    print("🚀 Phase 2: AI Enhancements Active")
    print("=" * 50)
    
    if len(sys.argv) > 1 and sys.argv[1] == "server":
        # Start web server
        print("🚀 Starting web server...")
        try:
            from backend.api.main import app
            import uvicorn
            uvicorn.run(app, host="0.0.0.0", port=8000)
        except ImportError as e:
            print(f"❌ Cannot start server: {e}")
            print("💡 Install FastAPI dependencies: pip install fastapi uvicorn")
            sys.exit(1)
    else:
        # Run CLI
        try:
            from frontend.cli.main import cli
            cli()
        except ImportError as e:
            print(f"❌ Cannot start CLI: {e}")
            print("💡 Install CLI dependencies: pip install click tqdm")
            print("💡 For AI features: pip install sentence-transformers openai torch")
            sys.exit(1)

if __name__ == "__main__":
    main()