from google import genai
from core.config import settings
import json

def analyze_message(message_text: str) -> dict:
    if not settings.GEMINI_API_KEY:
        return {
            "intent": "unknown",
            "priority": "low",
            "suggested_reply": "Thank you for your message. We will get back to you soon."
        }
    
    try:
        from google.genai import types
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        
        prompt = f"""
Analyze the following customer message from a social media platform.
Message: "{message_text}"

Return a JSON object with three keys:
1. "intent" (string): One of 'sales', 'complaint', 'question', 'spam', 'support', or 'other'.
2. "priority" (string): One of 'high', 'medium', or 'low'.
3. "suggested_reply" (string): A short, polite drafted reply for an agent to use.

Only output valid JSON, no markdown block.
"""
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
            
        data = json.loads(text)
        return {
            "intent": data.get("intent", "other"),
            "priority": data.get("priority", "low"),
            "suggested_reply": data.get("suggested_reply", "")
        }
    except Exception as e:
        print(f"Error calling AI API: {e}")
        return {
            "intent": "unknown",
            "priority": "low",
            "suggested_reply": ""
        }
