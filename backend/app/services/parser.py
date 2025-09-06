import fitz  # PyMuPDF
import spacy
import re
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

class ResumeParser:
    def __init__(self):
        # Load spaCy model (download with: python -m spacy download en_core_web_sm)
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    async def parse_resume(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Parse resume content and extract structured information"""
        try:
            # Extract text from PDF
            text = self._extract_text_from_pdf(file_content)
            
            # Parse structured information
            parsed_data = {
                "raw_text": text,
                "name": self._extract_name(text),
                "email": self._extract_email(text),
                "phone": self._extract_phone(text),
                "skills": self._extract_skills(text),
                "experience": self._extract_experience(text),
                "education": self._extract_education(text),
                "summary": self._extract_summary(text)
            }
            
            return parsed_data
        
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
            return {"error": str(e), "raw_text": ""}
    
    def _extract_text_from_pdf(self, file_content: bytes) -> str:
        """Extract text from PDF using PyMuPDF"""
        try:
            doc = fitz.open(stream=file_content, filetype="pdf")
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            return ""
    
    def _extract_name(self, text: str) -> str:
        """Extract candidate name from resume text"""
        lines = text.split('\n')
        # Usually the name is in the first few lines
        for line in lines[:5]:
            line = line.strip()
            if len(line) > 2 and len(line) < 50:
                # Simple heuristic: if it looks like a name
                if re.match(r'^[A-Za-z\s\.]+$', line) and len(line.split()) <= 4:
                    return line
        return "Unknown"
    
    def _extract_email(self, text: str) -> str:
        """Extract email address from resume text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else ""
    
    def _extract_phone(self, text: str) -> str:
        """Extract phone number from resume text"""
        phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        matches = re.findall(phone_pattern, text)
        return ''.join(matches[0]) if matches else ""
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills from resume text"""
        # Common technical skills
        skill_keywords = [
            'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C#', 'Go', 'Rust',
            'React', 'Angular', 'Vue', 'Node.js', 'Express', 'Django', 'Flask',
            'Spring', 'Spring Boot', 'Hibernate', 'JPA',
            'HTML', 'CSS', 'SASS', 'LESS', 'Bootstrap', 'Tailwind',
            'SQL', 'PostgreSQL', 'MySQL', 'MongoDB', 'Redis', 'Elasticsearch',
            'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Jenkins',
            'Git', 'GitHub', 'GitLab', 'Bitbucket',
            'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch', 'Scikit-learn',
            'Data Analysis', 'Pandas', 'NumPy', 'Matplotlib', 'Seaborn',
            'REST API', 'GraphQL', 'Microservices', 'DevOps', 'CI/CD',
            'Agile', 'Scrum', 'Kanban', 'JIRA', 'Confluence'
        ]
        
        found_skills = []
        text_lower = text.lower()
        
        for skill in skill_keywords:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        
        return found_skills
    
    def _extract_experience(self, text: str) -> int:
        """Extract years of experience from resume text"""
        # Look for patterns like "5 years", "3+ years", etc.
        experience_patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
            r'(\d+)\+?\s*years?\s*in',
            r'experience\s*:?\s*(\d+)\+?\s*years?'
        ]
        
        for pattern in experience_patterns:
            matches = re.findall(pattern, text.lower())
            if matches:
                return int(matches[0])
        
        # If no explicit experience mentioned, estimate from work history
        work_years = len(re.findall(r'\b(19|20)\d{2}\b', text))
        return max(0, work_years - 1) if work_years > 1 else 0
    
    def _extract_education(self, text: str) -> str:
        """Extract education information from resume text"""
        education_keywords = [
            'Bachelor', 'Master', 'PhD', 'Doctorate', 'MBA', 'MS', 'BS', 'BA', 'MA',
            'University', 'College', 'Institute', 'School'
        ]
        
        lines = text.split('\n')
        education_lines = []
        
        for line in lines:
            for keyword in education_keywords:
                if keyword.lower() in line.lower():
                    education_lines.append(line.strip())
                    break
        
        return '; '.join(education_lines[:3])  # Return top 3 education entries
    
    def _extract_summary(self, text: str) -> str:
        """Extract or generate a summary from resume text"""
        # Look for summary/objective sections
        summary_keywords = ['summary', 'objective', 'profile', 'about']
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            if any(keyword in line.lower() for keyword in summary_keywords):
                # Get next few lines as summary
                summary_lines = []
                for j in range(i+1, min(i+5, len(lines))):
                    if lines[j].strip() and len(lines[j]) > 20:
                        summary_lines.append(lines[j].strip())
                
                if summary_lines:
                    return ' '.join(summary_lines)
        
        # If no summary section found, create a basic one
        return f"Professional with experience in {', '.join(self._extract_skills(text)[:3])}"
