import re
from typing import Dict, Any, List

def analyze_copy_quality(
    text: str,
    platform: str,
    tone: str,
    product_name: str = ""
) -> Dict[str, Any]:
    """
    Analyze the quality of the generated copy and return scores (0-100)
    for Readability, Engagement, Persuasiveness, and Brand Consistency,
    as well as actionable recommendations.
    """
    if not text:
        return {
            "readability": 0,
            "engagement": 0,
            "persuasiveness": 0,
            "brand_consistency": 0,
            "recommendations": ["Copy is empty. Please generate some content first."]
        }
        
    recommendations: List[str] = []
    
    # 1. READABILITY SCORE (0-100)
    # Heuristic: shorter, clean sentences are easier to read.
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    num_sentences = len(sentences) or 1
    
    words = text.split()
    num_words = len(words) or 1
    
    avg_sentence_len = num_words / num_sentences
    
    # Target average sentence length is 10-16 words
    if avg_sentence_len < 10:
        readability = 95
    elif avg_sentence_len <= 16:
        readability = 100 - int((avg_sentence_len - 10) * 2)
    elif avg_sentence_len <= 25:
        readability = 85 - int((avg_sentence_len - 16) * 3)
    else:
        readability = max(30, 60 - int((avg_sentence_len - 25) * 1.5))
        
    if avg_sentence_len > 22:
        recommendations.append("Average sentence length is quite long. Break down sentences to improve readability.")
    
    # 2. ENGAGEMENT SCORE (0-100)
    # Heuristic: Emojis, questions, and hashtags (depending on platform) increase engagement.
    emoji_pattern = re.compile(
        r'[\u2600-\u27BF]|' # misc symbols and dingbats
        r'[\u1F300-\u1F6FF]|' # symbols and pictographs
        r'[\u1F900-\u1F9FF]|' # supplemental symbols
        r'[\u1F600-\u1F64F]' # emoticons
    )
    num_emojis = len(emoji_pattern.findall(text))
    num_questions = text.count("?")
    num_exclamations = text.count("!")
    num_hashtags = text.count("#")
    
    engagement_base = 50
    # Emoji bonus (up to 15)
    engagement_base += min(num_emojis * 4, 15)
    # Question bonus (encourages conversation, up to 15)
    engagement_base += min(num_questions * 8, 15)
    # Exclamation bonus (adds energy, up to 10)
    engagement_base += min(num_exclamations * 3, 10)
    
    # Platform specific checks
    if platform in ["Instagram", "Facebook", "LinkedIn"]:
        if num_hashtags == 0:
            engagement_base -= 10
            recommendations.append(f"Add 2-4 hashtags since this is for {platform} to extend reach.")
        else:
            engagement_base += min(num_hashtags * 3, 10)
            
    if platform == "Twitter/X" and len(text) > 280:
        engagement_base -= 15
        recommendations.append("Copy exceeds 280 characters, which might get truncated on Twitter/X.")
        
    engagement = min(100, max(15, engagement_base))
    
    if num_questions == 0:
        recommendations.append("Add a question to prompt responses and encourage audience interaction.")

    # 3. PERSUASIVENESS SCORE (0-100)
    # Heuristic: Presence of CTA, Urgency words, Benefit triggers
    cta_words = ["buy", "order", "get", "start", "try", "join", "subscribe", "download", "claim", "discover", "explore", "learn"]
    urgency_words = ["now", "today", "limited", "hurry", "instant", "deadline", "fast", "only", "running out"]
    benefit_words = ["free", "save", "guarantee", "easy", "proven", "smart", "results", "boost", "exclusive", "premium"]
    
    text_lower = text.lower()
    
    has_cta = any(w in text_lower for w in cta_words)
    has_urgency = any(w in text_lower for w in urgency_words)
    num_benefits = sum(1 for w in benefit_words if w in text_lower)
    
    persuasion_base = 40
    if has_cta:
        persuasion_base += 25
    else:
        recommendations.append("Add a strong call-to-action (CTA) to direct the reader on what to do next.")
        
    if has_urgency:
        persuasion_base += 15
    else:
        recommendations.append("Include urgency triggers (e.g. 'today', 'limited time') to increase immediate actions.")
        
    persuasion_base += min(num_benefits * 5, 20)
    persuasiveness = min(100, persuasion_base)
    
    # 4. BRAND CONSISTENCY SCORE (0-100)
    # Heuristic: Matches tone vocabulary
    tone_words = {
        "Professional": ["expert", "efficiency", "strategic", "solutions", "results", "standards", "professional", "industry"],
        "Friendly": ["welcome", "love", "share", "together", "happy", "smile", "cheers", "friendly", "enjoy"],
        "Casual": ["hey", "stuff", "cool", "super", "easy", "guys", "check out", "simple", "fun"],
        "Luxury": ["exquisite", "exclusive", "premium", "luxury", "bespoke", "handcrafted", "signature", "finest"],
        "Persuasive": ["must-have", "revolutionary", "proven", "unlock", "instant", "guaranteed", "mastery"],
        "Humorous": ["laugh", "funny", "oops", "seriously", "worst", "best", "joke", "fun", "hilarious"],
        "Technical": ["algorithm", "parameter", "integration", "infrastructure", "latency", "robust", "architecture", "data"],
        "Corporate": ["leverage", "synergy", "paradigm", "strategic alignment", "efficiency", "optimization", "enterprise"],
        "Startup Style": ["disrupt", "agile", "next-gen", "scale", "innovative", "hustle", "streamlined", "zero-to-one"]
    }
    
    target_vocab = tone_words.get(tone, [])
    matches = sum(1 for w in target_vocab if w in text_lower)
    
    # Base consistency
    consistency_base = 70
    consistency_base += min(matches * 8, 30)
    
    # Penalize mismatching characters
    # e.g., Professional/Corporate tone shouldn't have too many exclamation marks or casual slangs
    if tone in ["Professional", "Corporate", "Technical"] and (num_emojis > 3 or num_exclamations > 2):
        consistency_base -= 15
        recommendations.append(f"Limit emojis and exclamation marks to maintain a clean {tone} tone.")
        
    if tone == "Luxury" and "cheap" in text_lower:
        consistency_base -= 20
        recommendations.append("Avoid price-discounting language ('cheap') in a Luxury tone.")
        
    brand_consistency = min(100, max(20, consistency_base))
    
    if len(recommendations) == 0:
        recommendations.append("Excellent copywriting! This asset meets all platform guidelines.")
        
    return {
        "readability": readability,
        "engagement": engagement,
        "persuasiveness": persuasiveness,
        "brand_consistency": brand_consistency,
        "recommendations": recommendations[:4] # Return up to 4 recommendations
    }
