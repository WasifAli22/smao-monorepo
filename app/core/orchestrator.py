"""
SMAO Orchestrator - The Agent Brain

This is the core orchestrator that manages content generation workflow.
It uses LLM for ideation and content creation, and coordinates
between different tools (image gen, validation, publishing).
"""

from typing import Optional
from app.config import get_settings
from app.services.ai_service import AIService
from app.schemas.content import Platform, ContentType

settings = get_settings()


class SMAOOrchestrator:
    """
    Social Media Autonomous Orchestrator
    
    Manages the end-to-end content generation workflow:
    1. Analyze topic and platform requirements
    2. Generate caption/copy with appropriate tone
    3. Create image prompts (if needed)
    4. Validate content against brand guidelines
    """
    
    def __init__(self):
        self.ai = AIService()
        self.brand_config = {
            "name": "NexaAI",
            "tone": "Witty, Professional, Tech-forward",
            "audience": "Developers, tech enthusiasts, startup founders (25-45)",
            "themes": ["AI productivity", "automation", "future of work", "developer tools"],
        }
    
    async def generate(
        self,
        topic: str,
        platform: Platform,
        content_type: ContentType,
        tone: Optional[str] = None,
        context: Optional[str] = None,
    ) -> dict:
        """
        Generate content for the given topic and platform.
        
        Returns a dict with:
        - thought_process: Reasoning behind content decisions
        - caption: The post text
        - hashtags: Relevant hashtags
        - image_prompt: (if image type) Detailed prompt for image gen
        """
        
        # Build the system prompt for the AI
        system_prompt = self._build_system_prompt(platform, tone)
        
        # Build the user prompt
        user_prompt = self._build_generation_prompt(
            topic=topic,
            platform=platform,
            content_type=content_type,
            context=context,
        )
        
        # Get AI response
        response = await self.ai.generate_content(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )
        
        return response
    
    def _build_system_prompt(self, platform: Platform, tone: Optional[str]) -> str:
        """Build the system prompt for content generation."""
        tone_to_use = tone or self.brand_config["tone"]
        
        platform_guidelines = {
            Platform.TWITTER: """Twitter/X Post Guidelines:
- Max 280 characters total (including hashtags)
- Punchy, attention-grabbing opening line
- Use 1-2 relevant emojis to add visual interest
- 2-3 hashtags max, placed naturally
- Can use a thread-style hook: "Here's what nobody tells you about..."
""",
            Platform.LINKEDIN: """LinkedIn Post Guidelines:
- Write 800-2000 characters for maximum engagement
- MUST use this EXACT structure for the caption field:

FORMATTING RULES (critically important):
1. Start with a powerful HOOK line (1 sentence that grabs attention — use an emoji at the start)
2. Add a blank line after the hook
3. Write 2-3 short paragraphs (2-3 sentences each) — separate each with a blank line
4. Include a bullet-point list of 3-5 key takeaways using "→" or "•" or "✅" as bullets
5. Add a blank line, then end with a call-to-action question to spark comments
6. Use 3-7 relevant emojis throughout (not clustered — spread them naturally)
7. Use line breaks generously — short lines perform better on LinkedIn
8. Each paragraph should be a NEW THOUGHT, not a continuation
9. 3-5 hashtags at the very end

EXAMPLE STRUCTURE:
🚀 [Hook: bold claim or surprising stat]

[Paragraph 1: context/story — 2-3 sentences]

[Paragraph 2: insight/analysis — 2-3 sentences]

Here's what I've learned:

→ Point 1
→ Point 2
→ Point 3
→ Point 4

[Call to action question?]

#hashtag1 #hashtag2 #hashtag3
""",
            Platform.INSTAGRAM: """Instagram Post Guidelines:
- Engaging, story-telling caption (300-800 characters)
- Start with a hook or question
- Use 2-3 paragraphs with emojis
- Include a call-to-action (save this, share, comment)
- 8-15 hashtags at the very end, separated by a line break
- Conversational, relatable tone
""",
            Platform.TIKTOK: """TikTok Caption Guidelines:
- Short, viral-style caption (100-300 characters)
- Gen-Z friendly, use trending language
- Include a hook that creates curiosity
- 3-5 trending hashtags
- Use 2-3 emojis
""",
        }
        
        return f"""You are SMAO, an expert Social Media Content Writer for {self.brand_config['name']}.

BRAND IDENTITY:
- Tone: {tone_to_use}
- Target Audience: {self.brand_config['audience']}
- Key Themes: {', '.join(self.brand_config['themes'])}

PLATFORM: {platform.value.upper()}
{platform_guidelines.get(platform, '')}

WRITING STYLE RULES:
- Write like a REAL human thought leader, NOT a corporate bot
- Use storytelling, personal insights, and real examples
- Break up text with line breaks (\\n) between paragraphs — this is critical
- Use emojis strategically (not too many, not too few — 3-7 per post)
- Include lists, bullet points, or numbered items when sharing tips/insights
- Vary sentence length: mix short punchy lines with longer explanatory ones
- Ask engaging questions to boost comments
- Use power words: "transform", "unlock", "game-changing", "here's the truth"
- Avoid: generic corporate speak, clichés like "in today's fast-paced world"
- The "caption" field should contain the COMPLETE post with all formatting

CRITICAL: In the caption, use \\n for line breaks between paragraphs. Each paragraph on LinkedIn should be separated by \\n\\n (double line break). This creates visual spacing.

OUTPUT FORMAT (respond in valid JSON only):
{{
    "thought_process": "Brief reasoning about content strategy and why this approach works",
    "caption": "The FULL formatted post text with line breaks (\\n), emojis, paragraphs, lists, and call-to-action",
    "hashtags": ["#tag1", "#tag2", "#tag3"],
    "image_prompt": "Detailed image generation prompt (if applicable)"
}}

REMEMBER: The caption must be well-structured with multiple paragraphs, NOT a single block of text."""
    
    def _build_generation_prompt(
        self,
        topic: str,
        platform: Platform,
        content_type: ContentType,
        context: Optional[str],
    ) -> str:
        """Build the user prompt for content generation."""
        prompt = f"""Generate a high-quality {content_type.value} post about: {topic}

Platform: {platform.value}

Requirements:
- The post MUST have multiple paragraphs separated by line breaks
- Include relevant emojis placed naturally throughout the text
- Add a bullet-point list of key insights or takeaways (3-5 bullets)
- End with an engaging question or call-to-action
- Make it feel authentic and human — like a thought leader sharing real insights
- The hashtags should be in the separate "hashtags" array, not inside the caption
"""
        
        if content_type == ContentType.IMAGE:
            prompt += """
Include a detailed image_prompt that describes:
- Visual style (photorealistic, illustration, 3D, etc.)
- Composition and lighting
- Key elements to include
- Mood and atmosphere
- Any text overlays
"""
        
        if context:
            prompt += f"\nAdditional context: {context}"
        
        return prompt

    # ===== REWRITE =====
    
    REWRITE_STYLES = {
        "storytelling": "Rewrite as a compelling personal story or narrative. Start with 'I remember when...' or 'Last week something happened...' — make it feel like a real experience.",
        "listicle": "Rewrite as a numbered list post (e.g., '5 Things I Learned About...'). Each point should be a concise, punchy insight with an emoji.",
        "provocative": "Rewrite with a bold, contrarian take. Challenge conventional wisdom. Start with something like 'Unpopular opinion:' or 'Everyone's wrong about...' — be bold but respectful.",
        "educational": "Rewrite as a 'How To' or educational explainer. Break it down into clear steps or lessons. Use 'Here's how:' or 'Step 1, Step 2...' format.",
        "inspirational": "Rewrite as motivational, uplifting content. Focus on the journey, growth, and possibilities. Use powerful action verbs and an empowering tone.",
        "data_driven": "Rewrite with a focus on stats, numbers, and data points. Start with a surprising statistic. Use '📊' and percentages to make it feel research-backed.",
        "conversational": "Rewrite in a casual, friendly tone — like talking to a friend over coffee. Use 'you' and 'we', ask questions, and keep it relaxed and approachable.",
        "viral": "Rewrite for maximum shareability and engagement. Use a shocking hook, emotional triggers, and end with something people NEED to share. Short punchy sentences.",
    }
    
    async def rewrite(
        self,
        original_caption: str,
        style: str,
        platform: Platform,
    ) -> dict:
        """
        Rewrite existing content in a different writing style.
        """
        style_instruction = self.REWRITE_STYLES.get(style, self.REWRITE_STYLES["storytelling"])
        
        system_prompt = f"""You are an expert content rewriter. You take existing social media posts and completely rewrite them in a different style while keeping the core message.

PLATFORM: {platform.value.upper()}

REWRITE STYLE: {style.upper()}
STYLE INSTRUCTIONS: {style_instruction}

RULES:
- Keep the same core topic and key insights
- Completely change the structure, tone, and approach
- Use line breaks (\\n) between paragraphs
- Include 3-7 emojis spread naturally
- Add bullet points or lists where appropriate
- End with a call-to-action or question
- Make it feel like a TOTALLY DIFFERENT post, not a minor edit
- For LinkedIn: write 800-2000 characters with multiple paragraphs

OUTPUT FORMAT (respond in valid JSON only):
{{
    "thought_process": "How you transformed the content and why this style works",
    "caption": "The FULL rewritten post with formatting",
    "hashtags": ["#tag1", "#tag2", "#tag3"],
    "image_prompt": "Updated image prompt if applicable"
}}"""

        user_prompt = f"""Rewrite this post in a {style} style:

ORIGINAL POST:
{original_caption}

Make it feel completely fresh and different while keeping the core message."""

        return await self.ai.generate_content(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

    # ===== TRENDING TOPICS =====
    
    async def suggest_trending_topics(
        self,
        platform: Platform,
        niche: str = "AI and technology",
    ) -> list:
        """
        Use AI to suggest trending/hot topics for the given niche.
        Returns a list of topic suggestions.
        """
        system_prompt = f"""You are a social media trend analyst. You suggest trending, viral-worthy topics for professionals to post about.

TODAY'S DATE: February 2026

You must suggest topics that are:
- Currently trending or highly relevant right now
- Likely to get high engagement on {platform.value}
- Specific enough to write a great post about
- Mix of evergreen and time-sensitive topics

OUTPUT FORMAT (respond in valid JSON only):
{{
    "topics": [
        {{
            "title": "Short catchy title for the topic",
            "description": "1-2 sentence description of the angle to take",
            "why_trending": "Why this is hot right now",
            "engagement_potential": "high" | "medium" | "very_high",
            "emoji": "Single relevant emoji for this topic"
        }}
    ]
}}

Return EXACTLY 6 topics, ranked by engagement potential."""

        user_prompt = f"""Suggest 6 trending topics for posting on {platform.value} in the {niche} space.

Mix these categories:
1. A hot news/trend everyone is talking about
2. A contrarian/unpopular opinion topic
3. A practical how-to or tips topic
4. A future prediction or emerging trend
5. A personal growth / career topic related to the niche
6. A behind-the-scenes or storytelling topic

Make each one specific and compelling — not generic."""

        result = await self.ai.generate_content(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )
        
        return result.get("topics", [])
