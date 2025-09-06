from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List
import logging

logger = logging.getLogger(__name__)

class SkillGapAnalyzer:
    def __init__(self):
        # Initialize sentence transformer model for embeddings
        try:
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception as e:
            logger.warning(f"Could not load sentence transformer model: {e}")
            self.model = None
    
    async def calculate_skill_match(self, candidate_skills: List[str], required_skills: List[str]) -> float:
        """Calculate skill match score between candidate and job requirements"""
        try:
            if not candidate_skills or not required_skills:
                return 0.0
            
            if self.model is None:
                # Fallback to simple string matching
                return self._simple_skill_match(candidate_skills, required_skills)
            
            # Generate embeddings for skills
            candidate_embeddings = self.model.encode(candidate_skills)
            required_embeddings = self.model.encode(required_skills)
            
            # Calculate similarity matrix
            similarities = []
            for req_embedding in required_embeddings:
                max_similarity = 0.0
                for cand_embedding in candidate_embeddings:
                    similarity = self._cosine_similarity(req_embedding, cand_embedding)
                    max_similarity = max(max_similarity, similarity)
                similarities.append(max_similarity)
            
            # Return average similarity score
            return np.mean(similarities)
        
        except Exception as e:
            logger.error(f"Error calculating skill match: {e}")
            return self._simple_skill_match(candidate_skills, required_skills)
    
    def _simple_skill_match(self, candidate_skills: List[str], required_skills: List[str]) -> float:
        """Simple string-based skill matching as fallback"""
        if not candidate_skills or not required_skills:
            return 0.0
        
        candidate_skills_lower = [skill.lower() for skill in candidate_skills]
        required_skills_lower = [skill.lower() for skill in required_skills]
        
        matches = 0
        for req_skill in required_skills_lower:
            for cand_skill in candidate_skills_lower:
                if req_skill in cand_skill or cand_skill in req_skill:
                    matches += 1
                    break
        
        return matches / len(required_skills)
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    async def identify_skill_gaps(self, candidate_skills: List[str], required_skills: List[str]) -> dict:
        """Identify missing skills and skill gaps"""
        try:
            missing_skills = []
            matching_skills = []
            
            if self.model is None:
                # Simple string matching
                candidate_skills_lower = [skill.lower() for skill in candidate_skills]
                
                for req_skill in required_skills:
                    found = False
                    for cand_skill in candidate_skills:
                        if req_skill.lower() in cand_skill.lower() or cand_skill.lower() in req_skill.lower():
                            matching_skills.append(req_skill)
                            found = True
                            break
                    
                    if not found:
                        missing_skills.append(req_skill)
            else:
                # Embedding-based matching
                candidate_embeddings = self.model.encode(candidate_skills)
                required_embeddings = self.model.encode(required_skills)
                
                for i, req_skill in enumerate(required_skills):
                    max_similarity = 0.0
                    for cand_embedding in candidate_embeddings:
                        similarity = self._cosine_similarity(required_embeddings[i], cand_embedding)
                        max_similarity = max(max_similarity, similarity)
                    
                    if max_similarity > 0.7:  # Threshold for considering a skill as matched
                        matching_skills.append(req_skill)
                    else:
                        missing_skills.append(req_skill)
            
            return {
                "matching_skills": matching_skills,
                "missing_skills": missing_skills,
                "match_percentage": len(matching_skills) / len(required_skills) * 100 if required_skills else 0
            }
        
        except Exception as e:
            logger.error(f"Error identifying skill gaps: {e}")
            return {
                "matching_skills": [],
                "missing_skills": required_skills,
                "match_percentage": 0
            }
