import streamlit as st
import os
from core.llm import test_api_connection

# Header
st.markdown('<h1 class="gradient-text" style="font-size:38px;">Settings & API Configuration</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#94A3B8; font-size:16px;">Configure your API keys, model parameters, and local application preferences.</p>', unsafe_allow_html=True)

# Main settings layout
col_api, col_pref = st.columns(2, gap="large")

# Key file helper
def save_key_to_env(api_key: str):
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    lines = []
    key_exists = False
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
    with open(env_path, "w", encoding="utf-8") as f:
        for line in lines:
            if line.strip().startswith("NVIDIA_API_KEY"):
                f.write(f"NVIDIA_API_KEY={api_key}\n")
                key_exists = True
            else:
                f.write(line)
        if not key_exists:
            f.write(f"NVIDIA_API_KEY={api_key}\n")

with col_api:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="color:#FFFFFF; margin-top:0px;">🔑 API Authentication</h3>', unsafe_allow_html=True)
    
    st.markdown(
        """
        <p style="color: #94A3B8; font-size: 13px;">
            The copywriter uses <b>NVIDIA NIM (NVIDIA Inference Microservices)</b> to run state-of-the-art open-source LLMs like Llama 3.3 and Mixtral.
            You need a developer API Key to proceed.
        </p>
        """,
        unsafe_allow_html=True
    )
    
    # Input key
    input_key = st.text_input(
        "NVIDIA API Key",
        value=st.session_state.get("api_key", ""),
        type="password",
        placeholder="nvapi-..."
    )
    
    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    
    btn_test, btn_save = st.columns(2)
    
    with btn_test:
        test_btn = st.button("🧪 Test Connection", use_container_width=True)
    with btn_save:
        save_btn = st.button("💾 Save Key", use_container_width=True)
        
    if test_btn:
        if not input_key:
            st.error("Please enter an API Key first.")
        else:
            with st.spinner("Connecting to NVIDIA NIM endpoints..."):
                ok, msg = test_api_connection(input_key)
                if ok:
                    st.success(msg)
                else:
                    st.error(f"Connection failed: {msg}")
                    
    if save_btn:
        st.session_state["api_key"] = input_key
        os.environ["NVIDIA_API_KEY"] = input_key
        try:
            save_key_to_env(input_key)
            st.success("API key saved in local .env configuration!")
        except Exception as e:
            st.error(f"Could not save key to .env file: {e}")
            
    st.markdown("---")
    st.markdown(
        """
        <h4 style="color:#FFFFFF;">How to get an NVIDIA API Key:</h4>
        <ol style="color:#94A3B8; font-size:13px; padding-left:15px;">
            <li>Go to the <a href="https://build.nvidia.com" target="_blank" style="color:#A855F7;">NVIDIA Build Portal</a>.</li>
            <li>Sign in with your developer account (free 1000 credits for testing).</li>
            <li>Navigate to Llama 3.3 70B Instruct or any NIM catalog model.</li>
            <li>Click <b>Get API Key</b> and copy it here.</li>
        </ol>
        """,
        unsafe_allow_html=True
    )
    
    st.markdown('</div>', unsafe_allow_html=True)

with col_pref:
    st.markdown('<div class="glass-card" style="height:100%;">', unsafe_allow_html=True)
    st.markdown('<h3 style="color:#FFFFFF; margin-top:0px;">Preferences</h3>', unsafe_allow_html=True)
    
    st.markdown(
        """
        <p style="color: #94A3B8; font-size: 13px;">
            These defaults will pre-populate the advanced settings panel on the Copy Generator screen.
        </p>
        """,
        unsafe_allow_html=True
    )
    
    # Store settings defaults in session state
    if "default_model" not in st.session_state:
        st.session_state["default_model"] = "Llama-3.3 70B Instruct"
    if "default_temp" not in st.session_state:
        st.session_state["default_temp"] = 0.7
        
    def_model = st.selectbox(
        "Default Model",
        ["Llama-3.3 70B Instruct", "Llama-3.1 405B Instruct", "Mixtral 8x7B Instruct", "Llama-3.1 Nemotron 70B Instruct"],
        index=["Llama-3.3 70B Instruct", "Llama-3.1 405B Instruct", "Mixtral 8x7B Instruct", "Llama-3.1 Nemotron 70B Instruct"].index(st.session_state["default_model"])
    )
    
    def_temp = st.slider(
        "Default Temperature",
        0.0, 2.0,
        st.session_state["default_temp"]
    )
    
    save_pref_btn = st.button("Save Preferences", use_container_width=True)
    if save_pref_btn:
        st.session_state["default_model"] = def_model
        st.session_state["default_temp"] = def_temp
        st.success("App preferences saved successfully!")
        
    st.markdown("</div>", unsafe_allow_html=True)
