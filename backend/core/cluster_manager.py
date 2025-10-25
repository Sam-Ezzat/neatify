"""
Neatify - AI Folder Organizer
Clustering and Grouping Manager (Backend Core)

This module handles grouping similar files and folders using clustering algorithms
and similarity analysis results.
"""

import sys
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
import logging

# Machine learning
from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Add shared modules to path
sys.path.append(str(Path(__file__).parent.parent.parent / "shared"))
from models import FileMetadata, SimilarityResult, FolderGroup, AppConfig, ClusteringException

class ClusterManager:
    """Manages clustering and grouping of similar files and folders"""
    
    def __init__(self, config: AppConfig):
        self.config = config
        self.similarity_settings = config.similarity_settings
        self.algorithm = self.similarity_settings.get('clustering_algorithm', 'kmeans')
        self.min_cluster_size = self.similarity_settings.get('min_cluster_size', 2)
        self.max_clusters = self.similarity_settings.get('max_clusters', 50)
        self.similarity_threshold = self.similarity_settings.get('name_similarity_threshold', 0.7)
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
    
    def create_similarity_matrix(self, items: List[FileMetadata], 
                               similarity_results: List[SimilarityResult]) -> np.ndarray:
        """
        Create a similarity matrix from similarity results
        
        Args:
            items: List of FileMetadata objects
            similarity_results: List of SimilarityResult objects
            
        Returns:
            Numpy array representing similarity matrix
        """
        n_items = len(items)
        similarity_matrix = np.zeros((n_items, n_items))
        
        # Create path to index mapping
        path_to_index = {item.path: i for i, item in enumerate(items)}
        
        # Fill the similarity matrix
        for sim_result in similarity_results:
            i = path_to_index.get(sim_result.item1_path)
            j = path_to_index.get(sim_result.item2_path)
            
            if i is not None and j is not None:
                similarity_matrix[i][j] = sim_result.similarity_score
                similarity_matrix[j][i] = sim_result.similarity_score  # Symmetric
        
        # Set diagonal to 1.0 (item similarity with itself)
        np.fill_diagonal(similarity_matrix, 1.0)
        
        return similarity_matrix
    
    def cluster_items_kmeans(self, similarity_matrix: np.ndarray, 
                           items: List[FileMetadata]) -> List[List[int]]:
        """
        Cluster items using K-means algorithm
        
        Args:
            similarity_matrix: Similarity matrix between items
            items: List of FileMetadata objects
            
        Returns:
            List of clusters, each containing item indices
        """
        n_items = len(items)
        
        if n_items < 2:
            return [[0]] if n_items == 1 else []
        
        # Determine optimal number of clusters
        max_k = min(self.max_clusters, n_items // self.min_cluster_size)
        if max_k < 2:
            return [list(range(n_items))]
        
        # Convert similarity to distance matrix
        distance_matrix = 1.0 - similarity_matrix
        
        try:
            # Use K-means clustering
            kmeans = KMeans(n_clusters=max_k, random_state=42, n_init=10)
            cluster_labels = kmeans.fit_predict(distance_matrix)
            
            # Group items by cluster
            clusters = {}
            for i, label in enumerate(cluster_labels):
                if label not in clusters:
                    clusters[label] = []
                clusters[label].append(i)
            
            # Filter out small clusters
            valid_clusters = [cluster for cluster in clusters.values() 
                            if len(cluster) >= self.min_cluster_size]
            
            # Add singletons as individual clusters if needed
            clustered_items = set()
            for cluster in valid_clusters:
                clustered_items.update(cluster)
            
            unclustered = [i for i in range(n_items) if i not in clustered_items]
            for item_idx in unclustered:
                valid_clusters.append([item_idx])
            
            return valid_clusters
            
        except Exception as e:
            self.logger.error(f"K-means clustering failed: {e}")
            return [[i] for i in range(n_items)]  # Return individual clusters
    
    def cluster_items_dbscan(self, similarity_matrix: np.ndarray, 
                           items: List[FileMetadata]) -> List[List[int]]:
        """
        Cluster items using DBSCAN algorithm
        
        Args:
            similarity_matrix: Similarity matrix between items
            items: List of FileMetadata objects
            
        Returns:
            List of clusters, each containing item indices
        """
        n_items = len(items)
        
        if n_items < 2:
            return [[0]] if n_items == 1 else []
        
        # Convert similarity to distance matrix
        distance_matrix = 1.0 - similarity_matrix
        
        try:
            # Use DBSCAN clustering
            eps = 1.0 - self.similarity_threshold  # Convert similarity threshold to distance
            dbscan = DBSCAN(eps=eps, min_samples=self.min_cluster_size, metric='precomputed')
            cluster_labels = dbscan.fit_predict(distance_matrix)
            
            # Group items by cluster
            clusters = {}
            noise_items = []
            
            for i, label in enumerate(cluster_labels):
                if label == -1:  # Noise point
                    noise_items.append(i)
                else:
                    if label not in clusters:
                        clusters[label] = []
                    clusters[label].append(i)
            
            # Collect valid clusters
            valid_clusters = list(clusters.values())
            
            # Add noise items as individual clusters
            for item_idx in noise_items:
                valid_clusters.append([item_idx])
            
            return valid_clusters
            
        except Exception as e:
            self.logger.error(f"DBSCAN clustering failed: {e}")
            return [[i] for i in range(n_items)]
    
    def cluster_items_hierarchical(self, similarity_matrix: np.ndarray, 
                                 items: List[FileMetadata]) -> List[List[int]]:
        """
        Cluster items using Hierarchical clustering
        
        Args:
            similarity_matrix: Similarity matrix between items
            items: List of FileMetadata objects
            
        Returns:
            List of clusters, each containing item indices
        """
        n_items = len(items)
        
        if n_items < 2:
            return [[0]] if n_items == 1 else []
        
        # Determine number of clusters
        n_clusters = min(self.max_clusters, max(2, n_items // self.min_cluster_size))
        
        # Convert similarity to distance matrix
        distance_matrix = 1.0 - similarity_matrix
        
        try:
            # Use Agglomerative clustering
            clustering = AgglomerativeClustering(
                n_clusters=n_clusters,
                metric='precomputed',
                linkage='average'
            )
            cluster_labels = clustering.fit_predict(distance_matrix)
            
            # Group items by cluster
            clusters = {}
            for i, label in enumerate(cluster_labels):
                if label not in clusters:
                    clusters[label] = []
                clusters[label].append(i)
            
            # Filter clusters by minimum size
            valid_clusters = []
            for cluster in clusters.values():
                if len(cluster) >= self.min_cluster_size:
                    valid_clusters.append(cluster)
                else:
                    # Add small clusters as individual items
                    for item_idx in cluster:
                        valid_clusters.append([item_idx])
            
            return valid_clusters
            
        except Exception as e:
            self.logger.error(f"Hierarchical clustering failed: {e}")
            return [[i] for i in range(n_items)]
    
    def cluster_items(self, items: List[FileMetadata], 
                     similarity_results: List[SimilarityResult]) -> List[List[int]]:
        """
        Cluster items using the configured algorithm
        
        Args:
            items: List of FileMetadata objects
            similarity_results: List of similarity results
            
        Returns:
            List of clusters, each containing item indices
        """
        if not items:
            return []
        
        # Create similarity matrix
        similarity_matrix = self.create_similarity_matrix(items, similarity_results)
        
        # Apply clustering algorithm
        if self.algorithm == 'dbscan':
            clusters = self.cluster_items_dbscan(similarity_matrix, items)
        elif self.algorithm == 'hierarchical':
            clusters = self.cluster_items_hierarchical(similarity_matrix, items)
        else:  # Default to kmeans
            clusters = self.cluster_items_kmeans(similarity_matrix, items)
        
        self.logger.info(f"Clustered {len(items)} items into {len(clusters)} groups")
        return clusters
    
    def create_folder_groups(self, items: List[FileMetadata], 
                           similarity_results: List[SimilarityResult],
                           suggest_name_func=None) -> List[FolderGroup]:
        """
        Create FolderGroup objects from clustered items
        
        Args:
            items: List of FileMetadata objects
            similarity_results: List of similarity results
            suggest_name_func: Function to suggest group names
            
        Returns:
            List of FolderGroup objects
        """
        # Get clusters
        clusters = self.cluster_items(items, similarity_results)
        
        # Create similarity lookup
        similarity_lookup = {}
        for sim in similarity_results:
            key1 = (sim.item1_path, sim.item2_path)
            key2 = (sim.item2_path, sim.item1_path)
            similarity_lookup[key1] = sim
            similarity_lookup[key2] = sim
        
        folder_groups = []
        
        for cluster_indices in clusters:
            if not cluster_indices:
                continue
                
            # Get items in this cluster
            cluster_items = [items[i] for i in cluster_indices]
            
            # Get similarity results within this cluster
            cluster_similarities = []
            for i in range(len(cluster_items)):
                for j in range(i + 1, len(cluster_items)):
                    item1 = cluster_items[i]
                    item2 = cluster_items[j]
                    key = (item1.path, item2.path)
                    if key in similarity_lookup:
                        cluster_similarities.append(similarity_lookup[key])
            
            # Calculate cluster statistics
            total_size = sum(item.size_bytes for item in cluster_items)
            
            # Calculate confidence score (average similarity within cluster)
            if cluster_similarities:
                confidence = sum(sim.similarity_score for sim in cluster_similarities) / len(cluster_similarities)
            else:
                confidence = 0.5  # Default for single items
            
            # Suggest group name
            if suggest_name_func:
                suggested_name = suggest_name_func(cluster_items)
            else:
                suggested_name = self._default_suggest_name(cluster_items)
            
            # Determine merge recommendation
            merge_recommendation = self._determine_merge_recommendation(
                cluster_items, cluster_similarities, confidence
            )
            
            # Create folder group
            group = FolderGroup(
                group_id=str(uuid.uuid4()),
                suggested_name=suggested_name,
                items=cluster_items,
                similarity_scores=cluster_similarities,
                total_size_bytes=total_size,
                confidence_score=confidence,
                merge_recommendation=merge_recommendation
            )
            
            folder_groups.append(group)
        
        # Sort by confidence score (descending)
        folder_groups.sort(key=lambda g: g.confidence_score, reverse=True)
        
        return folder_groups
    
    def _default_suggest_name(self, items: List[FileMetadata]) -> str:
        """Default name suggestion for a group of items"""
        if not items:
            return "group"
        
        if len(items) == 1:
            return items[0].name
        
        # Use the most common file type or directory pattern
        names = [item.name for item in items]
        
        # Simple approach: use first item's name with "group" prefix
        base_name = Path(names[0]).stem
        return f"{base_name}_group"
    
    def _determine_merge_recommendation(self, items: List[FileMetadata], 
                                      similarities: List[SimilarityResult],
                                      confidence: float) -> str:
        """Determine merge recommendation for a group"""
        if len(items) == 1:
            return "keep_separate"
        
        # High confidence and good similarity scores
        if confidence > 0.8:
            return "merge"
        elif confidence > 0.6:
            return "group"
        else:
            return "keep_separate"
    
    def filter_groups_by_type(self, groups: List[FolderGroup], 
                            file_type: str) -> List[FolderGroup]:
        """Filter groups by file type (file or directory)"""
        return [
            group for group in groups 
            if all(item.file_type == file_type for item in group.items)
        ]
    
    def get_clustering_statistics(self, groups: List[FolderGroup]) -> Dict:
        """Get statistics about the clustering results"""
        total_items = sum(len(group.items) for group in groups)
        total_groups = len(groups)
        
        # Group size distribution
        group_sizes = [len(group.items) for group in groups]
        
        # Confidence distribution
        confidences = [group.confidence_score for group in groups]
        
        # Recommendation distribution
        recommendations = {}
        for group in groups:
            rec = group.merge_recommendation
            recommendations[rec] = recommendations.get(rec, 0) + 1
        
        return {
            "total_items": total_items,
            "total_groups": total_groups,
            "average_group_size": sum(group_sizes) / len(group_sizes) if group_sizes else 0,
            "max_group_size": max(group_sizes) if group_sizes else 0,
            "min_group_size": min(group_sizes) if group_sizes else 0,
            "average_confidence": sum(confidences) / len(confidences) if confidences else 0,
            "recommendations": recommendations,
            "single_item_groups": sum(1 for size in group_sizes if size == 1)
        }