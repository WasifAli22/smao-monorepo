"""
AI Service - LLM Integration (FREE Providers)

Supports:
- Groq (FREE - Llama 3, Mixtral) - Primary
- Google Gemini (FREE tier)  
- Anthropic Claude (if API key provided)
"""

import json
import httpx
from typing import Optional
from app.config import get_settings

settings = get_settings()


class AIService:
    """
    AI Service using FREE LLM providers.
    
    Priority:
    1. Groq (free, fast - uses Llama 3.3 70B)
    2. Google Gemini (free tier)
    3. Anthropic Claude (if key provided)
    4. Demo mode (no API key)
    """
    
    def __init__(self):
        self.groq_key = settings.groq_api_key if hasattr(settings, 'groq_api_key') else None
        self.gemini_key = settings.gemini_api_key if hasattr(settings, 'gemini_api_key') else None
        self.anthropic_key = settings.anthropic_api_key if hasattr(settings, 'anthropic_api_key') else None
    
    async def generate_content(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.8,
    ) -> dict:
        """
        Generate content using FREE LLM.
        
        Returns parsed JSON response with:
        - thought_process
        - caption
        - hashtags
        - image_prompt (optional)
        """
        
        # Try Groq first (FREE)
        if self.groq_key:
            return await self._call_groq(system_prompt, user_prompt, temperature)
        
        # Try Google Gemini (FREE)
        if self.gemini_key:
            return await self._call_gemini(system_prompt, user_prompt, temperature)
        
        # Try Anthropic Claude
        if self.anthropic_key:
            return await self._call_anthropic(system_prompt, user_prompt, temperature)
        
        # Fallback to demo
        return self._demo_response(user_prompt)
    
    async def _call_groq(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
    ) -> dict:
        """Call Groq API (FREE - Llama 3.3 70B)."""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.groq_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "llama-3.3-70b-versatile",
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": temperature,
                        "response_format": {"type": "json_object"},
                    },
                )
                
                if response.status_code == 200:
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]
                    return json.loads(content)
                else:
                    print(f"Groq error: {response.text}")
                    return self._demo_response(user_prompt)
                    
        except Exception as e:
            print(f"Groq API Error: {e}")
            return self._demo_response(user_prompt)
    
    async def _call_gemini(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
    ) -> dict:
        """Call Google Gemini API (FREE tier)."""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.gemini_key}",
                    headers={"Content-Type": "application/json"},
                    json={
                        "contents": [{
                            "parts": [{
                                "text": f"{system_prompt}\n\n{user_prompt}\n\nRespond ONLY with valid JSON."
                            }]
                        }],
                        "generationConfig": {
                            "temperature": temperature,
                            "responseMimeType": "application/json",
                        }
                    },
                )
                
                if response.status_code == 200:
                    data = response.json()
                    content = data["candidates"][0]["content"]["parts"][0]["text"]
                    return json.loads(content)
                else:
                    print(f"Gemini error: {response.text}")
                    return self._demo_response(user_prompt)
                    
        except Exception as e:
            print(f"Gemini API Error: {e}")
            return self._demo_response(user_prompt)
    
    async def _call_anthropic(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
    ) -> dict:
        """Call Anthropic Claude API."""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": self.anthropic_key,
                        "anthropic-version": "2023-06-01",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": "claude-3-haiku-20240307",
                        "max_tokens": 1024,
                        "system": system_prompt,
                        "messages": [
                            {"role": "user", "content": f"{user_prompt}\n\nRespond ONLY with valid JSON."}
                        ],
                    },
                )
                
                if response.status_code == 200:
                    data = response.json()
                    content = data["content"][0]["text"]
                    # Extract JSON from response
                    if "```json" in content:
                        content = content.split("```json")[1].split("```")[0]
                    elif "```" in content:
                        content = content.split("```")[1].split("```")[0]
                    return json.loads(content.strip())
                else:
                    print(f"Anthropic error: {response.text}")
                    return self._demo_response(user_prompt)
                    
        except Exception as e:
            print(f"Anthropic API Error: {e}")
            return self._demo_response(user_prompt)
    
    def _demo_response(self, prompt: str) -> dict:
        """Demo response when no API key is configured."""
        return {
            "thought_process": "Demo mode: Configure GROQ_API_KEY (free) or GEMINI_API_KEY (free) for real AI generation.",
            "caption": "🚀 Exciting developments in AI! Check out the latest innovations that are transforming how we work.\n\nThe future is here, and it's powered by intelligent automation.",
            "hashtags": ["#AI", "#Automation", "#FutureOfWork", "#TechInnovation"],
            "image_prompt": "A futuristic workspace with holographic displays showing AI analytics, sleek minimalist design, soft blue and purple gradient lighting, photorealistic render, 4K quality, professional tech aesthetic",
        }


class ImageService:
    """
    Image Generation Service.
    
    Options:
    - Replicate (FLUX/SDXL) - paid
    - Pollinations.ai - FREE!
    """
    
    def __init__(self):
        self.replicate_token = settings.replicate_api_token if hasattr(settings, 'replicate_api_token') else None
    
    async def generate_image(self, prompt: str) -> Optional[str]:
        """
        Generate an image from a text prompt.
        Uses Pollinations.ai (FREE) if no Replicate token.
        
        Returns the URL of the generated image.
        """
        # Use FREE Pollinations.ai
        # This returns a direct image URL
        encoded_prompt = prompt.replace(" ", "%20")
        return f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true"
