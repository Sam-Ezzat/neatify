"""
Neatify - AI Folder Organizer
Command Line Interface (Frontend CLI)

This module provides the main command-line interface for Neatify,
orchestrating scanning, analysis, and output generation.
"""

import sys
import os
import json
from pathlib import Path
from typing import Optional, List
import logging
import argparse
from datetime import datetime

# CLI utilities
import click
from tqdm import tqdm

# Add shared and backend modules to path
backend_path = str(Path(__file__).parent.parent.parent / "backend")
shared_path = str(Path(__file__).parent.parent.parent / "shared")
sys.path.extend([backend_path, shared_path])

from models import FileMetadata, ScanResult, FolderGroup, AppConfig
from core.scan_engine import FolderScanner, load_config
from ai.similarity import SimilarityAnalyzer
from core.cluster_manager import ClusterManager

class NeatifyCLI:
    """Main CLI application class"""
    
    def __init__(self, config_path: str = "config.json"):
        """Initialize CLI with configuration"""
        try:
            self.config = load_config(config_path)
        except Exception as e:
            print(f"Warning: Could not load config from {config_path}: {e}")
            print("Using default configuration...")
            self.config = self._create_default_config()
        
        # Initialize backend services
        self.scanner = FolderScanner(self.config)
        self.similarity_analyzer = SimilarityAnalyzer(self.config)
        self.cluster_manager = ClusterManager(self.config)
        
        # Setup logging
        log_level = logging.INFO if self.config.output_settings.get('verbose_logging', True) else logging.WARNING
        logging.basicConfig(level=log_level, format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
    
    def _create_default_config(self) -> AppConfig:
        """Create default configuration"""
        return AppConfig(
            app_name="Neatify",
            version="1.0.0",
            scan_settings={
                "max_depth": 10,
                "include_hidden_files": False,
                "min_file_size_bytes": 0,
                "excluded_extensions": [".tmp", ".cache", ".log"],
                "excluded_directories": ["node_modules", "__pycache__", ".git", "venv", "env"]
            },
            similarity_settings={
                "name_similarity_threshold": 0.7,
                "fuzzy_match_threshold": 80,
                "clustering_algorithm": "kmeans",
                "min_cluster_size": 2,
                "max_clusters": 50
            },
            ai_settings={
                "use_openai": False,
                "openai_api_key": "",
                "model_name": "gpt-3.5-turbo",
                "embedding_model": "sentence-transformers/all-MiniLM-L6-v2"
            },
            output_settings={
                "output_format": "json",
                "output_filename": "suggested_folders.json",
                "create_backup": True,
                "verbose_logging": True
            }
        )
    
    def scan_directory(self, path: str, output_file: Optional[str] = None) -> ScanResult:
        """
        Scan a directory and return results
        
        Args:
            path: Directory path to scan
            output_file: Optional output file for scan results
            
        Returns:
            ScanResult object
        """
        print(f"🔍 Scanning directory: {path}")
        
        try:
            # Perform scan with progress
            with tqdm(desc="Scanning files", unit="files") as pbar:
                def update_progress():
                    pbar.update(1)
                
                # Note: In a real implementation, you'd need to modify the scanner 
                # to support progress callbacks
                result = self.scanner.scan_directory(path)
                pbar.total = result.total_items
                pbar.update(result.total_items)
            
            print(f"✅ Scan completed! Found {result.total_items} items")
            print(f"   📁 Directories: {result.summary.get('total_folders', 0)}")
            print(f"   📄 Files: {result.summary.get('total_files', 0)}")
            print(f"   💾 Total size: {self._format_size(result.summary.get('total_size_bytes', 0))}")
            
            # Save results if requested
            if output_file:
                result.save_to_file(output_file)
                print(f"💾 Scan results saved to: {output_file}")
            
            return result
            
        except Exception as e:
            print(f"❌ Scan failed: {e}")
            raise
    
    def analyze_similarities(self, scan_result: ScanResult, 
                           threshold: Optional[float] = None) -> List[FolderGroup]:
        """
        Analyze similarities and create groups
        
        Args:
            scan_result: ScanResult from directory scan
            threshold: Similarity threshold (uses config default if None)
            
        Returns:
            List of FolderGroup objects
        """
        print(f"🤖 Analyzing similarities...")
        
        items = scan_result.items
        if not items:
            print("⚠️  No items to analyze")
            return []
        
        try:
            # Find similar items
            print(f"   Comparing {len(items)} items...")
            with tqdm(desc="Finding similarities", total=len(items)*(len(items)-1)//2) as pbar:
                similarity_results = self.similarity_analyzer.find_similar_items(items, threshold)
                pbar.update(pbar.total)
            
            print(f"   Found {len(similarity_results)} similar pairs")
            
            # Create groups
            print(f"   Creating groups...")
            groups = self.cluster_manager.create_folder_groups(
                items, 
                similarity_results,
                self.similarity_analyzer.suggest_merge_name
            )
            
            print(f"✅ Analysis completed! Created {len(groups)} groups")
            
            return groups
            
        except Exception as e:
            print(f"❌ Analysis failed: {e}")
            raise
    
    def display_groups(self, groups: List[FolderGroup], show_details: bool = False):
        """Display groups in a formatted way"""
        if not groups:
            print("No groups found.")
            return
        
        print(f"\n📊 Found {len(groups)} groups:")
        print("=" * 60)
        
        for i, group in enumerate(groups, 1):
            confidence_emoji = "🔥" if group.confidence_score > 0.8 else "⭐" if group.confidence_score > 0.6 else "💡"
            recommendation_emoji = {
                "merge": "🔗",
                "group": "📁", 
                "keep_separate": "🔄"
            }.get(group.merge_recommendation, "❓")
            
            print(f"\n{i}. {confidence_emoji} {group.suggested_name}")
            print(f"   Confidence: {group.confidence_score:.2f} | "
                  f"Items: {len(group.items)} | "
                  f"Size: {self._format_size(group.total_size_bytes)} | "
                  f"Recommendation: {recommendation_emoji} {group.merge_recommendation}")
            
            if show_details:
                print(f"   Items:")
                for item in group.items:
                    item_emoji = "📁" if item.file_type == "directory" else "📄"
                    print(f"     {item_emoji} {item.name} ({self._format_size(item.size_bytes)})")
    
    def save_groups(self, groups: List[FolderGroup], output_file: str):
        """Save groups to JSON file"""
        try:
            # Convert groups to dict format
            groups_dict = []
            for group in groups:
                group_dict = {
                    "group_id": group.group_id,
                    "suggested_name": group.suggested_name,
                    "items": [item.to_dict() for item in group.items],
                    "similarity_scores": [
                        {
                            "item1_path": sim.item1_path,
                            "item2_path": sim.item2_path,
                            "similarity_score": sim.similarity_score,
                            "similarity_type": sim.similarity_type,
                            "confidence": sim.confidence
                        }
                        for sim in group.similarity_scores
                    ],
                    "total_size_bytes": group.total_size_bytes,
                    "confidence_score": group.confidence_score,
                    "merge_recommendation": group.merge_recommendation
                }
                groups_dict.append(group_dict)
            
            # Save with metadata
            output_data = {
                "timestamp": datetime.now().isoformat(),
                "total_groups": len(groups),
                "groups": groups_dict,
                "statistics": self.cluster_manager.get_clustering_statistics(groups)
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Groups saved to: {output_file}")
            
        except Exception as e:
            print(f"❌ Failed to save groups: {e}")
            raise
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format"""
        if size_bytes == 0:
            return "0 B"
        
        units = ["B", "KB", "MB", "GB", "TB"]
        size = float(size_bytes)
        unit_index = 0
        
        while size >= 1024 and unit_index < len(units) - 1:
            size /= 1024
            unit_index += 1
        
        if unit_index == 0:
            return f"{int(size)} {units[unit_index]}"
        else:
            return f"{size:.1f} {units[unit_index]}"

@click.group()
@click.version_option(version="1.0.0", prog_name="Neatify")
def cli():
    """🧠 Neatify - AI-powered folder organization tool"""
    pass

@cli.command()
@click.argument('path', type=click.Path(exists=True))
@click.option('--output', '-o', help='Output file for scan results')
@click.option('--config', '-c', default='config.json', help='Configuration file path')
def scan(path: str, output: Optional[str], config: str):
    """🔍 Scan a directory for files and folders"""
    try:
        neatify = NeatifyCLI(config)
        result = neatify.scan_directory(path, output)
        print(f"\n📈 Scan Summary:")
        print(f"   Root path: {result.root_path}")
        print(f"   Scan time: {result.scan_timestamp}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

@cli.command()
@click.argument('path', type=click.Path(exists=True))
@click.option('--threshold', '-t', type=float, help='Similarity threshold (0.0-1.0)')
@click.option('--output', '-o', help='Output file for groups')
@click.option('--details', '-d', is_flag=True, help='Show detailed group information')
@click.option('--config', '-c', default='config.json', help='Configuration file path')
def analyze(path: str, threshold: Optional[float], output: Optional[str], 
           details: bool, config: str):
    """🤖 Analyze directory and suggest folder organization"""
    try:
        neatify = NeatifyCLI(config)
        
        # First scan
        scan_result = neatify.scan_directory(path)
        
        # Then analyze
        groups = neatify.analyze_similarities(scan_result, threshold)
        
        # Display results
        neatify.display_groups(groups, details)
        
        # Save if requested
        if output:
            neatify.save_groups(groups, output)
        
        # Print statistics
        stats = neatify.cluster_manager.get_clustering_statistics(groups)
        print(f"\n📊 Statistics:")
        print(f"   Average group size: {stats['average_group_size']:.1f}")
        print(f"   Single item groups: {stats['single_item_groups']}")
        print(f"   Average confidence: {stats['average_confidence']:.2f}")
        
        # Show AI status
        ai_status = neatify.similarity_analyzer.get_ai_status()
        if ai_status['enhanced_ai_available']:
            print(f"\n🤖 AI Status: {'✅ Enhanced' if ai_status['models_loaded'] else '⚠️ Basic only'}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

@cli.command()
@click.argument('path', type=click.Path(exists=True))
@click.option('--output', '-o', help='Output file for duplicate report')
@click.option('--config', '-c', default='config.json', help='Configuration file path')
def duplicates(path: str, output: Optional[str], config: str):
    """🔍 Find duplicate files using AI analysis"""
    try:
        neatify = NeatifyCLI(config)
        
        # Scan directory
        scan_result = neatify.scan_directory(path)
        
        # Find duplicates
        print(f"🔍 Searching for duplicate files...")
        duplicates = neatify.similarity_analyzer.find_duplicate_files(scan_result.items)
        
        if not duplicates:
            print("✅ No duplicate files found!")
            return
        
        print(f"🔥 Found {len(duplicates)} groups of duplicate files:")
        print("=" * 60)
        
        total_wasted_space = 0
        for i, group in enumerate(duplicates, 1):
            group_size = group[0].size_bytes if group else 0
            wasted_space = group_size * (len(group) - 1)
            total_wasted_space += wasted_space
            
            print(f"\n{i}. Duplicate group ({len(group)} files)")
            print(f"   Size: {neatify._format_size(group_size)} each")
            print(f"   Wasted space: {neatify._format_size(wasted_space)}")
            
            for item in group:
                print(f"     📄 {item.path}")
        
        print(f"\n💾 Total wasted space: {neatify._format_size(total_wasted_space)}")
        
        # Save report if requested
        if output:
            duplicate_data = {
                "timestamp": datetime.now().isoformat(),
                "total_groups": len(duplicates),
                "total_wasted_bytes": total_wasted_space,
                "groups": [
                    {
                        "group_id": i,
                        "file_size": group[0].size_bytes,
                        "duplicate_count": len(group),
                        "wasted_bytes": group[0].size_bytes * (len(group) - 1),
                        "files": [item.to_dict() for item in group]
                    }
                    for i, group in enumerate(duplicates, 1)
                ]
            }
            
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(duplicate_data, f, indent=2, ensure_ascii=False)
            print(f"💾 Duplicate report saved to: {output}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

@cli.command()
@click.option('--config', '-c', default='config.json', help='Configuration file path')
def ai_status(config: str):
    """🤖 Show AI enhancement status"""
    try:
        neatify = NeatifyCLI(config)
        ai_status = neatify.similarity_analyzer.get_ai_status()
        
        print("🤖 Neatify AI Enhancement Status")
        print("=" * 40)
        
        if ai_status['enhanced_ai_available']:
            print("✅ Enhanced AI Module: Available")
            
            model_info = ai_status['model_info']
            print(f"✅ Embeddings Available: {model_info.get('embeddings_available', False)}")
            print(f"✅ Embedding Model Loaded: {model_info.get('embedding_model', False)}")
            print(f"✅ OpenAI Client: {model_info.get('openai_client', False)}")
            print(f"✅ Content Analysis: {model_info.get('content_analysis', False)}")
            print(f"📝 Cache Size: {model_info.get('cache_size', 0)} embeddings")
            
            # Show capabilities
            print(f"\n🎯 Available Features:")
            print(f"   • Semantic similarity analysis")
            print(f"   • Content-based file comparison")
            print(f"   • Advanced duplicate detection")
            if model_info.get('openai_client'):
                print(f"   • GPT-powered folder naming")
            else:
                print(f"   • Fallback folder naming (GPT not configured)")
        else:
            print("⚠️  Enhanced AI Module: Not Available")
            print("💡 Install AI dependencies:")
            print("   pip install sentence-transformers openai torch Pillow imagehash python-magic")
            print("\n🎯 Current Features:")
            print("   • Basic fuzzy matching")
            print("   • Simple clustering")
            print("   • Rule-based naming")
        
        # Show configuration
        print(f"\n⚙️ Configuration:")
        ai_settings = neatify.config.ai_settings
        print(f"   OpenAI Enabled: {ai_settings.get('use_openai', False)}")
        print(f"   Embedding Model: {ai_settings.get('embedding_model', 'Not set')}")
        print(f"   Content Analysis: {ai_settings.get('enable_content_analysis', False)}")
        print(f"   Semantic Similarity: {ai_settings.get('enable_semantic_similarity', False)}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

@cli.command()
@click.option('--config', '-c', default='config.json', help='Configuration file path')
def config_show(config: str):
    """⚙️ Show current configuration"""
    try:
        neatify = NeatifyCLI(config)
        print("📋 Current Configuration:")
        print("=" * 40)
        print(f"App: {neatify.config.app_name} v{neatify.config.version}")
        print(f"Scan settings: {json.dumps(neatify.config.scan_settings, indent=2)}")
        print(f"Similarity settings: {json.dumps(neatify.config.similarity_settings, indent=2)}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

@cli.command()
def version():
    """📋 Show version information"""
    print("🧠 Neatify v1.0.0")
    print("AI-powered folder organization tool")
    print("Built with ❤️ for better file management")

if __name__ == "__main__":
    cli()