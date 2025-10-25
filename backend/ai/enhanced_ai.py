"""
Neatify - AI Folder Organizer
Enhanced AI Module with Embeddings and GPT Integration (Phase 2)

This module provides advanced AI capabilities including:
- Semantic embeddings using sentence transformers
- GPT-powered intelligent naming
- Content-based similarity analysis
- Enhanced semantic grouping
"""

import os
import sys
import re
import hashlib
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import numpy as np
from datetime import datetime

# AI and ML imports
try:
    from sentence_transformers import SentenceTransformer
    from openai import OpenAI
    import torch
    EMBEDDINGS_AVAILABLE = True
except ImportError as e:
    EMBEDDINGS_AVAILABLE = False
    _import_error = str(e)

# Content analysis imports
try:
    from PIL import Image
    import imagehash
    import magic  # python-magic
    CONTENT_ANALYSIS_AVAILABLE = True
except ImportError:
    CONTENT_ANALYSIS_AVAILABLE = False

# Add shared modules to path
sys.path.append(str(Path(__file__).parent.parent.parent / "shared"))
from models import FileMetadata, SimilarityResult, AppConfig, SimilarityException

class EnhancedAIAnalyzer:
    """Advanced AI analyzer with embeddings and GPT support"""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self.ai_settings = config.ai_settings
        self.similarity_settings = config.similarity_settings
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Initialize AI models
        self.embedding_model = None
        self.openai_client = None
        self._initialize_models()
        
        # Cache for embeddings
        self.embedding_cache = {}
        
        # File type magic detector
        self.magic_detector = None
        if CONTENT_ANALYSIS_AVAILABLE:
            try:
                self.magic_detector = magic.Magic(mime=True)
            except:
                self.logger.warning("Could not initialize magic file detector")
    
    def _initialize_models(self):
        """Initialize AI models based on configuration"""
        if not EMBEDDINGS_AVAILABLE:
            self.logger.warning(f"AI libraries not available: {_import_error}")
            self.logger.info("Run: pip install sentence-transformers openai torch")
            return
        
        # Initialize embedding model
        try:
            model_name = self.ai_settings.get('embedding_model', 'all-MiniLM-L6-v2')
            self.logger.info(f"Loading embedding model: {model_name}")
            self.embedding_model = SentenceTransformer(model_name)
            self.logger.info("Embedding model loaded successfully")
        except Exception as e:
            self.logger.error(f"Failed to load embedding model: {e}")
            self.embedding_model = None
        
        # Initialize OpenAI client
        if self.ai_settings.get('use_openai', False):
            api_key = self.ai_settings.get('openai_api_key')
            if api_key:
                try:
                    self.openai_client = OpenAI(api_key=api_key)
                    self.logger.info("OpenAI client initialized")
                except Exception as e:
                    self.logger.error(f"Failed to initialize OpenAI client: {e}")
            else:
                self.logger.warning("OpenAI API key not provided")
    
    def calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate semantic similarity using embeddings
        
        Args:
            text1, text2: Texts to compare
            
        Returns:
            Similarity score between 0 and 1
        """
        if not self.embedding_model:
            self.logger.debug("Embedding model not available, falling back to basic similarity")
            return 0.0
        
        try:
            # Get embeddings (with caching)
            emb1 = self._get_embedding(text1)
            emb2 = self._get_embedding(text2)
            
            if emb1 is None or emb2 is None:
                return 0.0
            
            # Calculate cosine similarity
            similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
            return max(0.0, min(1.0, float(similarity)))
            
        except Exception as e:
            self.logger.error(f"Error calculating semantic similarity: {e}")
            return 0.0
    
    def _get_embedding(self, text: str) -> Optional[np.ndarray]:
        """Get embedding for text with caching"""
        if not text or not self.embedding_model:
            return None
        
        # Check cache
        text_hash = hashlib.md5(text.encode()).hexdigest()
        if text_hash in self.embedding_cache:
            return self.embedding_cache[text_hash]
        
        try:
            # Generate embedding
            embedding = self.embedding_model.encode(text, convert_to_numpy=True)
            
            # Cache result
            self.embedding_cache[text_hash] = embedding
            return embedding
            
        except Exception as e:
            self.logger.error(f"Error generating embedding: {e}")
            return None
    
    def analyze_file_content(self, file_path: str) -> Dict[str, Union[str, float, List]]:
        """
        Analyze file content for enhanced similarity
        
        Args:
            file_path: Path to file to analyze
            
        Returns:
            Dictionary with content analysis results
        """
        analysis = {
            'file_hash': None,
            'content_type': None,
            'text_content': None,
            'image_hash': None,
            'content_embedding': None,
            'keywords': []
        }
        
        try:
            file_path = Path(file_path)
            
            # Calculate file hash
            analysis['file_hash'] = self._calculate_file_hash(file_path)
            
            # Detect content type
            if self.magic_detector:
                try:
                    analysis['content_type'] = self.magic_detector.from_file(str(file_path))
                except:
                    analysis['content_type'] = 'unknown'
            
            # Analyze based on file type
            if file_path.suffix.lower() in ['.txt', '.md', '.py', '.js', '.html', '.css']:
                analysis.update(self._analyze_text_file(file_path))
            elif file_path.suffix.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
                analysis.update(self._analyze_image_file(file_path))
                
        except Exception as e:
            self.logger.error(f"Error analyzing file content {file_path}: {e}")
        
        return analysis
    
    def _calculate_file_hash(self, file_path: Path) -> Optional[str]:
        """Calculate SHA-256 hash of file content"""
        try:
            with open(file_path, 'rb') as f:
                file_hash = hashlib.sha256()
                for chunk in iter(lambda: f.read(4096), b""):
                    file_hash.update(chunk)
                return file_hash.hexdigest()
        except:
            return None
    
    def _analyze_text_file(self, file_path: Path) -> Dict:
        """Analyze text-based files"""
        analysis = {}
        
        try:
            # Read text content (limit size for performance)
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(10000)  # First 10KB
            
            analysis['text_content'] = content[:1000]  # Store sample
            
            # Extract keywords
            words = re.findall(r'\b[a-zA-Z]{3,}\b', content.lower())
            word_freq = {}
            for word in words:
                word_freq[word] = word_freq.get(word, 0) + 1
            
            # Top keywords
            analysis['keywords'] = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
            
            # Generate content embedding
            if self.embedding_model and content.strip():
                # Use first few sentences for embedding
                sentences = content[:500]
                analysis['content_embedding'] = self._get_embedding(sentences)
                
        except Exception as e:
            self.logger.error(f"Error analyzing text file {file_path}: {e}")
        
        return analysis
    
    def _analyze_image_file(self, file_path: Path) -> Dict:
        """Analyze image files"""
        analysis = {}
        
        if not CONTENT_ANALYSIS_AVAILABLE:
            return analysis
        
        try:
            # Calculate perceptual hash
            with Image.open(file_path) as img:
                # Multiple hash algorithms for better similarity
                analysis['image_hash'] = {
                    'phash': str(imagehash.phash(img)),
                    'ahash': str(imagehash.average_hash(img)),
                    'dhash': str(imagehash.dhash(img))
                }
                
                # Image metadata
                analysis['image_info'] = {
                    'size': img.size,
                    'mode': img.mode,
                    'format': img.format
                }
                
        except Exception as e:
            self.logger.error(f"Error analyzing image file {file_path}: {e}")
        
        return analysis
    
    def calculate_content_similarity(self, file1: FileMetadata, file2: FileMetadata) -> float:
        """
        Calculate similarity based on file content
        
        Args:
            file1, file2: FileMetadata objects to compare
            
        Returns:
            Content similarity score between 0 and 1
        """
        if file1.file_type != 'file' or file2.file_type != 'file':
            return 0.0
        
        try:
            # Analyze content of both files
            analysis1 = self.analyze_file_content(file1.path)
            analysis2 = self.analyze_file_content(file2.path)
            
            similarities = []
            
            # File hash comparison (exact duplicates)
            if analysis1['file_hash'] and analysis2['file_hash']:
                if analysis1['file_hash'] == analysis2['file_hash']:
                    return 1.0  # Exact duplicate
            
            # Content type similarity
            if analysis1['content_type'] and analysis2['content_type']:
                type_sim = 1.0 if analysis1['content_type'] == analysis2['content_type'] else 0.0
                similarities.append(type_sim)
            
            # Text content embedding similarity
            if analysis1['content_embedding'] is not None and analysis2['content_embedding'] is not None:
                emb1 = analysis1['content_embedding']
                emb2 = analysis2['content_embedding']
                content_sim = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
                similarities.append(max(0.0, float(content_sim)))
            
            # Image hash similarity
            if analysis1.get('image_hash') and analysis2.get('image_hash'):
                img_sim = self._calculate_image_similarity(
                    analysis1['image_hash'], 
                    analysis2['image_hash']
                )
                similarities.append(img_sim)
            
            # Keyword similarity
            if analysis1['keywords'] and analysis2['keywords']:
                keyword_sim = self._calculate_keyword_similarity(
                    analysis1['keywords'], 
                    analysis2['keywords']
                )
                similarities.append(keyword_sim)
            
            # Return average similarity
            return sum(similarities) / len(similarities) if similarities else 0.0
            
        except Exception as e:
            self.logger.error(f"Error calculating content similarity: {e}")
            return 0.0
    
    def _calculate_image_similarity(self, hash1: Dict, hash2: Dict) -> float:
        """Calculate similarity between image hashes"""
        try:
            similarities = []
            
            for hash_type in ['phash', 'ahash', 'dhash']:
                if hash_type in hash1 and hash_type in hash2:
                    h1 = imagehash.hex_to_hash(hash1[hash_type])
                    h2 = imagehash.hex_to_hash(hash2[hash_type])
                    # Convert Hamming distance to similarity
                    distance = h1 - h2
                    similarity = max(0.0, (64 - distance) / 64)  # Assuming 64-bit hash
                    similarities.append(similarity)
            
            return sum(similarities) / len(similarities) if similarities else 0.0
            
        except:
            return 0.0
    
    def _calculate_keyword_similarity(self, keywords1: List, keywords2: List) -> float:
        """Calculate similarity based on keyword overlap"""
        if not keywords1 or not keywords2:
            return 0.0
        
        # Convert to sets of words (ignore frequency)
        words1 = set([word for word, freq in keywords1])
        words2 = set([word for word, freq in keywords2])
        
        # Jaccard similarity
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    def generate_smart_folder_name(self, items: List[FileMetadata], 
                                 context: str = "") -> str:
        """
        Generate intelligent folder name using GPT
        
        Args:
            items: List of items to group
            context: Additional context about the grouping
            
        Returns:
            Suggested folder name
        """
        if not self.openai_client:
            return self._fallback_name_generation(items)
        
        try:
            # Prepare context for GPT
            item_names = [item.name for item in items[:10]]  # Limit for prompt size
            file_types = list(set([item.extension for item in items if item.extension]))
            
            prompt = f"""
