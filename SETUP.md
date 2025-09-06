# HireFlow - AI-Powered Hiring Platform Setup Guide

## Overview
HireFlow is a comprehensive AI-powered hiring platform with bias detection, diversity monitoring, and candidate experience optimization.

## Tech Stack
- **Frontend**: Next.js 14 + TailwindCSS + shadcn/ui
- **Backend**: FastAPI + Python
- **Database**: Supabase (PostgreSQL)
- **AI/ML**: PyMuPDF, spaCy, Sentence-Transformers, Fairlearn, SHAP, VADER, DistilBERT, Gemini API

## Prerequisites
- Python 3.8+
- Node.js 18+
- Supabase account
- Gemini API key (optional)

## Backend Setup

### 1. Environment Variables
Create a `.env` file in the `backend/` directory:

```env
# Supabase Configuration
SUPABASE_URL=your_supabase_project_url
SUPABASE_SERVICE_KEY=your_supabase_service_role_key

# Gemini API Configuration (optional)
GEMINI_API_KEY=your_gemini_api_key

# Application Configuration
DEBUG=True
LOG_LEVEL=INFO
```

### 2. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 3. Download AI Models
```bash
# Download spaCy model
python -m spacy download en_core_web_sm

# Sentence-Transformers and other models will be downloaded automatically on first use
```

### 4. Database Setup
1. Create a new Supabase project
2. Run the SQL schema from `supabase/schema.sql`
3. Run the seed data from `supabase/seed_data.sql`

### 5. Start Backend Server
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Frontend Setup

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Start Development Server
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

### Resume & Job Management
- `POST /api/resume/upload` - Upload and parse resumes
- `POST /api/resume/candidates` - Create candidate
- `GET /api/resume/candidates` - List candidates
- `POST /api/resume/jobs` - Create job posting
- `GET /api/resume/jobs` - List jobs

### Scoring & Analysis
- `POST /api/scoring/score` - Score candidate for job
- `GET /api/scoring/results/{candidate_id}/{job_id}` - Get scoring result
- `POST /api/scoring/batch-score` - Batch score candidates

### Dashboard & Analytics
- `GET /api/dashboard/stats` - Get dashboard statistics
- `GET /api/dashboard/diversity/{job_id}` - Get diversity metrics
- `GET /api/dashboard/risk-heatmap` - Get risk heatmap data
- `GET /api/dashboard/bias-alerts` - Get bias alerts

### Feedback & Human-in-the-Loop
- `POST /api/feedback/action` - Record recruiter action
- `GET /api/feedback/actions` - Get recruiter actions
- `POST /api/feedback/override/{action_id}` - Override bias flag

### Action Plans
- `POST /api/action-plan/generate` - Generate AI action plan
- `GET /api/action-plan/recommendations/{job_id}` - Get contextual recommendations
- `GET /api/action-plan/metrics/{job_id}` - Get action plan metrics

### Chatbot
- `POST /api/bot/chat` - Chat with candidate bot
- `GET /api/bot/chat-history/{candidate_id}` - Get chat history
- `GET /api/bot/sentiment-analysis` - Get sentiment analysis

## Features

### 1. Resume & Job Upload
- PDF/DOC/DOCX file parsing with PyMuPDF
- NLP-based information extraction with spaCy
- Structured data storage in Supabase

### 2. Skill Gap Analysis
- Sentence-Transformers for semantic skill matching
- Embedding-based similarity calculations
- Missing skills identification

### 3. Candidate Scoring
- ML-based scoring algorithm
- Skill match + experience scoring
- Bias flag detection

### 4. Bias Detection
- Fairlearn integration for demographic parity
- Pattern-based bias detection
- Human-in-the-loop feedback system

### 5. Explainability
- SHAP-based feature importance
- Human-readable explanations
- Scoring rationale generation

### 6. Dashboard Analytics
- Real-time diversity metrics
- Risk heatmap visualization
- Bias alert monitoring
- Sentiment analysis trends

### 7. AI Action Plans
- Gemini API integration for recommendations
- Contextual improvement suggestions
- Diversity and bias mitigation strategies

### 8. Candidate Experience Bot
- VADER + DistilBERT sentiment analysis
- Intent detection and response generation
- FAQ retrieval with FAISS (planned)

## Database Schema

### Core Tables
- `candidates` - Candidate information and parsed resumes
- `jobs` - Job postings and requirements
- `scoring_results` - AI scoring results and explanations
- `recruiter_actions` - Human feedback and overrides
- `chat_logs` - Candidate interaction history
- `diversity_metrics` - Diversity and bias metrics

### Row-Level Security
- HR role: Full access to all data
- Recruiter role: Limited access to assigned candidates
- Candidate role: Access to own data only

## Development Notes

### Mock Data
The system includes comprehensive mock data for demonstration:
- 5 diverse candidate profiles
- 3 job postings with different requirements
- Sample recruiter actions with bias flags
- Chat logs with various sentiment scores
- Scoring results and diversity metrics

### AI Models
- Models are downloaded automatically on first use
- Fallback to simpler algorithms if models fail to load
- Configurable thresholds for bias detection

### Error Handling
- Comprehensive error logging
- Graceful degradation when AI services are unavailable
- User-friendly error messages

## Production Deployment

### Environment Variables
Set production environment variables:
- `DEBUG=False`
- `LOG_LEVEL=WARNING`
- Secure JWT secrets
- Production database URLs

### Security
- Enable Row-Level Security in Supabase
- Implement proper JWT authentication
- Use HTTPS in production
- Validate all file uploads

### Performance
- Enable database connection pooling
- Implement caching for AI model results
- Use CDN for static assets
- Monitor API response times

## Troubleshooting

### Common Issues
1. **spaCy model not found**: Run `python -m spacy download en_core_web_sm`
2. **Supabase connection failed**: Check URL and service key
3. **AI models loading slowly**: First-time download can take several minutes
4. **CORS errors**: Ensure frontend URL is in allowed origins

### Logs
- Backend logs: Check console output or log files
- Frontend logs: Check browser developer console
- Database logs: Check Supabase dashboard

## Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License
This project is licensed under the MIT License.

