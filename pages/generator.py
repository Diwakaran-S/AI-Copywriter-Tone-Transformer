import streamlit as st
import tempfile
import os
import json
from core.prompts import get_template_options, get_template_data, PLATFORMS, TONES
from core.llm import generate_marketing_copy, test_api_connection
from core.database import save_generation
from core.analyzer import analyze_copy_quality
from exports.pdf_export import create_pdf_file
from exports.docx_export import create_docx_file

# Header
st.markdown('<h1 class="gradient-text" style="font-size:38px;">AI Copywriter & Tone Transformer</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#94A3B8; font-size:16px;">Transform raw product descriptions into high-performing, platform-optimized marketing copies.</p>', unsafe_allow_html=True)

# Check API key first
api_key = os.getenv("NVIDIA_API_KEY")
if not api_key:
    st.info("💡 Please set your NVIDIA NIM API Key in the **Settings** page to start generating marketing copies.", icon="ℹ️")

# Session states for form variables
for field in ["prod_name", "prod_desc", "prod_category", "prod_audience", "prod_usp"]:
    if field not in st.session_state:
        st.session_state[field] = ""

# Setup template selector action
if "prev_template" not in st.session_state:
    st.session_state["prev_template"] = "None"

# Define columns
col_inputs, col_outputs = st.columns([1, 1], gap="large")

