from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from transformers import pipeline
import re
from typing import Tuple
import logging

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    def __init__(self):
        # Initialize VADER sentiment analyzer
        self.vader_analyzer = SentimentIntensityAnalyzer()
        
        # Initialize DistilBERT sentiment pipeline (fallback to VADER if not available)
        try:
            self.bert_analyzer = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                return_all_scores=True
            )
        except Exception as e:
            logger.warning(f"Could not load DistilBERT model: {e}")
            self.bert_analyzer = None
    
    async def analyze_message(self, message: str) -> Tuple[float, str]:
        """Analyze sentiment and intent of a message"""
        try:
            # Clean the message
            cleaned_message = self._clean_message(message)
            
            # Analyze sentiment
            sentiment_score = self._analyze_sentiment(cleaned_message)
            
            # Detect intent
            intent = self._detect_intent(cleaned_message)
            
            return sentiment_score, intent
        
        except Exception as e:
            logger.error(f"Error analyzing message: {e}")
            return 0.0, "general"
    
    def _clean_message(self, message: str) -> str:
        """Clean and preprocess the message"""
        # Remove extra whitespace
        message = re.sub(r'\s+', ' ', message.strip())
        
        # Remove special characters but keep punctuation
        message = re.sub(r'[^\w\s\.\!\?\,\-\']', '', message)
        
        return message
    
    def _analyze_sentiment(self, message: str) -> float:
        """Analyze sentiment using VADER and optionally DistilBERT"""
        try:
            # Use VADER for primary sentiment analysis
            vader_scores = self.vader_analyzer.polarity_scores(message)
            vader_sentiment = vader_scores['compound']
            
            # If DistilBERT is available, use ensemble approach
            if self.bert_analyzer:
                try:
                    bert_results = self.bert_analyzer(message)[0]
                    
                    # Convert DistilBERT output to compound score
                    positive_score = next(item['score'] for item in bert_results if item['label'] == 'POSITIVE')
                    negative_score = next(item['score'] for item in bert_results if item['label'] == 'NEGATIVE')
                    
                    bert_sentiment = positive_score - negative_score
                    
                    # Ensemble: average of VADER and DistilBERT
                    final_sentiment = (vader_sentiment + bert_sentiment) / 2
                    
                except Exception as e:
                    logger.warning(f"DistilBERT analysis failed, using VADER only: {e}")
                    final_sentiment = vader_sentiment
            else:
                final_sentiment = vader_sentiment
            
            # Normalize to [-1, 1] range
            return max(-1.0, min(1.0, final_sentiment))
        
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return 0.0
    
    def _detect_intent(self, message: str) -> str:
        """Detect the intent of the message"""
        message_lower = message.lower()
        
        # Define intent patterns
        intent_patterns = {
            "status_inquiry": [
                "status", "update", "progress", "hear back", "when will", "how long",
                "application status", "any news", "any update"
            ],
            "culture_inquiry": [
                "culture", "team", "environment", "work life", "company values",
                "what is it like", "tell me about", "atmosphere"
            ],
            "complaint": [
                "disappointed", "frustrated", "unhappy", "problem", "issue",
                "haven't heard", "no response", "taking too long", "delay"
            ],
            "follow_up": [
                "follow up", "following up", "checking in", "touch base",
                "wanted to reach out", "just wanted to", "quick question"
            ],
            "feedback_request": [
                "feedback", "why was i", "what went wrong", "improve",
                "what could i", "suggestions", "advice"
            ],
            "scheduling": [
                "schedule", "interview", "meeting", "available", "time",
                "calendar", "when can we", "set up"
            ],
            "technical_question": [
                "technical", "coding", "programming", "development",
                "technology", "tools", "stack", "requirements"
            ]
        }
        
        # Check for intent matches
        for intent, patterns in intent_patterns.items():
            for pattern in patterns:
                if pattern in message_lower:
                    return intent
        
        return "general"
    
    def get_sentiment_category(self, sentiment_score: float) -> str:
        """Categorize sentiment score"""
        if sentiment_score >= 0.5:
            return "very_positive"
        elif sentiment_score >= 0.1:
            return "positive"
        elif sentiment_score >= -0.1:
            return "neutral"
        elif sentiment_score >= -0.5:
            return "negative"
        else:
            return "very_negative"
    
    def analyze_batch_messages(self, messages: list) -> dict:
        """Analyze sentiment for multiple messages"""
        try:
            results = {
                "total_messages": len(messages),
                "sentiment_distribution": {
                    "very_positive": 0,
                    "positive": 0,
                    "neutral": 0,
                    "negative": 0,
                    "very_negative": 0
                },
                "average_sentiment": 0.0,
                "intent_distribution": {}
            }
            
            total_sentiment = 0.0
            
            for message in messages:
                sentiment_score, intent = await self.analyze_message(message)
                
                # Update sentiment distribution
                category = self.get_sentiment_category(sentiment_score)
                results["sentiment_distribution"][category] += 1
                
                # Update intent distribution
                results["intent_distribution"][intent] = results["intent_distribution"].get(intent, 0) + 1
                
                total_sentiment += sentiment_score
            
            # Calculate average sentiment
            if messages:
                results["average_sentiment"] = total_sentiment / len(messages)
            
            return results
        
        except Exception as e:
            logger.error(f"Error in batch sentiment analysis: {e}")
            return {"error": str(e)}
