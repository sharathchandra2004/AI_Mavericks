from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.db import get_supabase
from app.models.schemas import ChatMessage, ChatResponse, ChatLogResponse
from app.services.sentiment import SentimentAnalyzer
import uuid
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize sentiment analyzer
sentiment_analyzer = SentimentAnalyzer()

@router.post("/chat", response_model=ChatResponse)
async def chat_with_bot(
    message: ChatMessage,
    supabase = Depends(get_supabase)
):
    """Chat with the candidate experience bot"""
    try:
        # Analyze sentiment of the message
        sentiment_score, intent = await sentiment_analyzer.analyze_message(message.message)
        
        # Generate response based on intent
        response_text = generate_bot_response(message.message, intent)
        
        # Save chat log
        chat_data = {
            "user_id": str(message.candidate_id) if message.candidate_id else None,
            "candidate_id": str(message.candidate_id) if message.candidate_id else None,
            "message": message.message,
            "response": response_text,
            "sentiment_score": sentiment_score,
            "intent": intent
        }
        
        supabase.table("chat_logs").insert(chat_data).execute()
        
        return ChatResponse(
            response=response_text,
            sentiment_score=sentiment_score,
            intent=intent
        )
    
    except Exception as e:
        logger.error(f"Error in chat: {e}")
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

@router.get("/chat-history/{candidate_id}", response_model=List[ChatLogResponse])
async def get_chat_history(
    candidate_id: str,
    limit: int = 20,
    supabase = Depends(get_supabase)
):
    """Get chat history for a candidate"""
    try:
        result = supabase.table("chat_logs").select("*").eq("candidate_id", candidate_id).order("created_at", desc=True).limit(limit).execute()
        return [ChatLogResponse(**log) for log in result.data]
    
    except Exception as e:
        logger.error(f"Error fetching chat history: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch chat history: {str(e)}")

@router.get("/sentiment-analysis")
async def get_sentiment_analysis(
    days: int = 7,
    supabase = Depends(get_supabase)
):
    """Get sentiment analysis for recent chats"""
    try:
        result = supabase.table("chat_logs").select("sentiment_score", "intent", "created_at").gte("created_at", f"now() - interval '{days} days'").execute()
        
        if not result.data:
            return {
                "average_sentiment": 0.0,
                "total_chats": 0,
                "intent_distribution": {}
            }
        
        sentiments = [log["sentiment_score"] for log in result.data if log["sentiment_score"] is not None]
        avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0.0
        
        # Count intents
        intent_counts = {}
        for log in result.data:
            intent = log.get("intent", "unknown")
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        return {
            "average_sentiment": round(avg_sentiment, 2),
            "total_chats": len(result.data),
            "intent_distribution": intent_counts,
            "sentiment_trend": "positive" if avg_sentiment > 0.5 else "negative" if avg_sentiment < -0.1 else "neutral"
        }
    
    except Exception as e:
        logger.error(f"Error in sentiment analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze sentiment: {str(e)}")

def generate_bot_response(message: str, intent: str) -> str:
    """Generate appropriate bot response based on message and intent"""
    
    responses = {
        "status_inquiry": [
            "Thank you for checking in! Your application is currently being reviewed by our team. We typically respond within 3-5 business days.",
            "I can see your application is in progress. Our hiring team is carefully reviewing all candidates and will update you soon.",
            "Your application status is under review. We appreciate your patience as we ensure a thorough evaluation process."
        ],
        "culture_inquiry": [
            "Great question! Our company culture values collaboration, innovation, and continuous learning. We believe in creating an inclusive environment where everyone can thrive.",
            "We're proud of our diverse and inclusive culture. Our team members come from various backgrounds and we celebrate different perspectives.",
            "Our culture emphasizes work-life balance, professional growth, and making a meaningful impact. We'd love to tell you more during the interview process!"
        ],
        "complaint": [
            "I understand your frustration, and I sincerely apologize for any delays. Let me escalate this to our hiring team for immediate attention.",
            "I'm sorry to hear about your experience. Your feedback is valuable to us, and I'll make sure the right people are aware of this issue.",
            "Thank you for bringing this to our attention. I'll personally follow up with our team to ensure you receive an update promptly."
        ],
        "follow_up": [
            "Thank you for your continued interest! I'll check with the hiring team and ensure you receive an update within the next 2 business days.",
            "I appreciate your follow-up. The team is still in the decision-making process, and we'll have news for you very soon.",
            "Thanks for reaching out. Your application is still being considered, and we'll contact you with next steps shortly."
        ],
        "feedback_request": [
            "I understand you'd like feedback on your interview. While I can't provide specific details, I can connect you with our HR team for more personalized feedback.",
            "Thank you for asking for feedback - it shows your commitment to growth. Our team will try to provide constructive feedback when possible.",
            "We appreciate candidates who seek feedback. I'll note your request and see if our hiring team can provide some insights."
        ],
        "general": [
            "Thank you for your message! How can I help you with your application today?",
            "I'm here to assist you with any questions about your application or our hiring process.",
            "Hello! I'm happy to help you with information about your application status or our company."
        ]
    }
    
    # Get appropriate responses for the intent
    intent_responses = responses.get(intent, responses["general"])
    
    # For demo, return the first response (in production, could use ML to select best response)
    return intent_responses[0]