You are an AI assistant that suggests intelligent folder names for file organization.

I have a group of {len(items)} similar files/folders that should be organized together:

File names: {', '.join(item_names)}
File types: {', '.join(file_types)}
Context: {context}

Please suggest a concise, descriptive folder name (2-4 words) that best describes this group.
The name should be:
- Professional and clear
- Suitable for file system naming (no special characters)
- Descriptive of the content or purpose
- Concise but meaningful

Respond with just the folder name, nothing else.
"""
            
            response = self.openai_client.chat.completions.create(
                model=self.ai_settings.get('model_name', 'gpt-3.5-turbo'),
                messages=[{"role": "user", "content": prompt}],
                max_tokens=20,
                temperature=0.3
            )
            
            suggested_name = response.choices[0].message.content.strip()
            
            # Clean the name for file system compatibility
            suggested_name = re.sub(r'[^\w\s-]', '', suggested_name)
            suggested_name = re.sub(r'\s+', '_', suggested_name)
            
            self.logger.info(f"GPT suggested name: {suggested_name}")
            return suggested_name.lower()
            
        except Exception as e:
            self.logger.error(f"GPT name generation failed: {e}")
            return self._fallback_name_generation(items)
    
    def _fallback_name_generation(self, items: List[FileMetadata]) -> str:
        """Fallback name generation when GPT is not available"""
        if not items:
            return "grouped_items"
        
        # Extract common patterns
        names = [Path(item.name).stem.lower() for item in items]
        extensions = [item.extension for item in items if item.extension]
        
        # Find most common words
        all_words = []
        for name in names:
            words = re.findall(r'\w+', name)
            all_words.extend(words)
        
        if all_words:
            word_freq = {}
            for word in all_words:
                if len(word) > 2:  # Skip short words
                    word_freq[word] = word_freq.get(word, 0) + 1
            
            if word_freq:
                common_word = max(word_freq.items(), key=lambda x: x[1])[0]
                if extensions:
                    ext = max(set(extensions), key=extensions.count)
                    return f"{common_word}_{ext[1:]}_files"
                return f"{common_word}_group"
        
        # Fallback to file type
        if extensions:
            ext = max(set(extensions), key=extensions.count)
            return f"{ext[1:]}_files"
        
        return "similar_items"
    
    def find_duplicate_files(self, items: List[FileMetadata]) -> List[List[FileMetadata]]:
        """
        Find exact duplicate files based on content hash
        
        Args:
            items: List of FileMetadata objects
            
        Returns:
            List of groups containing duplicate files
        """
        hash_groups = {}
        
        for item in items:
            if item.file_type != 'file':
                continue
            
            try:
                file_hash = self._calculate_file_hash(Path(item.path))
                if file_hash:
                    if file_hash not in hash_groups:
                        hash_groups[file_hash] = []
                    hash_groups[file_hash].append(item)
            except Exception as e:
                self.logger.error(f"Error calculating hash for {item.path}: {e}")
        
        # Return groups with more than one file
        duplicates = [group for group in hash_groups.values() if len(group) > 1]
        
        if duplicates:
            self.logger.info(f"Found {len(duplicates)} groups of duplicate files")
        
        return duplicates
    
    def is_model_available(self) -> bool:
        """Check if AI models are available"""
        return EMBEDDINGS_AVAILABLE and self.embedding_model is not None
    
    def get_model_info(self) -> Dict:
        """Get information about loaded models"""
        return {
            'embeddings_available': EMBEDDINGS_AVAILABLE,
            'embedding_model': self.embedding_model is not None,
            'openai_client': self.openai_client is not None,
            'content_analysis': CONTENT_ANALYSIS_AVAILABLE,
            'cache_size': len(self.embedding_cache)
        }