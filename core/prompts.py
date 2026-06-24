from typing import Dict, Any, List

TEMPLATES: Dict[str, Dict[str, str]] = {
    "SaaS Product": {
        "product_name": "TaskFlow Pro",
        "product_description": "An all-in-one project management and team collaboration tool with automated work scheduling, time tracking, and interactive project kanban boards.",
        "category": "Software as a Service (SaaS) / Productivity",
        "target_audience": "Project Managers, Distributed Teams, Freelancers, Engineering Managers",
        "usp": "Automated smart scheduling that handles resource dependencies and prevents team burnout without manual planning."
    },
    "E-commerce Product": {
        "product_name": "EcoStrides Biodegradable Sneakers",
        "product_description": "Stylish, lightweight running shoes crafted entirely from organic bamboo fibers and sugarcane foam soles that completely decompose within 12 months in a compost bin.",
        "category": "Sustainable Fashion & Footwear",
        "target_audience": "Eco-conscious Millennials, Athletes, Sustainability Advocates, Urban Professionals",
        "usp": "Zero carbon footprint footprint shoe that matches the durablity and comfort of top-tier running brands."
    },
    "Mobile App": {
        "product_name": "CalmSleep AI",
        "product_description": "A mobile application that monitors sleeping patterns via smartwatches and generates customized, real-time ambient soundscapes to induce deep sleep.",
        "category": "Health & Wellness / Mobile Software",
        "target_audience": "Insomniacs, Light Sleepers, Busy Corporate Executives, Meditation Enthusiasts",
        "usp": "Soundscapes adapt dynamically using AI according to heart-rate changes during sleep cycles."
    },
    "AI Product": {
        "product_name": "InsightGaze analytics",
        "product_description": "An AI platform that records user sessions on web applications and instantly highlights conversion bottlenecks using visual session replays and automated heatmaps.",
        "category": "Artificial Intelligence / Web Analytics",
        "target_audience": "Product Managers, Conversion Rate Optimization (CRO) Specialists, UX Designers",
        "usp": "Diagnoses conversion drops in real-time and suggests UI layout modifications using built-in design agents."
    },
    "Education Platform": {
        "product_name": "CodeAcademy Kids",
        "product_description": "An interactive, game-based learning platform teaching Python, Web Development, and AI Basics to children aged 8 to 15 through engaging sci-fi stories.",
        "category": "EdTech / Children Education",
        "target_audience": "Parents, Middle School Teachers, Homeschoolers, Curious Tech Kids",
        "usp": "Combines programming principles with an immersive space adventure story where code solves puzzles."
    },
    "Healthcare Product": {
        "product_name": "DiaBeat Smart Insulin Patch",
        "product_description": "A needle-free continuous glucose monitoring patch that delivers micro-doses of insulin automatically based on AI blood-sugar level projections.",
        "category": "Medical Devices / Health Tech",
        "target_audience": "Type 1 and Type 2 Diabetics, Endocrinologists, Elderly Patients, Caregivers",
        "usp": "Completely painless blood sugar control with predictive AI that prevents hypoglycemia before it occurs."
    },
    "Fitness Product": {
        "product_name": "HyperResist Smart Band",
        "product_description": "A high-tech resistance band setup with built-in load sensors that pairs with a TV or phone to track reps, form correctness, and actual force exerted.",
        "category": "Fitness Equipment / Home Gym",
        "target_audience": "Home Workout Enthusiasts, Calisthenics Practitioners, Physiotherapists",
        "usp": "Replaces bulky dumbbells with up to 150 lbs of smart resistance and real-time form correction coaching."
    }
}

PLATFORMS: List[str] = [
    "LinkedIn",
    "Instagram",
    "Facebook",
    "Twitter/X",
    "Email Campaign",
    "Product Landing Page",
    "Google Ads",
    "YouTube Description"
]

TONES: List[str] = [
    "Professional",
    "Friendly",
    "Casual",
    "Luxury",
    "Persuasive",
    "Humorous",
    "Technical",
    "Corporate",
    "Startup Style"
]

def get_template_options() -> List[str]:
    """Return keys of available prompt templates."""
    return list(TEMPLATES.keys())

def get_template_data(template_name: str) -> Dict[str, str]:
    """Retrieve data for a template. If not found, return empty fields."""
    return TEMPLATES.get(template_name, {
        "product_name": "",
        "product_description": "",
        "category": "",
        "target_audience": "",
        "usp": ""
    })
