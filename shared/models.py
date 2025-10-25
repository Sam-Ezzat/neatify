"""
Shared data models and structures for Neatify
Used by both frontend and backend components
"""

from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

@dataclass
class FileMetadata:
    """Data class to store file metadata"""
    path: str
    name: str
    extension: str
    size_bytes: int
    modified_date: str
    parent_folder: str
    depth: int
    file_type: str  # 'file' or 'directory'
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'FileMetadata':
        """Create from dictionary"""
        return cls(**data)

@dataclass
class SimilarityResult:
    """Result of similarity comparison between two items"""
    item1_path: str
    item2_path: str
    similarity_score: float
    similarity_type: str  # 'name', 'content', 'structure'
    confidence: float

@dataclass
class FolderGroup:
    """Group of similar folders/files"""
    group_id: str
    suggested_name: str
    items: List[FileMetadata]
    similarity_scores: List[SimilarityResult]
    total_size_bytes: int
    confidence_score: float
    merge_recommendation: str  # 'merge', 'group', 'keep_separate'

@dataclass
class ScanResult:
    """Complete scan result with metadata and analysis"""
    scan_timestamp: str
    root_path: str
    total_items: int
    items: List[FileMetadata]
    summary: Dict[str, Any]
    groups: Optional[List[FolderGroup]] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'scan_timestamp': self.scan_timestamp,
            'root_path': self.root_path,
            'total_items': self.total_items,
            'items': [item.to_dict() for item in self.items],
            'summary': self.summary,
            'groups': [asdict(group) for group in self.groups] if self.groups else None
        }
    
    def save_to_file(self, filepath: str):
        """Save scan result to JSON file"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load_from_file(cls, filepath: str) -> 'ScanResult':
        """Load scan result from JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Convert back to objects
        items = [FileMetadata.from_dict(item) for item in data['items']]
        groups = None
        if data.get('groups'):
            groups = []
            for group_data in data['groups']:
                group_items = [FileMetadata.from_dict(item) for item in group_data['items']]
                similarity_scores = []
                for sim_data in group_data['similarity_scores']:
                    similarity_scores.append(SimilarityResult(**sim_data))
                
                group = FolderGroup(
                    group_id=group_data['group_id'],
                    suggested_name=group_data['suggested_name'],
                    items=group_items,
                    similarity_scores=similarity_scores,
                    total_size_bytes=group_data['total_size_bytes'],
                    confidence_score=group_data['confidence_score'],
                    merge_recommendation=group_data['merge_recommendation']
                )
                groups.append(group)
        
        return cls(
            scan_timestamp=data['scan_timestamp'],
            root_path=data['root_path'],
            total_items=data['total_items'],
            items=items,
            summary=data['summary'],
            groups=groups
        )

@dataclass
class AppConfig:
    """Application configuration"""
    app_name: str
    version: str
    scan_settings: Dict[str, Any]
    similarity_settings: Dict[str, Any]
    ai_settings: Dict[str, Any]
    output_settings: Dict[str, Any]
    
    @classmethod
    def load_from_file(cls, filepath: str) -> 'AppConfig':
        """Load configuration from JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls(**data)
    
    def save_to_file(self, filepath: str):
        """Save configuration to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(asdict(self), f, indent=2)

class NeatifyException(Exception):
    """Base exception for Neatify application"""
    pass

class ScanException(NeatifyException):
    """Exception during directory scanning"""
    pass

class SimilarityException(NeatifyException):
    """Exception during similarity analysis"""
    pass

class ClusteringException(NeatifyException):
    """Exception during clustering process"""
    pass