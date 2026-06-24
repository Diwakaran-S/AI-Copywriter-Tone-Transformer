import os
import json
import logging
from typing import Dict, Any, List, Optional, Tuple
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import SimpleJsonOutputParser

# Load env variables
load_dotenv()

# Logger config
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# List of models
MODELS = {
    "Llama-3.3 70B Instruct": "meta/llama-3.3-70b-instruct",
    "Llama-3.1 405B Instruct": "meta/llama-3.1-405b-instruct",
    "Mixtral 8x7B Instruct": "mistralai/mixtral-8x7b-instruct-v0.1",
    "Llama-3.1 Nemotron 70B Instruct": "nvidia/llama-3.1-nemotron-70b-instruct"
}

def get_api_key() -> Optional[str]:
    """Retrieve the NVIDIA API Key from environment variables."""
    key = os.getenv("NVIDIA_API_KEY")
    if not key or key.strip() == "your_api_key_here":
        return None
    return key.strip()

def get_llm_client(
    model_name: str,
    temperature: float = 0.7,
    top_p: float = 0.9,
    max_tokens: int = 1500,
    presence_penalty: float = 0.0,
    frequency_penalty: float = 0.0
) -> ChatOpenAI:
    """Create a ChatOpenAI client pointing to the NVIDIA NIM endpoint."""
    api_key = get_api_key()
    if not api_key:
        raise ValueError("NVIDIA_API_KEY not configured or set to default placeholder. Please configure a valid key in your .env file or the Settings page.")
    
    # Map friendly name to API model identifier if needed
    model_id = MODELS.get(model_name, model_name)
    
    return ChatOpenAI(
        model=model_id,
        openai_api_key=api_key,
        openai_api_base="https://integrate.api.nvidia.com/v1",
        temperature=temperature,
        model_kwargs={
            "top_p": top_p,
            "presence_penalty": presence_penalty,
            "frequency_penalty": frequency_penalty
        },
        max_tokens=max_tokens,
        timeout=60.0 # Extend timeout for larger models
    )

def test_api_connection(api_key: str) -> Tuple[bool, str]:
    """Test connection to the NVIDIA NIM API using Llama 3.3 70B."""
    try:
        test_client = ChatOpenAI(
            model="meta/llama-3.3-70b-instruct",
            openai_api_key=api_key,
            openai_api_base="https://integrate.api.nvidia.com/v1",
            max_tokens=10,
            temperature=0.1,
            timeout=10.0
        )
        test_client.invoke("Hello, connection test.")
        return True, "Successfully connected to NVIDIA NIM API!"
    except Exception as e:
        logger.error(f"NVIDIA API connection check failed: {e}")
        return False, str(e)

def generate_marketing_copy(
    product_name: str,
    product_description: str,
    category: str,
    audience: str,
    usp: str,
    platform: str,
    tone: str,
    model_name: str,
    settings: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Generate all versions of marketing copy in a structured format.
    To generate multiple outputs (Main Copy, Alt A, Alt B, Short, CTAs, Hashtags, SEO)
    in a single LLM call, we instruct the LLM to output a JSON.
    """
    llm = get_llm_client(
        model_name=model_name,
        temperature=settings.get("temperature", 0.7),
        top_p=settings.get("top_p", 0.9),
        max_tokens=settings.get("max_tokens", 1500),
        presence_penalty=settings.get("presence_penalty", 0.0),
        frequency_penalty=settings.get("frequency_penalty", 0.0)
    )
    
    # Prompt template design
    system_prompt = (
        "You are an award-winning marketing strategist and copywriter. "
        "You MUST respond ONLY with a valid JSON object matching the requested schema. "
        "Do not include any pre-text, post-text, or markdown formatting blocks like ```json."
    )
    
    user_prompt_template = """
Generate copy assets for the platform "{platform}" in a "{tone}" tone.
Ensure the copies align with the specific guidelines of {platform}.
- For LinkedIn: Professional, industry insights, personal branding, format with line breaks and moderate emojis.
- For Instagram: Visual-focused hooks, engaging body, high emoji usage, dynamic tone.
- For Facebook: Community-centric, storytelling, click-engaging hooks.
- For Twitter/X: Punchy, high-impact, short sentences, micro-threads style if required.
- For Email Campaign: Catchy subject line, clear body copy, and high click-through CTA.
- For Product Landing Page: Conversion-oriented headers, feature benefits, subheadings, and clear CTAs.
- For Google Ads: Strict character limits style, highlight value props, clear CTAs.
- For YouTube Description: Hook, video chapters outline style, subscription CTA, platform optimized.

Product Metadata:
- Product Name: {product_name}
- Category: {category}
- Target Audience: {audience}
- Description: {product_description}
- Unique Selling Points (USPs): {usp}

Your response must be a single JSON object with EXACTLY the following keys:
{{
  "main_copy": "The primary marketing copy, fully written and formatted (using appropriate emojis, line breaks, and hashtags if platform-appropriate)",
  "alt_version_a": "An alternate version of the copy focusing on a different angle (e.g. benefits-led or problem-solution)",
  "alt_version_b": "A second alternate version of the copy focusing on another angle (e.g. storytelling or urgency-led)",
  "short_version": "A concise, bite-sized copy suitable for quick posts, notifications or SMS",
  "cta_suggestions": ["CTA Option 1", "CTA Option 2", "CTA Option 3", "CTA Option 4", "CTA Option 5"],
  "hashtag_suggestions": ["tag1", "tag2", "tag3", "tag4", "tag5"],
  "seo_keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"]
}}
"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("user", user_prompt_template)
    ])
    
    # Chain with JSON Parser
    chain = prompt | llm
    
    try:
        response = chain.invoke({
            "platform": platform,
            "tone": tone,
            "product_name": product_name,
            "category": category,
            "audience": audience,
            "product_description": product_description,
            "usp": usp
        })
        
        content = response.content.strip()
        
        # Clean any accidental markdown code blocks
        if content.startswith("```json"):
            content = content.replace("```json", "", 1)
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        parsed_data = json.loads(content)
        return parsed_data
    except json.JSONDecodeError as je:
        logger.error(f"JSON parsing error: {je}. Raw output was: {response.content if 'response' in locals() else 'None'}")
        # Return fallback structured layout
        return get_fallback_generation(product_name, platform, tone, str(response.content) if 'response' in locals() else "")
    except Exception as e:
        logger.error(f"LLM copywriting error: {e}")
        raise e