with col_inputs:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="color:#FFFFFF; margin-top:0px;">1. Product Details</h3>', unsafe_allow_html=True)
    
    # Template Selector
    selected_template = st.selectbox(
        "Choose a Prompt Template",
        ["None"] + get_template_options(),
        key="template_selector"
    )
    
    # Pre-fill inputs when template changes
    if selected_template != st.session_state["prev_template"]:
        st.session_state["prev_template"] = selected_template
        if selected_template != "None":
            data = get_template_data(selected_template)
            st.session_state["prod_name"] = data["product_name"]
            st.session_state["prod_desc"] = data["product_description"]
            st.session_state["prod_category"] = data["category"]
            st.session_state["prod_audience"] = data["target_audience"]
            st.session_state["prod_usp"] = data["usp"]
            st.rerun() # Refresh to populate inputs
            
    # Form Inputs
    product_name = st.text_input("Product Name", value=st.session_state["prod_name"], placeholder="e.g. TaskFlow Pro")
    product_category = st.text_input("Category / Niche", value=st.session_state["prod_category"], placeholder="e.g. Productivity Software")
    target_audience = st.text_input("Target Audience", value=st.session_state["prod_audience"], placeholder="e.g. Project Managers, Distributed Teams")
    product_description = st.text_area("Product Description", value=st.session_state["prod_desc"], placeholder="Explain what the product does...", height=100)
    product_usp = st.text_area("Unique Selling Points (USPs)", value=st.session_state["prod_usp"], placeholder="What makes this unique compared to competitors?", height=70)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3 style="color:#FFFFFF; margin-top:0px;">2. Campaign Goals</h3>', unsafe_allow_html=True)
    
    col_plat, col_tone = st.columns(2)
    with col_plat:
        platform = st.selectbox("Target Platform", PLATFORMS)
    with col_tone:
        tone = st.selectbox("Writing Tone", TONES)
        
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Advanced AI Settings
    with st.expander("⚙️ Advanced AI & Model Settings"):
        st.markdown('<div style="padding-top:10px;">', unsafe_allow_html=True)
        
        model_name = st.selectbox(
            "AI Model",
            ["Llama-3.3 70B Instruct", "Llama-3.1 405B Instruct", "Mixtral 8x7B Instruct", "Llama-3.1 Nemotron 70B Instruct"]
        )
        
        temperature = st.slider(
            "Temperature", 0.0, 2.0, 0.7, 0.1,
            help="Higher values make output more creative & random. Lower values make it more focused and deterministic."
        )
        
        top_p = st.slider(
            "Top P", 0.0, 1.0, 0.9, 0.05,
            help="Controls diversity via nucleus sampling: 0.5 means half of all likelihood-weighted options are considered."
        )
        
        max_tokens = st.slider(
            "Max Tokens", 100, 2000, 1200, 50,
            help="The maximum number of tokens to generate."
        )
        
        presence_penalty = st.slider(
            "Presence Penalty", -2.0, 2.0, 0.0, 0.1,
            help="Positive values penalize new tokens based on whether they appear in the text so far, increasing the model's likelihood to talk about new topics."
        )
        
        frequency_penalty = st.slider(
            "Frequency Penalty", -2.0, 2.0, 0.0, 0.1,
            help="Positive values penalize new tokens based on their existing frequency in the text so far, decreasing repetition."
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Generate Button
    generate_btn = st.button("🚀 Generate Marketing Copy", use_container_width=True)

# Helper to load doc/pdf downloads
def get_pdf_bytes(data):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp_path = tmp.name
    try:
        create_pdf_file(data, tmp_path)
        with open(tmp_path, "rb") as f:
            return f.read()
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

def get_docx_bytes(data):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
        tmp_path = tmp.name
    try:
        create_docx_file(data, tmp_path)
        with open(tmp_path, "rb") as f:
            return f.read()
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

with col_outputs:
    # Trigger generation
    if generate_btn:
        if not api_key:
            st.error("NVIDIA NIM API Key is missing. Please set it in the Settings sidebar or Settings tab before generating.")
        elif not product_name or not product_description:
            st.error("Please fill in at least the Product Name and Product Description fields.")
        else:
            with st.spinner("Writing highly optimized copy with NVIDIA NIM..."):
                try:
                    settings_dict = {
                        "temperature": temperature,
                        "top_p": top_p,
                        "max_tokens": max_tokens,
                        "presence_penalty": presence_penalty,
                        "frequency_penalty": frequency_penalty
                    }
                    
                    # Run LLM copywriting chain
                    result = generate_marketing_copy(
                        product_name=product_name,
                        product_description=product_description,
                        category=product_category,
                        audience=target_audience,
                        usp=product_usp,
                        platform=platform,
                        tone=tone,
                        model_name=model_name,
                        settings=settings_dict
                    )
                    
                    # Analyze copywriting quality
                    scores = analyze_copy_quality(result["main_copy"], platform, tone, product_name)
                    
                    # Merge data and save in session state
                    full_payload = {
                        "product_name": product_name,
                        "category": product_category,
                        "audience": target_audience,
                        "platform": platform,
                        "tone": tone,
                        "model_used": model_name,
                        "prompt_inputs": {
                            "description": product_description,
                            "usp": product_usp
                        },
                        "generated_main": result["main_copy"],
                        "generated_alt_a": result["alt_version_a"],
                        "generated_alt_b": result["alt_version_b"],
                        "generated_short": result["short_version"],
                        "generated_ctas": result["cta_suggestions"],
                        "generated_hashtags": result["hashtag_suggestions"],
                        "generated_seo": result["seo_keywords"],
                        "readability_score": scores["readability"],
                        "engagement_score": scores["engagement"],
                        "persuasiveness_score": scores["persuasiveness"],
                        "brand_consistency_score": scores["brand_consistency"],
                        "recommendations": scores["recommendations"]
                    }
                    
                    # Save to local SQLite database
                    db_id = save_generation(
                        product_name=product_name,
                        category=product_category,
                        audience=target_audience,
                        platform=platform,
                        tone=tone,
                        model_used=model_name,
                        prompt_inputs={"description": product_description, "usp": product_usp},
                        generated_main=result["main_copy"],
                        generated_alt_a=result["alt_version_a"],
                        generated_alt_b=result["alt_version_b"],
                        generated_short=result["short_version"],
                        generated_ctas=result["cta_suggestions"],
                        generated_hashtags=result["hashtag_suggestions"],
                        generated_seo=result["seo_keywords"],
                        readability_score=scores["readability"],
                        engagement_score=scores["engagement"],
                        persuasiveness_score=scores["persuasiveness"],
                        brand_consistency_score=scores["brand_consistency"]
                    )
                    
                    full_payload["id"] = db_id
                    st.session_state["latest_generation"] = full_payload
                    st.success("🎉 Copy assets generated and saved to history database!")
                    
                except Exception as ex:
                    st.error(f"Generation Failed: {ex}")
                    
    # Display results if available
    if "latest_generation" in st.session_state:
        gdata = st.session_state["latest_generation"]
        
        # Tabs for multiple outputs
        tab_main, tab_alt_a, tab_alt_b, tab_short, tab_ctas, tab_hash, tab_seo = st.tabs([
            "📝 Main Copy", "🌟 Alt A", "💡 Alt B", "📱 Short Version", "🎯 CTAs", "🏷️ Hashtags", "🔍 SEO"
        ])
        
        with tab_main:
            st.markdown("#### Primary Copy")
            st.code(gdata["generated_main"], language="text")
            
        with tab_alt_a:
            st.markdown("#### Alternative Variation A")
            st.code(gdata["generated_alt_a"], language="text")
            
        with tab_alt_b:
            st.markdown("#### Alternative Variation B")
            st.code(gdata["generated_alt_b"], language="text")
            
        with tab_short:
            st.markdown("#### Short Social / Ad Copy")
            st.code(gdata["generated_short"], language="text")
            
        with tab_ctas:
            st.markdown("#### Recommended Calls to Action (CTAs)")
            for item in gdata["generated_ctas"]:
                st.markdown(f"- **{item}**")
                
        with tab_hash:
            st.markdown("#### Optimization Hashtags")
            tags = " ".join([f"#{t.strip('#')}" for t in gdata["generated_hashtags"] if t])
            st.info(tags)
            
        with tab_seo:
            st.markdown("#### Target SEO Keywords")
            keys = ", ".join([str(k) for k in gdata["generated_seo"] if k])
            st.info(keys)
            
        # Export Actions Box
        st.markdown("#### Export Creative Assets")
        exp_col1, exp_col2, exp_col3 = st.columns(3)
        
        with exp_col1:
            pdf_bytes = get_pdf_bytes(gdata)
            st.download_button(
                label="📄 Download PDF Portfolio",
                data=pdf_bytes,
                file_name=f"{gdata['product_name'].replace(' ', '_')}_copywrite.pdf",
                mime="application/pdf",
                use_container_width=True
            )
            
        with exp_col2:
            docx_bytes = get_docx_bytes(gdata)
            st.download_button(
                label="📝 Download Word Document",
                data=docx_bytes,
                file_name=f"{gdata['product_name'].replace(' ', '_')}_copywrite.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
            
        with exp_col3:
            # Plain text export
            txt_content = (
                f"CAMPAIGN REPORT: {gdata['product_name']}\n"
                f"Platform: {gdata['platform']} | Tone: {gdata['tone']}\n"
                f"Generated on: {gdata['model_used']}\n"
                f"=========================================\n\n"
                f"MAIN COPY:\n{gdata['generated_main']}\n\n"
                f"ALT A:\n{gdata['generated_alt_a']}\n\n"
                f"ALT B:\n{gdata['generated_alt_b']}\n\n"
                f"SHORT VERSION:\n{gdata['generated_short']}\n\n"
                f"CTAs:\n" + "\n".join([f"- {c}" for c in gdata['generated_ctas']]) + "\n\n"
                f"HASHTAGS:\n" + " ".join([f"#{t}" for t in gdata['generated_hashtags']]) + "\n\n"
                f"SEO KEYWORDS:\n" + ", ".join(gdata['generated_seo'])
            )
            st.download_button(
                label="📁 Download Plain Text",
                data=txt_content,
                file_name=f"{gdata['product_name'].replace(' ', '_')}_copywrite.txt",
                mime="text/plain",
                use_container_width=True
            )
            
        # Analysis panel
        st.markdown("---")
        st.markdown('<h3 style="color:#FFFFFF;">📊 Asset Quality Analysis</h3>', unsafe_allow_html=True)
        
        # Grid layout for scores
        s_col1, s_col2 = st.columns(2)
        with s_col1:
            st.markdown(f"**Readability Score**: {gdata['readability_score']}%")
            st.progress(gdata['readability_score'] / 100)
            
            st.markdown(f"**Engagement Score**: {gdata['engagement_score']}%")
            st.progress(gdata['engagement_score'] / 100)
            
        with s_col2:
            st.markdown(f"**Persuasiveness Score**: {gdata['persuasiveness_score']}%")
            st.progress(gdata['persuasiveness_score'] / 100)
            
            st.markdown(f"**Brand Consistency**: {gdata['brand_consistency_score']}%")
            st.progress(gdata['brand_consistency_score'] / 100)
            
        # Recommendations
        st.markdown("#### Improvement Recommendations")
        for rec in gdata.get("recommendations", []):
            st.markdown(f"💡 {rec}")
            
    else:
        st.markdown(
            """
            <div class="glass-card" style="text-align: center; height: 350px; display: flex; flex-direction: column; justify-content: center; align-items: center;">
                <span style="font-size: 48px;">🔮</span>
                <h3 style="color: #FFFFFF; margin-top: 15px;">Output Center</h3>
                <p style="color: #94A3B8; max-width: 300px; font-size: 14px;">Fill in the product details on the left and click Generate to see copy options and quality analysis.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
