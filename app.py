import streamlit as st
import os
from dotenv import load_dotenv

# Set page layout and config first
st.set_page_config(
    page_title="AI Copywriter & Tone Transformer",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load env variables with override=True to reload changes from .env
load_dotenv(override=True)

# Sync environment variable and session state
env_key = os.getenv("NVIDIA_API_KEY", "").strip()

# If the env file has a valid key (not the placeholder), use it
if env_key and env_key != "your_api_key_here":
    st.session_state["api_key"] = env_key
else:
    # If not set in env, check session state
    if "api_key" not in st.session_state:
        st.session_state["api_key"] = ""

# Keep environment updated with current session state
if st.session_state["api_key"] and st.session_state["api_key"] != "your_api_key_here":
    os.environ["NVIDIA_API_KEY"] = st.session_state["api_key"]
else:
    # Ensure environment is cleared of placeholder to prevent 401s
    if "NVIDIA_API_KEY" in os.environ and os.environ["NVIDIA_API_KEY"] == "your_api_key_here":
        del os.environ["NVIDIA_API_KEY"]

def load_css(file_name: str) -> None:
    """Helper to inject custom CSS styling into the Streamlit app."""
    css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), file_name)
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        # Fallback if CSS is missing
        st.markdown(
            """
            <style>
            html, body, [data-testid="stAppViewContainer"] {
                background-color: #0A0D14;
                color: #E2E8F0;
            }
            </style>
            """, 
            unsafe_allow_html=True
        )

# Inject custom global styling
load_css("assets/custom.css")

# Programmatic page routing using st.Page and st.navigation (Streamlit >= 1.35.0)
dashboard_page = st.Page("pages/dashboard.py", title="Dashboard", icon="📊", default=True)
generator_page = st.Page("pages/generator.py", title="Copy Generator", icon="✍️")
rewriter_page = st.Page("pages/rewriter.py", title="Content Rewriter", icon="🔄")
history_page = st.Page("pages/history.py", title="History", icon="📜")
settings_page = st.Page("pages/settings.py", title="Settings", icon="⚙️")
about_page = st.Page("pages/about.py", title="About", icon="ℹ️")

# Create Navigation structure
pg = st.navigation({
    "Main Platform": [dashboard_page, generator_page, rewriter_page],
    "Management": [history_page, settings_page, about_page]
})

# Sidebar branding & info
with st.sidebar:
    st.markdown('<h1 class="gradient-text" style="font-size:22px; margin-bottom:5px;">CopyWriter AI</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color:#94A3B8; font-size:12px; margin-top:0px;">NVIDIA NIM Copywriting Suite</p>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Quick API Status Check
    api_key = os.getenv("NVIDIA_API_KEY") or st.session_state["api_key"]
    if api_key and api_key != "your_api_key_here":
        st.success("🟢 NIM API Active", icon="✅")
    else:
        st.warning("🔴 NIM API Key Missing", icon="⚠️")

# Run the page
pg.run()