def rewrite_content(
    content: str,
    action: str,
    model_name: str,
    settings: Dict[str, Any]
) -> str:
    """
    Rewrite or improve an existing copy based on user's instruction/action.
    """
    llm = get_llm_client(
        model_name=model_name,
        temperature=settings.get("temperature", 0.7),
        top_p=settings.get("top_p", 0.9),
        max_tokens=settings.get("max_tokens", 1000)
    )
    
    system_prompt = (
        "You are an elite marketing copywriter specializing in content refinement and tone transformation. "
        "Your task is to take the provided text and apply the specific modification request."
    )
    
    actions_guide = {
        "Make Professional": "Rewrite the text to sound highly professional, corporate, and authoritative. Maintain a clear, business-appropriate vocabulary.",
        "Make Friendly": "Rewrite the text to sound warm, welcoming, approachable, and helpful. Use a cheerful and inclusive tone.",
        "Make Luxury": "Rewrite the text to sound exclusive, premium, elegant, and sophisticated. Emphasize craftsmanship, status, and high-end experience.",
        "Make Persuasive": "Rewrite the text to sound highly persuasive, focusing on psychological triggers, benefit maximization, and clear calls to action.",
        "Shorten": "Condense the content drastically while maintaining its core message, value proposition, and key details. Make it punchy.",
        "Expand": "Flesh out the text, adding detailed benefits, engaging transitions, and richer narrative explanations, without fluff.",
        "Humanize": "Rewrite the text to sound natural, conversational, relatable, and human. Remove robotic phrasing, passive voice, and stiff structures.",
        "Improve Grammar": "Proofread, fix grammatical, styling, spelling, and syntactic issues, while polishing the flow and vocabulary. Maintain the original message."
    }
    
    action_description = actions_guide.get(action, "Improve and rewrite this content according to copywriting best practices.")
    
    user_prompt = f"""
Input Text to Modify:
"{content}"

Modification Goal:
{action_description}

Please output the improved version directly. Do not add conversational intro/outro text, just the final text itself.
"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("user", user_prompt)
    ])
    
    chain = prompt | llm
    
    try:
        response = chain.invoke({})
        return response.content.strip()
    except Exception as e:
        logger.error(f"LLM rewrite error: {e}")
        raise e

def get_fallback_generation(product_name: str, platform: str, tone: str, raw_content: str) -> Dict[str, Any]:
    """Helper to parse or format raw content if LLM fails to output valid JSON."""
    return {
        "main_copy": raw_content or f"Error formatting copy. Raw content length: {len(raw_content)}",
        "alt_version_a": "Unable to generate alternate version A due to parsing error.",
        "alt_version_b": "Unable to generate alternate version B due to parsing error.",
        "short_version": f"Check out {product_name} on {platform} today!",
        "cta_suggestions": ["Learn More", "Buy Now", "Get Started", "Try Free"],
        "hashtag_suggestions": ["marketing", "ai", "content", f"{platform.lower()}"],
        "seo_keywords": [product_name.lower(), platform.lower(), tone.lower()]
    }
