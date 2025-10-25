"""
Neatify - AI Folder Organizer
File and Directory Scanning Engine (Backend Core)

This module handles scanning directory structures, extracting metadata,
and building a comprehensive database of files and folders for analysis.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import asdict
import logging

# Add shared modules to path
sys.path.append(str(Path(__file__).parent.parent.parent / "shared"))
from models import FileMetadata, ScanResult, AppConfig, ScanException
    
class FolderScanner:
    """Main scanner class for analyzing directory structures"""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self.scan_settings = config.scan_settings
        self.excluded_dirs = set(self.scan_settings.get('excluded_directories', []))
        self.excluded_exts = set(self.scan_settings.get('excluded_extensions', []))
        self.max_depth = self.scan_settings.get('max_depth', 10)
        self.include_hidden = self.scan_settings.get('include_hidden_files', False)
        self.min_file_size = self.scan_settings.get('min_file_size_bytes', 0)
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def scan_directory(self, root_path: str) -> ScanResult:
        """
        Scan a directory tree and extract metadata for all files and folders
        
        Args:
            root_path: Root directory path to start scanning
            
        Returns:
            ScanResult object with metadata and summary
        """
        self.logger.info(f"Starting scan of: {root_path}")
        
        if not os.path.exists(root_path):
            raise ScanException(f"Path does not exist: {root_path}")
            
        metadata_list = []
        root_path_obj = Path(root_path)
        
        try:
            for item_path in self._walk_directory(root_path_obj, 0):
                metadata = self._extract_metadata(item_path, root_path_obj)
                if metadata:
                    metadata_list.append(metadata)
                    
        except PermissionError as e:
            self.logger.warning(f"Permission denied accessing: {e}")
        except Exception as e:
            self.logger.error(f"Error during scan: {e}")
            raise ScanException(f"Scan failed: {e}")
            
        self.logger.info(f"Scan completed. Found {len(metadata_list)} items.")
        
        # Create summary
        summary = self.get_folder_summary(metadata_list)
        
        # Return ScanResult object
        return ScanResult(
            scan_timestamp=datetime.now().isoformat(),
            root_path=str(root_path),
            total_items=len(metadata_list),
            items=metadata_list,
            summary=summary
        )
    
    def _walk_directory(self, path: Path, current_depth: int):
        """Generator to walk through directory tree with depth control"""
        if current_depth > self.max_depth:
            return
            
        try:
            for item in path.iterdir():
                # Skip hidden files if not included
                if not self.include_hidden and item.name.startswith('.'):
                    continue
                    
                # Skip excluded directories
                if item.is_dir() and item.name in self.excluded_dirs:
                    continue
                    
                yield item
                
                # Recursively process subdirectories
                if item.is_dir():
                    yield from self._walk_directory(item, current_depth + 1)
                    
        except PermissionError:
            self.logger.warning(f"Permission denied: {path}")
        except OSError as e:
            self.logger.warning(f"OS error accessing {path}: {e}")
    
    def _extract_metadata(self, item_path: Path, root_path: Path) -> Optional[FileMetadata]:
        """Extract metadata from a file or directory"""
        try:
            stat_info = item_path.stat()
            
            # Calculate relative depth from root
            relative_path = item_path.relative_to(root_path)
            depth = len(relative_path.parts) - 1
            
            # Get file extension
            extension = item_path.suffix.lower() if item_path.is_file() else ""
            
            # Skip excluded extensions
            if extension in self.excluded_exts:
                return None
                
            # Skip files smaller than minimum size
            if item_path.is_file() and stat_info.st_size < self.min_file_size:
                return None
            
            # Format modified date
            modified_date = datetime.fromtimestamp(stat_info.st_mtime).isoformat()
            
            # Determine file type
            file_type = "directory" if item_path.is_dir() else "file"
            
            return FileMetadata(
                path=str(item_path),
                name=item_path.name,
                extension=extension,
                size_bytes=stat_info.st_size,
                modified_date=modified_date,
                parent_folder=str(item_path.parent),
                depth=depth,
                file_type=file_type
            )
            
        except (OSError, PermissionError) as e:
            self.logger.warning(f"Cannot access metadata for {item_path}: {e}")
            return None
    
    def get_folder_summary(self, metadata_list: List[FileMetadata]) -> Dict:
        """Generate summary statistics from metadata list"""
        folders = [m for m in metadata_list if m.file_type == "directory"]
        files = [m for m in metadata_list if m.file_type == "file"]
        
        # Calculate folder sizes by aggregating their contents
        folder_sizes = {}
        for folder in folders:
            folder_files = [f for f in files if f.parent_folder.startswith(folder.path)]
            folder_sizes[folder.path] = sum(f.size_bytes for f in folder_files)
        
        summary = {
            "total_items": len(metadata_list),
            "total_folders": len(folders),
            "total_files": len(files),
            "total_size_bytes": sum(f.size_bytes for f in files),
            "folder_sizes": folder_sizes,
            "file_extensions": self._get_extension_counts(files),
            "depth_distribution": self._get_depth_distribution(metadata_list)
        }
        
        return summary
    
    def _get_extension_counts(self, files: List[FileMetadata]) -> Dict[str, int]:
        """Count files by extension"""
        ext_counts = {}
        for file in files:
            ext = file.extension or "no_extension"
            ext_counts[ext] = ext_counts.get(ext, 0) + 1
        return dict(sorted(ext_counts.items(), key=lambda x: x[1], reverse=True))
    
    def _get_depth_distribution(self, metadata_list: List[FileMetadata]) -> Dict[int, int]:
        """Count items by directory depth"""
        depth_counts = {}
        for item in metadata_list:
            depth_counts[item.depth] = depth_counts.get(item.depth, 0) + 1
        return dict(sorted(depth_counts.items()))

def load_config(config_path: str = "config.json") -> AppConfig:
    """Load configuration from JSON file"""
    try:
        return AppConfig.load_from_file(config_path)
    except FileNotFoundError:
        raise ScanException(f"Config file not found: {config_path}")
    except Exception as e:
        raise ScanException(f"Invalid config file: {e}")

if __name__ == "__main__":
    # Quick test of the scanner
    config = load_config()
    scanner = FolderScanner(config)
    
    # Example usage
    test_path = input("Enter path to scan (or press Enter for current directory): ").strip()
    if not test_path:
        test_path = "."
        
    result = scanner.scan_directory(test_path)
    result.save_to_file("scan_results.json")
    print(f"Scanned {result.total_items} items. Results saved to scan_results.json")