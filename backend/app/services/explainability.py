import shap
import numpy as np
import pandas as pd
from typing import Dict, Any, List
from app.models.schemas import ScoringExplanation
import logging

logger = logging.getLogger(__name__)

class ExplainabilityService:
    def __init__(self):
        self.feature_names = [
            'skill_match', 'experience_match', 'education_level', 
            'years_experience', 'skill_count', 'education_prestige'
        ]
    
    async def generate_explanation(
        self, 
        candidate: Dict[str, Any], 
        job: Dict[str, Any], 
        skill_score: float, 
        experience_score: float
    ) -> ScoringExplanation:
        """Generate explanation for candidate scoring"""
        try:
            # Extract features for explanation
            features = self._extract_features(candidate, job, skill_score, experience_score)
            
            # Generate SHAP-like explanation (simplified for demo)
            explanation = self._generate_feature_importance(features, candidate, job)
            
            return explanation
        
        except Exception as e:
            logger.error(f"Error generating explanation: {e}")
            return ScoringExplanation(
                top_skills=candidate.get("skills", [])[:3],
                missing_skills=[],
                experience_match="Unable to generate explanation"
            )
    
    def _extract_features(
        self, 
        candidate: Dict[str, Any], 
        job: Dict[str, Any], 
        skill_score: float, 
        experience_score: float
    ) -> Dict[str, float]:
        """Extract numerical features for explanation"""
        candidate_skills = candidate.get("skills", [])
        required_skills = job.get("required_skills", [])
        
        features = {
            'skill_match': skill_score,
            'experience_match': experience_score,
            'education_level': self._quantify_education(candidate.get("education", "")),
            'years_experience': candidate.get("experience", 0),
            'skill_count': len(candidate_skills),
            'education_prestige': self._calculate_education_prestige(candidate.get("education", ""))
        }
        
        return features
    
    def _generate_feature_importance(
        self, 
        features: Dict[str, float], 
        candidate: Dict[str, Any], 
        job: Dict[str, Any]
    ) -> ScoringExplanation:
        """Generate feature importance explanation"""
        
        candidate_skills = candidate.get("skills", [])
        required_skills = job.get("required_skills", [])
        
        # Find matching and missing skills
        matching_skills = []
        missing_skills = []
        
        for req_skill in required_skills:
            found = False
            for cand_skill in candidate_skills:
                if req_skill.lower() in cand_skill.lower() or cand_skill.lower() in req_skill.lower():
                    matching_skills.append(req_skill)
                    found = True
                    break
            
            if not found:
                missing_skills.append(req_skill)
        
        # Generate experience explanation
        candidate_exp = candidate.get("experience", 0)
        required_exp = job.get("experience_required", 0)
        
        if candidate_exp >= required_exp:
            if candidate_exp > required_exp * 1.5:
                exp_explanation = f"Excellent experience match - {candidate_exp} years exceeds requirement of {required_exp} years"
            else:
                exp_explanation = f"Good experience match - {candidate_exp} years meets requirement of {required_exp} years"
        else:
            exp_explanation = f"Experience gap - {candidate_exp} years is below requirement of {required_exp} years"
        
        return ScoringExplanation(
            top_skills=matching_skills[:5],
            missing_skills=missing_skills,
            experience_match=exp_explanation
        )
    
    def _quantify_education(self, education: str) -> float:
        """Convert education to numerical score"""
        education_lower = education.lower()
        
        if "phd" in education_lower or "doctorate" in education_lower:
            return 4.0
        elif "master" in education_lower or "ms" in education_lower or "ma" in education_lower:
            return 3.0
        elif "bachelor" in education_lower or "bs" in education_lower or "ba" in education_lower:
            return 2.0
        elif "associate" in education_lower:
            return 1.0
        else:
            return 0.5
    
    def _calculate_education_prestige(self, education: str) -> float:
        """Calculate education prestige score"""
        prestigious_schools = [
            "stanford", "mit", "harvard", "berkeley", "caltech", 
            "carnegie mellon", "princeton", "yale", "columbia"
        ]
        
        education_lower = education.lower()
        for school in prestigious_schools:
            if school in education_lower:
                return 1.0
        
        return 0.5
    
    async def generate_shap_explanation(self, model, features: np.ndarray) -> Dict[str, Any]:
        """Generate SHAP explanation (placeholder for actual SHAP integration)"""
        try:
            # This would use actual SHAP in production
            # explainer = shap.Explainer(model)
            # shap_values = explainer(features)
            
            # For demo, return mock SHAP-like values
            mock_shap_values = np.random.uniform(-0.1, 0.1, len(self.feature_names))
            
            explanation = {
                "feature_importance": dict(zip(self.feature_names, mock_shap_values)),
                "base_value": 0.5,
                "prediction": np.sum(mock_shap_values) + 0.5
            }
            
            return explanation
        
        except Exception as e:
            logger.error(f"Error generating SHAP explanation: {e}")
            return {"error": str(e)}
    
    def create_explanation_summary(self, explanation: ScoringExplanation) -> str:
        """Create human-readable explanation summary"""
        summary_parts = []
        
        if explanation.top_skills:
            summary_parts.append(f"Strong match in: {', '.join(explanation.top_skills[:3])}")
        
        if explanation.missing_skills:
            summary_parts.append(f"Missing skills: {', '.join(explanation.missing_skills[:3])}")
        
        if explanation.experience_match:
            summary_parts.append(explanation.experience_match)
        
        return ". ".join(summary_parts) if summary_parts else "No detailed explanation available."
