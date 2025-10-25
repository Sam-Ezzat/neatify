"""
Simple test to debug the server startup issue
"""

import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Add shared path like main.py does
backend_path = str(Path(__file__).parent)
shared_path = str(Path(__file__).parent.parent / "shared")
sys.path.extend([backend_path, shared_path])

print(f"Backend path: {backend_path}")
print(f"Shared path: {shared_path}")
print(f"Python path: {sys.path[:5]}")  # First 5 entries

print("Testing imports...")

try:
    print("1. Testing basic imports...")
    import os
    from dotenv import load_dotenv
    print("✅ Basic imports successful")
    
    print("2. Testing environment loading...")
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(env_path)
    openai_key = os.getenv("OPENAI_API_KEY", "")
    print(f"✅ Environment loaded. API key present: {bool(openai_key)}")
    
    print("3. Testing FastAPI imports...")
    from fastapi import FastAPI
    print("✅ FastAPI imports successful")
    
    print("4. Testing custom imports...")
    from models import FileMetadata
    print("✅ Models import successful")
    
    from core.scan_engine import FolderScanner
    print("✅ FolderScanner import successful")
    
    from ai.similarity import SimilarityAnalyzer
    print("✅ SimilarityAnalyzer import successful")
    
    from core.cluster_manager import ClusterManager
    print("✅ ClusterManager import successful")
    
    print("5. Testing configuration...")
    from core.scan_engine import load_config
    config = load_config()
    print(f"✅ Configuration loaded: {type(config)}")
    
    print("6. Testing service initialization...")
    scanner = FolderScanner(config)
    print(f"✅ Scanner created: {type(scanner)}")
    
    analyzer = SimilarityAnalyzer(config)
    print(f"✅ Analyzer created: {type(analyzer)}")
    
    cluster_manager = ClusterManager(config)
    print(f"✅ Cluster manager created: {type(cluster_manager)}")
    
    print("🎉 All tests passed! The issue might be elsewhere.")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()