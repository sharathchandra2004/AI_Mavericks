from fairlearn.metrics import demographic_parity_difference, equalized_odds_difference
import pandas as pd
import numpy as np
from typing import Dict, Any
from app.models.schemas import BiasFlags
import logging

logger = logging.getLogger(__name__)

class BiasChecker:
    def __init__(self):
        self.bias_thresholds = {
            "gender_bias": 0.1,
            "experience_bias": 0.15,
            "education_bias": 0.1
        }
    
    async def check_bias(self, candidate: Dict[str, Any], job: Dict[str, Any]) -> BiasFlags:
        """Check for potential bias in candidate evaluation"""
        try:
            bias_flags = BiasFlags()
            
            # Check gender bias
            bias_flags.gender_bias = self._check_gender_bias(candidate, job)
            
            # Check experience bias
            bias_flags.experience_bias = self._check_experience_bias(candidate, job)
            
            # Check education bias
            bias_flags.education_bias = self._check_education_bias(candidate, job)
            
            return bias_flags
        
        except Exception as e:
            logger.error(f"Error checking bias: {e}")
            return BiasFlags()
    
    def _check_gender_bias(self, candidate: Dict[str, Any], job: Dict[str, Any]) -> bool:
        """Check for gender-based bias"""
        # Simple heuristic: flag if gender information is being used inappropriately
        candidate_gender = candidate.get("gender", "").lower()
        job_title = job.get("title", "").lower()
        
        # Flag potential bias for certain role-gender combinations that might indicate stereotyping
        male_stereotyped_roles = ["engineer", "developer", "architect", "devops", "backend"]
        female_stereotyped_roles = ["hr", "marketing", "design", "frontend", "ui/ux"]
        
        if candidate_gender == "female" and any(role in job_title for role in male_stereotyped_roles):
            return True
        
        if candidate_gender == "male" and any(role in job_title for role in female_stereotyped_roles):
            return True
        
        return False
    
    def _check_experience_bias(self, candidate: Dict[str, Any], job: Dict[str, Any]) -> bool:
        """Check for experience-based bias"""
        candidate_exp = candidate.get("experience", 0)
        required_exp = job.get("experience_required", 0)
        
        # Flag if candidate is significantly overqualified (might indicate age bias)
        if candidate_exp > required_exp * 2 and candidate_exp > 10:
            return True
        
        # Flag if there's a large experience gap that might be unfairly penalized
        if required_exp > 0 and candidate_exp < required_exp * 0.5:
            return True
        
        return False
    
    def _check_education_bias(self, candidate: Dict[str, Any], job: Dict[str, Any]) -> bool:
        """Check for education-based bias"""
        candidate_education = candidate.get("education", "").lower()
        
        # Flag potential bias based on educational background
        prestigious_schools = ["stanford", "mit", "harvard", "berkeley", "caltech"]
        
        # Simple heuristic: if candidate has prestigious education, might indicate bias
        if any(school in candidate_education for school in prestigious_schools):
            return False  # Less likely to be biased against
        
        # Check for potential bias against non-traditional education paths
        if "bootcamp" in candidate_education or "self-taught" in candidate_education:
            return True
        
        return False
    
    async def analyze_hiring_patterns(self, hiring_data: pd.DataFrame) -> Dict[str, Any]:
        """Analyze hiring patterns for systematic bias"""
        try:
            if hiring_data.empty:
                return {"error": "No hiring data available"}
            
            analysis = {}
            
            # Gender analysis
            if 'gender' in hiring_data.columns and 'hired' in hiring_data.columns:
                gender_bias = self._calculate_demographic_parity(
                    hiring_data['hired'], hiring_data['gender']
                )
                analysis['gender_bias_score'] = gender_bias
            
            # Experience analysis
            if 'experience' in hiring_data.columns and 'hired' in hiring_data.columns:
                # Bin experience into categories
                hiring_data['exp_category'] = pd.cut(
                    hiring_data['experience'], 
                    bins=[0, 2, 5, 10, float('inf')], 
                    labels=['Junior', 'Mid', 'Senior', 'Expert']
                )
                exp_bias = self._calculate_demographic_parity(
                    hiring_data['hired'], hiring_data['exp_category']
                )
                analysis['experience_bias_score'] = exp_bias
            
            return analysis
        
        except Exception as e:
            logger.error(f"Error analyzing hiring patterns: {e}")
            return {"error": str(e)}
    
    def _calculate_demographic_parity(self, y_true, sensitive_features) -> float:
        """Calculate demographic parity difference"""
        try:
            # Convert to binary if needed
            y_pred = y_true  # Assuming y_true represents hiring decisions
            
            # Calculate demographic parity difference
            dp_diff = demographic_parity_difference(
                y_true, y_pred, sensitive_features=sensitive_features
            )
            
            return abs(dp_diff)
        
        except Exception as e:
            logger.error(f"Error calculating demographic parity: {e}")
            return 0.0
    
    def generate_bias_report(self, bias_flags: BiasFlags, candidate: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a detailed bias report"""
        report = {
            "candidate_id": candidate.get("id"),
            "bias_detected": any([bias_flags.gender_bias, bias_flags.experience_bias, bias_flags.education_bias]),
            "bias_types": [],
            "recommendations": []
        }
        
        if bias_flags.gender_bias:
            report["bias_types"].append("gender")
            report["recommendations"].append("Review gender-neutral job descriptions and evaluation criteria")
        
        if bias_flags.experience_bias:
            report["bias_types"].append("experience")
            report["recommendations"].append("Consider skills and potential over years of experience")
        
        if bias_flags.education_bias:
            report["bias_types"].append("education")
            report["recommendations"].append("Focus on practical skills and achievements rather than educational pedigree")
        
        return report
