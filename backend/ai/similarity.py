"""
Neatify - AI Folder Organizer
AI Similarity Analysis Module (Backend AI) - Phase 2 Enhanced

This module provides comprehensive similarity analysis including:
- Fuzzy matching and basic similarity (Phase 1)
- Semantic embeddings and AI-powered analysis (Phase 2)
- Content-based similarity and duplicate detection
"""

import os
import sys
import re
import difflib
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import logging
import math

# Fuzzy matching
from fuzzywuzzy import fuzz, process
import numpy as np

# Add shared modules to path
sys.path.append(str(Path(__file__).parent.parent.parent / "shared"))
from models import FileMetadata, SimilarityResult, AppConfig, SimilarityException

# Import enhanced AI (with fallback)
try:
    from .enhanced_ai import EnhancedAIAnalyzer
    ENHANCED_AI_AVAILABLE = True
except ImportError:
    ENHANCED_AI_AVAILABLE = False

class SimilarityAnalyzer:
    """Analyzes similarity between files and folders with AI enhancements"""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self.similarity_settings = config.similarity_settings
        self.name_threshold = self.similarity_settings.get('name_similarity_threshold', 0.7)
        self.fuzzy_threshold = self.similarity_settings.get('fuzzy_match_threshold', 80)
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Initialize enhanced AI if available
        self.enhanced_ai = None
        if ENHANCED_AI_AVAILABLE:
            try:
                self.enhanced_ai = EnhancedAIAnalyzer(config)
                if self.enhanced_ai.is_model_available():
                    self.logger.info("Enhanced AI features enabled")
                else:
                    self.logger.info("Enhanced AI initialized but models not available")
            except Exception as e:
                self.logger.warning(f"Enhanced AI initialization failed: {e}")
        else:
            self.logger.info("Enhanced AI not available - using basic similarity only")
        
        # Common words to filter out for better similarity
        self.common_words = {
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before',
            'after', 'above', 'below', 'between', 'among', 'file', 'folder',
            'new', 'old', 'copy', 'backup', 'temp', 'tmp', 'document', 'doc'
        }
    
    def calculate_name_similarity(self, name1: str, name2: str) -> float:
        """
        Calculate similarity between two names using multiple algorithms
        
        Args:
            name1, name2: Names to compare
            
        Returns:
            Similarity score between 0 and 1
        """
        if not name1 or not name2:
            return 0.0
            
        # Normalize names
        norm1 = self._normalize_name(name1)
        norm2 = self._normalize_name(name2)
        
        if norm1 == norm2:
            return 1.0
            
        # Multiple similarity measures
        scores = []
        
        # 1. Fuzzy ratio
        fuzzy_score = fuzz.ratio(norm1, norm2) / 100.0
        scores.append(fuzzy_score)
        
        # 2. Partial ratio (subsequence matching)
        partial_score = fuzz.partial_ratio(norm1, norm2) / 100.0
        scores.append(partial_score)
        
        # 3. Token sort ratio (word order independent)
        token_sort_score = fuzz.token_sort_ratio(norm1, norm2) / 100.0
        scores.append(token_sort_score)
        
        # 4. Sequence matcher
        seq_score = difflib.SequenceMatcher(None, norm1, norm2).ratio()
        scores.append(seq_score)
        
        # 5. Jaccard similarity on words
        jaccard_score = self._jaccard_similarity(norm1, norm2)
        scores.append(jaccard_score)
        
        # Weighted average (give more weight to fuzzy and token sort)
        weights = [0.25, 0.15, 0.25, 0.15, 0.20]
        final_score = sum(score * weight for score, weight in zip(scores, weights))
        
        return min(final_score, 1.0)
    
    def _normalize_name(self, name: str) -> str:
        """Normalize name for better comparison"""
        # Remove file extension
        name = Path(name).stem
        
        # Convert to lowercase
        name = name.lower()
        
        # Remove special characters and normalize spaces
        name = re.sub(r'[^\w\s-]', ' ', name)
        name = re.sub(r'[-_]', ' ', name)
        name = re.sub(r'\s+', ' ', name)
        
        # Remove common words
        words = [word for word in name.split() if word not in self.common_words]
        
        return ' '.join(words).strip()
    
    def _jaccard_similarity(self, text1: str, text2: str) -> float:
        """Calculate Jaccard similarity between two texts"""
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 and not words2:
            return 1.0
        if not words1 or not words2:
            return 0.0
            
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def calculate_path_similarity(self, path1: str, path2: str) -> float:
        """Calculate similarity based on file paths and directory structure"""
        try:
            p1_parts = Path(path1).parts
            p2_parts = Path(path2).parts
            
            # Compare directory structures
            min_len = min(len(p1_parts), len(p2_parts))
            if min_len == 0:
                return 0.0
            
            common_parts = 0
            for i in range(min_len):
                if p1_parts[i] == p2_parts[i]:
                    common_parts += 1
                else:
                    break
            
            # Path similarity based on common directory structure
            path_sim = common_parts / max(len(p1_parts), len(p2_parts))
            
            return path_sim
            
        except Exception as e:
            self.logger.warning(f"Error calculating path similarity: {e}")
            return 0.0
    
    def calculate_size_similarity(self, size1: int, size2: int) -> float:
        """Calculate similarity based on file sizes"""
        if size1 == 0 and size2 == 0:
            return 1.0
        if size1 == 0 or size2 == 0:
            return 0.0
            
        # Use log scale for size comparison
        log_size1 = math.log10(size1 + 1)
        log_size2 = math.log10(size2 + 1)
        
        # Calculate relative difference
        max_log = max(log_size1, log_size2)
        min_log = min(log_size1, log_size2)
        
        if max_log == 0:
            return 1.0
            
        similarity = min_log / max_log
        return similarity
    
    def calculate_extension_similarity(self, ext1: str, ext2: str) -> float:
        """Calculate similarity based on file extensions"""
        if ext1 == ext2:
            return 1.0
        
        # Group similar extensions
        extension_groups = {
            'image': {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'},
            'document': {'.doc', '.docx', '.pdf', '.txt', '.rtf', '.odt'},
            'video': {'.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm'},
            'audio': {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma'},
            'archive': {'.zip', '.rar', '.7z', '.tar', '.gz', '.bz2'},
            'code': {'.py', '.js', '.html', '.css', '.java', '.cpp', '.c'},
            'spreadsheet': {'.xls', '.xlsx', '.csv', '.ods'}
        }
        
        # Check if both extensions are in the same group
        for group, extensions in extension_groups.items():
            if ext1.lower() in extensions and ext2.lower() in extensions:
                return 0.8  # High similarity for same type
        
        return 0.0
    
    def compare_items(self, item1: FileMetadata, item2: FileMetadata) -> SimilarityResult:
        """
        Compare two FileMetadata items and return similarity result with AI enhancements
        
        Args:
            item1, item2: FileMetadata objects to compare
            
        Returns:
            SimilarityResult with detailed comparison
        """
        # Basic similarity metrics
        name_sim = self.calculate_name_similarity(item1.name, item2.name)
        path_sim = self.calculate_path_similarity(item1.path, item2.path)
        ext_sim = self.calculate_extension_similarity(item1.extension, item2.extension)
        
        # Size similarity (for files)
        size_sim = 0.0
        if item1.file_type == 'file' and item2.file_type == 'file':
            size_sim = self.calculate_size_similarity(item1.size_bytes, item2.size_bytes)
        
        # Type similarity (both files or both directories)
        type_sim = 1.0 if item1.file_type == item2.file_type else 0.0
        
        # Enhanced AI similarity (Phase 2)
        semantic_sim = 0.0
        content_sim = 0.0
        
        if self.enhanced_ai and self.enhanced_ai.is_model_available():
            try:
                # Semantic similarity on names and paths
                text1 = f"{item1.name} {Path(item1.path).parent.name}"
                text2 = f"{item2.name} {Path(item2.path).parent.name}"
                semantic_sim = self.enhanced_ai.calculate_semantic_similarity(text1, text2)
                
                # Content similarity for files
                if item1.file_type == 'file' and item2.file_type == 'file':
                    content_sim = self.enhanced_ai.calculate_content_similarity(item1, item2)
                    
            except Exception as e:
                self.logger.warning(f"Enhanced AI comparison failed: {e}")
        
        # Weighted final score with AI enhancements
        if self.enhanced_ai and self.enhanced_ai.is_model_available():
            # Enhanced weights when AI is available
            if item1.file_type == 'directory' and item2.file_type == 'directory':
                weights = {
                    'name': 0.3, 'path': 0.2, 'type': 0.1, 
                    'ext': 0.0, 'size': 0.0, 'semantic': 0.4, 'content': 0.0
                }
            else:
                weights = {
                    'name': 0.2, 'path': 0.15, 'type': 0.1, 
                    'ext': 0.15, 'size': 0.1, 'semantic': 0.2, 'content': 0.1
                }
                
            final_score = (
                name_sim * weights['name'] +
                path_sim * weights['path'] +
                type_sim * weights['type'] +
                ext_sim * weights['ext'] +
                size_sim * weights['size'] +
                semantic_sim * weights['semantic'] +
                content_sim * weights['content']
            )
        else:
            # Original weights when AI not available
            if item1.file_type == 'directory' and item2.file_type == 'directory':
                weights = {'name': 0.5, 'path': 0.3, 'type': 0.2, 'ext': 0.0, 'size': 0.0}
            else:
                weights = {'name': 0.4, 'path': 0.2, 'type': 0.1, 'ext': 0.2, 'size': 0.1}
            
            final_score = (
                name_sim * weights['name'] +
                path_sim * weights['path'] +
                type_sim * weights['type'] +
                ext_sim * weights['ext'] +
                size_sim * weights['size']
            )
        
        # Determine similarity type with AI considerations
        if content_sim > 0.9:
            similarity_type = 'content'
        elif semantic_sim > 0.8:
            similarity_type = 'semantic'
        elif name_sim > 0.8:
            similarity_type = 'name'
        elif path_sim > 0.6:
            similarity_type = 'structure'
        elif ext_sim > 0.5 and size_sim > 0.5:
            similarity_type = 'content'
        else:
            similarity_type = 'mixed'
        
        # Enhanced confidence calculation
        scores = [name_sim, path_sim, ext_sim, size_sim, type_sim]
        if self.enhanced_ai and self.enhanced_ai.is_model_available():
            scores.extend([semantic_sim, content_sim])
        
        confidence = self._calculate_confidence(scores)
        
        return SimilarityResult(
            item1_path=item1.path,
            item2_path=item2.path,
            similarity_score=final_score,
            similarity_type=similarity_type,
            confidence=confidence
        )
    
    def _calculate_confidence(self, scores: List[float]) -> float:
        """Calculate confidence based on agreement between different metrics"""
        if not scores:
            return 0.0
            
        # Remove zero scores for this calculation
        non_zero_scores = [s for s in scores if s > 0]
        if len(non_zero_scores) < 2:
            return 0.5
        
        # Calculate standard deviation - lower deviation means higher confidence
        mean_score = sum(non_zero_scores) / len(non_zero_scores)
        variance = sum((s - mean_score) ** 2 for s in non_zero_scores) / len(non_zero_scores)
        std_dev = math.sqrt(variance)
        
        # Convert to confidence (lower std_dev = higher confidence)
        confidence = max(0.0, 1.0 - (std_dev * 2))
        return min(confidence, 1.0)
    
    def find_similar_items(self, items: List[FileMetadata], threshold: Optional[float] = None) -> List[SimilarityResult]:
        """
        Find all similar pairs in a list of items
        
        Args:
            items: List of FileMetadata objects to analyze
            threshold: Similarity threshold (uses config default if None)
            
        Returns:
            List of SimilarityResult objects for similar pairs
        """
        if threshold is None:
            threshold = self.name_threshold
            
        similar_pairs = []
        
        # Compare all pairs
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                similarity = self.compare_items(items[i], items[j])
                
                if similarity.similarity_score >= threshold:
                    similar_pairs.append(similarity)
        
        # Sort by similarity score (descending)
        similar_pairs.sort(key=lambda x: x.similarity_score, reverse=True)
        
        self.logger.info(f"Found {len(similar_pairs)} similar pairs above threshold {threshold}")
        return similar_pairs
    
    def suggest_merge_name(self, items: List[FileMetadata]) -> str:
        """
        Suggest a merged name for a group of similar items using AI when available
        
        Args:
            items: List of FileMetadata objects to merge
            
        Returns:
            Suggested name for the merged group
        """
        if not items:
            return "merged_folder"
        
        if len(items) == 1:
            return items[0].name
        
        # Try GPT-powered naming first (Phase 2)
        if self.enhanced_ai and self.enhanced_ai.openai_client:
            try:
                context = f"Grouping {len(items)} similar items based on similarity analysis"
                ai_name = self.enhanced_ai.generate_smart_folder_name(items, context)
                if ai_name and ai_name != "grouped_items":
                    self.logger.info(f"Using AI-suggested name: {ai_name}")
                    return ai_name
            except Exception as e:
                self.logger.warning(f"AI naming failed, using fallback: {e}")
        
        # Fallback to original algorithm
        # Extract normalized names
        names = [self._normalize_name(item.name) for item in items]
        
        # Find common words
        all_words = []
        for name in names:
            all_words.extend(name.split())
        
        # Count word frequency
        word_freq = {}
        for word in all_words:
            if word and len(word) > 2:  # Skip short words
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Select most common meaningful words
        common_words = []
        for word, freq in sorted(word_freq.items(), key=lambda x: x[1], reverse=True):
            if freq >= max(2, len(items) // 2):  # Word appears in at least half the items
                common_words.append(word)
                if len(common_words) >= 3:  # Limit to 3 words
                    break
        
        if common_words:
            suggested_name = '_'.join(common_words)
        else:
            # Fallback to first item's name with prefix
            suggested_name = f"merged_{items[0].name}"
        
        return suggested_name
    
    def find_duplicate_files(self, items: List[FileMetadata]) -> List[List[FileMetadata]]:
        """
        Find exact duplicate files using enhanced AI analysis
        
        Args:
            items: List of FileMetadata objects to analyze
            
        Returns:
            List of groups containing duplicate files
        """
        if self.enhanced_ai:
            try:
                return self.enhanced_ai.find_duplicate_files(items)
            except Exception as e:
                self.logger.error(f"Enhanced duplicate detection failed: {e}")
        
        # Fallback: basic duplicate detection by size and name
        duplicates = {}
        for item in items:
            if item.file_type == 'file':
                key = (item.size_bytes, item.name)
                if key not in duplicates:
                    duplicates[key] = []
                duplicates[key].append(item)
        
        # Return groups with more than one file
        return [group for group in duplicates.values() if len(group) > 1]
    
    def get_ai_status(self) -> Dict:
        """Get status of AI enhancements"""
        if self.enhanced_ai:
            model_info = self.enhanced_ai.get_model_info()
            # Check if OpenAI client is initialized
            has_openai = model_info.get('openai_client', False)
            
            return {
                'embeddings_available': self.enhanced_ai.is_model_available(),
                'gpt_available': has_openai,
                'image_analysis_available': has_openai,
                'models_loaded': self.enhanced_ai.is_model_available(),
                'api_key_configured': has_openai,
                'enhanced_ai_available': True,
                'model_info': model_info
            }
        else:
            # Even without enhanced AI, check if OpenAI key is configured
            import os
            openai_key = os.getenv("OPENAI_API_KEY", "")
            api_key_configured = bool(openai_key and openai_key.startswith("sk-"))
            
            return {
                'embeddings_available': False,
                'gpt_available': api_key_configured,
                'image_analysis_available': False,
                'models_loaded': False,
                'api_key_configured': api_key_configured,
                'enhanced_ai_available': False,
                'model_info': {}
            }