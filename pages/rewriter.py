import streamlit as st
import os
from core.llm import rewrite_content
from core.database import save_generation

# Header
st.markdown('<h1 class="gradient-text" style="font-size:38px;">Content Rewriter & Tone Transformer</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#94A3B8; font-size:16px;">Refine, adapt, and rewrite existing copy into different styles or formats instantly.</p>', unsafe_allow_html=True)

# Check API key first
api_key = os.getenv("NVIDIA_API_KEY")
if not api_key:
    st.info("💡 Please set your NVIDIA NIM API Key in the **Settings** page to start rewriting content.", icon="ℹ️")

col_left, col_right = st.columns(2, gap="large")

with col_left:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="color:#FFFFFF; margin-top:0px;">Input Copy</h3>', unsafe_allow_html=True)
    
    input_text = st.text_area(
        "Paste your existing copy here", 
        placeholder="Type or paste the marketing copy you want to improve or transform...",
        height=220
    )
    
    rewrite_action = st.selectbox(
        "Transformation Action",
        [
            "Make Professional",
            "Make Friendly",
            "Make Luxury",
            "Make Persuasive",
            "Shorten",
            "Expand",
            "Humanize",
            "Improve Grammar"
        ]
    )
    
    # Simple model settings
    st.markdown("---")
    rewriter_model = st.selectbox(
        "Select Model",
        ["Llama-3.3 70B Instruct", "Llama-3.1 405B Instruct", "Mixtral 8x7B Instruct", "Llama-3.1 Nemotron 70B Instruct"]
    )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Trigger Button
    transform_btn = st.button("🔄 Transform Content", use_container_width=True)

with col_right:
    st.markdown('<div class="glass-card" style="height:100%;">', unsafe_allow_html=True)
    st.markdown('<h3 style="color:#FFFFFF; margin-top:0px;">Optimized Version</h3>', unsafe_allow_html=True)
    
    if transform_btn:
        if not api_key:
            st.error("NVIDIA NIM API Key is missing. Please configure it in Settings.")
        elif not input_text.strip():
            st.error("Please enter some text in the Input Copy area first.")
        else:
            with st.spinner("Transforming content style..."):
                try:
                    settings_dict = {
                        "temperature": 0.6,
                        "top_p": 0.9,
                        "max_tokens": 1000
                    }
                    
                    rewritten = rewrite_content(
                        content=input_text,
                        action=rewrite_action,
                        model_name=rewriter_model,
                        settings=settings_dict
                    )
                    
                    st.session_state["rewritten_output"] = {
                        "original": input_text,
                        "rewritten": rewritten,
                        "action": rewrite_action,
                        "model": rewriter_model
                    }
                    st.success("✨ Copy transformed successfully!")
                except Exception as ex:
                    st.error(f"Transformation failed: {ex}")
                    
    # Display results
    if "rewritten_output" in st.session_state:
        out_data = st.session_state["rewritten_output"]
        
        st.text_area(
            "Transformed Text",
            value=out_data["rewritten"],
            height=220,
            key="transformed_textbox"
        )
        
        # Save to DB option
        st.markdown("#### Save to Campaign History")
        save_col1, save_col2 = st.columns([2, 1])
        
        with save_col1:
            save_name = st.text_input("Campaign / Product Name", placeholder="e.g. Rewritten Email Campaign", key="rewriter_save_name")
        with save_col2:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            db_save_btn = st.button("💾 Save Record", use_container_width=True)
            
        if db_save_btn:
            if not save_name:
                st.error("Please enter a campaign/product name to save the record.")
            else:
                try:
                    save_generation(
                        product_name=save_name,
                        category="Rewriter Transformation",
                        audience="N/A",
                        platform="Rewriter Platform",
                        tone=out_data["action"],
                        model_used=out_data["model"],
                        prompt_inputs={"original_text": out_data["original"]},
                        generated_main=out_data["rewritten"]
                    )
                    st.success("✅ Saved to SQLite successfully!")
                except Exception as db_err:
                    st.error(f"Failed to save to database: {db_err}")
                    
        # Export Actions
        st.markdown("#### Export Output")
        st.download_button(
            label="📁 Download Plain Text File",
            data=out_data["rewritten"],
            file_name=f"{rewrite_action.lower().replace(' ', '_')}_output.txt",
            mime="text/plain",
            use_container_width=True
        )
    else:
        st.markdown(
            """
            <div style="text-align: center; height: 350px; display: flex; flex-direction: column; justify-content: center; align-items: center;">
                <span style="font-size: 48px;">🪄</span>
                <p style="color: #94A3B8; max-width: 250px; font-size: 14px; margin-top:15px;">Your transformed copy will appear here. Adjust the action and click Transform.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    st.markdown('</div>', unsafe_allow_html=True)
