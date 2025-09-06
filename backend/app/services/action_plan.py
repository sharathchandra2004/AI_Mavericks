import google.generativeai as genai
import os
from typing import Dict, Any, List
from app.models.schemas import ActionPlanResponse
import json
import logging

logger = logging.getLogger(__name__)

class ActionPlanService:
    def __init__(self):
        # Initialize Gemini API
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-pro')
        else:
            logger.warning("GEMINI_API_KEY not found. Action plan will use mock data.")
            self.model = None
    
    async def generate_action_plan(
        self, 
        job_id: str, 
        context_data: Dict[str, Any] = None
    ) -> ActionPlanResponse:
        """Generate AI-powered action plan using Gemini API"""
        try:
            if self.model is None:
                return self._generate_mock_action_plan(job_id, context_data)
            
            # Prepare context for Gemini
            prompt = self._build_prompt(job_id, context_data)
            
            # Generate response using Gemini
            response = self.model.generate_content(prompt)
            
            # Parse the response
            action_plan = self._parse_gemini_response(response.text)
            
            return action_plan
        
        except Exception as e:
            logger.error(f"Error generating action plan: {e}")
            return self._generate_mock_action_plan(job_id, context_data)
    
    def _build_prompt(self, job_id: str, context_data: Dict[str, Any]) -> str:
        """Build prompt for Gemini API"""
        base_prompt = f"""
        You are an AI hiring consultant. Generate actionable recommendations to improve diversity, 
        reduce bias, and enhance the hiring process for job ID: {job_id}.
        
        Context Data:
        {json.dumps(context_data, indent=2) if context_data else "No specific context provided"}
        
        Please provide recommendations in the following categories:
        1. General Recommendations (3-5 items)
        2. Priority Actions (2-3 most important items)
        3. Diversity Improvements (2-4 specific actions)
        4. Bias Mitigation Steps (2-4 concrete steps)
        
        Format your response as JSON with the following structure:
        {{
            "recommendations": ["recommendation 1", "recommendation 2", ...],
            "priority_actions": ["priority 1", "priority 2", ...],
            "diversity_improvements": ["diversity 1", "diversity 2", ...],
            "bias_mitigation_steps": ["bias step 1", "bias step 2", ...]
        }}
        
        Focus on practical, actionable advice that can be implemented immediately.
        """
        
        return base_prompt
    
    def _parse_gemini_response(self, response_text: str) -> ActionPlanResponse:
        """Parse Gemini API response into ActionPlanResponse"""
        try:
            # Try to extract JSON from the response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start != -1 and json_end != -1:
                json_str = response_text[json_start:json_end]
                parsed_data = json.loads(json_str)
                
                return ActionPlanResponse(
                    recommendations=parsed_data.get("recommendations", []),
                    priority_actions=parsed_data.get("priority_actions", []),
                    diversity_improvements=parsed_data.get("diversity_improvements", []),
                    bias_mitigation_steps=parsed_data.get("bias_mitigation_steps", [])
                )
            else:
                # If no JSON found, parse as text
                return self._parse_text_response(response_text)
        
        except Exception as e:
            logger.error(f"Error parsing Gemini response: {e}")
            return self._generate_mock_action_plan("unknown", {})
    
    def _parse_text_response(self, response_text: str) -> ActionPlanResponse:
        """Parse text response when JSON parsing fails"""
        lines = response_text.split('\n')
        
        recommendations = []
        priority_actions = []
        diversity_improvements = []
        bias_mitigation_steps = []
        
        current_section = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect sections
            if "recommendation" in line.lower() and ":" in line:
                current_section = "recommendations"
                continue
            elif "priority" in line.lower() and ":" in line:
                current_section = "priority_actions"
                continue
            elif "diversity" in line.lower() and ":" in line:
                current_section = "diversity_improvements"
                continue
            elif "bias" in line.lower() and ":" in line:
                current_section = "bias_mitigation_steps"
                continue
            
            # Add items to current section
            if line.startswith(('-', '*', '•')) or line[0].isdigit():
                clean_line = line.lstrip('-*•0123456789. ')
                
                if current_section == "recommendations":
                    recommendations.append(clean_line)
                elif current_section == "priority_actions":
                    priority_actions.append(clean_line)
                elif current_section == "diversity_improvements":
                    diversity_improvements.append(clean_line)
                elif current_section == "bias_mitigation_steps":
                    bias_mitigation_steps.append(clean_line)
        
        return ActionPlanResponse(
            recommendations=recommendations or ["Review current hiring practices"],
            priority_actions=priority_actions or ["Implement bias training"],
            diversity_improvements=diversity_improvements or ["Expand recruitment channels"],
            bias_mitigation_steps=bias_mitigation_steps or ["Use structured interviews"]
        )
    
    def _generate_mock_action_plan(self, job_id: str, context_data: Dict[str, Any]) -> ActionPlanResponse:
        """Generate mock action plan when Gemini API is not available"""
        return ActionPlanResponse(
            recommendations=[
                "Implement structured interview processes to reduce subjective bias",
                "Expand recruitment channels to reach more diverse candidate pools",
                "Use blind resume screening for initial candidate evaluation",
                "Provide unconscious bias training for all hiring managers",
                "Set diversity targets and track progress regularly"
            ],
            priority_actions=[
                "Review and update job descriptions to use inclusive language",
                "Implement diverse interview panels with at least 2 interviewers",
                "Establish clear, objective evaluation criteria for all roles"
            ],
            diversity_improvements=[
                "Partner with diverse professional organizations and universities",
                "Implement employee referral programs with diversity incentives",
                "Create internship programs targeting underrepresented groups",
                "Review compensation bands to ensure pay equity"
            ],
            bias_mitigation_steps=[
                "Use standardized interview questions for all candidates",
                "Implement scoring rubrics for objective candidate evaluation",
                "Require bias training completion before participating in hiring",
                "Regular audit of hiring decisions for demographic patterns"
            ]
        )
    
    async def generate_contextual_recommendations(
        self, 
        diversity_score: float, 
        bias_flags: List[str], 
        hiring_velocity: int
    ) -> List[str]:
        """Generate contextual recommendations based on specific metrics"""
        recommendations = []
        
        # Diversity-based recommendations
        if diversity_score < 0.6:
            recommendations.extend([
                "Urgent: Diversity score is below acceptable threshold",
                "Expand recruitment to historically black colleges and universities (HBCUs)",
                "Partner with women in tech organizations",
                "Review job requirements to remove unnecessary barriers"
            ])
        elif diversity_score < 0.7:
            recommendations.extend([
                "Moderate diversity concerns detected",
                "Consider diverse sourcing strategies",
                "Implement diverse interview panels"
            ])
        
        # Bias-based recommendations
        if "gender" in bias_flags:
            recommendations.append("Implement gender-blind resume screening")
        if "experience" in bias_flags:
            recommendations.append("Focus on skills and potential over years of experience")
        if "education" in bias_flags:
            recommendations.append("Value practical skills and portfolio over educational pedigree")
        
        # Hiring velocity recommendations
        if hiring_velocity < 5:
            recommendations.append("Consider streamlining the interview process to improve candidate experience")
        elif hiring_velocity > 20:
            recommendations.append("Ensure quality is maintained despite high hiring volume")
        
        return recommendations
