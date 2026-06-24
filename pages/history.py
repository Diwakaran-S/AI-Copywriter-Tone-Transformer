import streamlit as st
import pandas as pd
import tempfile
import os
from core.database import get_history, delete_history_record, clear_all_history
from core.prompts import PLATFORMS, TONES
from exports.pdf_export import create_pdf_file
from exports.docx_export import create_docx_file

# Header
st.markdown('<h1 class="gradient-text" style="font-size:38px;">Campaign Archives & History</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#94A3B8; font-size:16px;">Search, filter, view, and export all your past marketing campaigns.</p>', unsafe_allow_html=True)

# Filters row
col_search, col_plat, col_tone = st.columns([2, 1, 1])

with col_search:
    search_query = st.text_input("🔍 Search History", placeholder="Search by Product Name, Audience, Category...")
with col_plat:
    platform_filter = st.selectbox("Platform", ["All Platforms"] + PLATFORMS)
with col_tone:
    tone_filter = st.selectbox("Tone", ["All Tones"] + TONES)

# Normalize filters
p_filter = None if platform_filter == "All Platforms" else platform_filter
t_filter = None if tone_filter == "All Tones" else tone_filter

# Fetch history
history_list = get_history(
    search_query=search_query,
    platform_filter=p_filter,
    tone_filter=t_filter
)

# Export whole history as CSV helper
def convert_history_to_csv(records):
    df = pd.DataFrame(records)
    if not df.empty:
        # Drop columns that are nested dicts/lists or format them
        df["prompt_inputs"] = df["prompt_inputs"].apply(lambda x: str(x))
        df["generated_ctas"] = df["generated_ctas"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
        df["generated_hashtags"] = df["generated_hashtags"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
        df["generated_seo"] = df["generated_seo"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
    return df.to_csv(index=False).encode('utf-8')

# Helpers for PDF/Word exports from history entries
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

# Show export actions if history has records
if history_list:
    col_info, col_exp_all, col_clear = st.columns([3, 1, 1])
    
    with col_info:
        st.markdown(f"**Found {len(history_list)} generation records**")
        
    with col_exp_all:
        csv_data = convert_history_to_csv(history_list)
        st.download_button(
            label="📥 Export All as CSV",
            data=csv_data,
            file_name="copywrite_history_export.csv",
            mime="text/csv",
            use_container_width=True
        )
        
    with col_clear:
        # Double-check confirmation container
        if "confirm_delete_all" not in st.session_state:
            st.session_state["confirm_delete_all"] = False
            
        if not st.session_state["confirm_delete_all"]:
            if st.button("🚨 Clear All History", type="secondary", use_container_width=True):
                st.session_state["confirm_delete_all"] = True
                st.rerun()
        else:
            # Show actual confirmation buttons
            st.markdown("<p style='color:#EF4444; font-size:12px; margin-bottom:5px; font-weight:600;'>Are you sure? This cannot be undone!</p>", unsafe_allow_html=True)
            yes_col, no_col = st.columns(2)
            with yes_col:
                if st.button("Yes, Clear", type="primary", use_container_width=True):
                    clear_all_history()
                    st.session_state["confirm_delete_all"] = False
                    st.success("History cleared!")
                    st.rerun()
            with no_col:
                if st.button("Cancel", use_container_width=True):
                    st.session_state["confirm_delete_all"] = False
                    st.rerun()
                    
    st.markdown("---")
    
    # Iterate records and list in expanders
    for item in history_list:
        timestamp_formatted = item["timestamp"].split('.')[0]
        expander_title = f"{item['product_name']} — {item['platform']} ({item['tone']}) — {timestamp_formatted}"
        
        with st.expander(expander_title):
            # Inner tabs
            tab_main, tab_alt, tab_meta, tab_analysis = st.tabs([
                "📄 Main Copy", "✨ Variations & Assets", "⚙️ Meta & Parameters", "📊 Quality Analysis"
            ])
            
            with tab_main:
                st.code(item["generated_main"], language="text")
                
            with tab_alt:
                sub_col1, sub_col2 = st.columns(2)
                with sub_col1:
                    st.markdown("**Alternative Version A**")
                    st.code(item["generated_alt_a"] or "N/A", language="text")
                    
                    st.markdown("**Alternative Version B**")
                    st.code(item["generated_alt_b"] or "N/A", language="text")
                with sub_col2:
                    st.markdown("**Short Version**")
                    st.code(item["generated_short"] or "N/A", language="text")
                    
                    st.markdown("**Calls To Action (CTAs)**")
                    ctas_list = item["generated_ctas"]
                    for cta in ctas_list:
                        st.markdown(f"- {cta}")
                        
                st.markdown("---")
                # Hashtags & SEO
                tags_col, seo_col = st.columns(2)
                with tags_col:
                    st.markdown("**Hashtags**")
                    tags_line = " ".join([f"#{t}" for t in item["generated_hashtags"] if t])
                    st.info(tags_line or "No hashtags generated.")
                with seo_col:
                    st.markdown("**SEO Keywords**")
                    keywords_line = ", ".join(item["generated_seo"])
                    st.info(keywords_line or "No SEO keywords generated.")
                    
            with tab_meta:
                col_meta1, col_meta2 = st.columns(2)
                with col_meta1:
                    st.markdown(f"**Category/Niche**: {item.get('category', 'N/A')}")
                    st.markdown(f"**Target Audience**: {item.get('audience', 'N/A')}")
                with col_meta2:
                    st.markdown(f"**Model Used**: {item.get('model_used', 'N/A')}")
                    # Raw description and USPs
                    inputs = item.get("prompt_inputs", {})
                    st.markdown(f"**Description**: {inputs.get('description', 'N/A')}")
                    if inputs.get("usp"):
                        st.markdown(f"**USPs**: {inputs.get('usp', 'N/A')}")
                        
            with tab_analysis:
                # Progress bars for scores
                sc_col1, sc_col2 = st.columns(2)
                with sc_col1:
                    r_score = item.get("readability_score", 0)
                    st.markdown(f"**Readability Score**: {r_score}%")
                    st.progress(r_score / 100)
                    
                    e_score = item.get("engagement_score", 0)
                    st.markdown(f"**Engagement Score**: {e_score}%")
                    st.progress(e_score / 100)
                with sc_col2:
                    p_score = item.get("persuasiveness_score", 0)
                    st.markdown(f"**Persuasiveness Score**: {p_score}%")
                    st.progress(p_score / 100)
                    
                    b_score = item.get("brand_consistency_score", 0)
                    st.markdown(f"**Brand Consistency Score**: {b_score}%")
                    st.progress(b_score / 100)
                    
            # Export / Delete actions for this record
            exp_col1, exp_col2, exp_col3, delete_col = st.columns([1, 1, 1, 1])
            
            with exp_col1:
                pdf_data = get_pdf_bytes(item)
                st.download_button(
                    label="📄 Download PDF",
                    data=pdf_data,
                    file_name=f"{item['product_name'].replace(' ', '_')}_{item['id']}.pdf",
                    mime="application/pdf",
                    key=f"dl_pdf_{item['id']}",
                    use_container_width=True
                )
                
            with exp_col2:
                docx_data = get_docx_bytes(item)
                st.download_button(
                    label="📝 Download DOCX",
                    data=docx_data,
                    file_name=f"{item['product_name'].replace(' ', '_')}_{item['id']}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    key=f"dl_docx_{item['id']}",
                    use_container_width=True
                )
                
            with exp_col3:
                txt_content = (
                    f"CAMPAIGN ARCHIVE: {item['product_name']}\n"
                    f"Platform: {item['platform']} | Tone: {item['tone']}\n"
                    f"Generated on: {item['model_used']}\n"
                    f"=========================================\n\n"
                    f"MAIN COPY:\n{item['generated_main']}\n"
                )
                st.download_button(
                    label="📁 Download TXT",
                    data=txt_content,
                    file_name=f"{item['product_name'].replace(' ', '_')}_{item['id']}.txt",
                    mime="text/plain",
                    key=f"dl_txt_{item['id']}",
                    use_container_width=True
                )
                
            with delete_col:
                # Individual deletion with prompt key
                if st.button("🗑️ Delete Record", key=f"del_btn_{item['id']}", type="secondary", use_container_width=True):
                    delete_history_record(item["id"])
                    st.success(f"Record #{item['id']} deleted successfully!")
                    st.rerun()

else:
    # History is empty
    st.markdown(
        """
        <div class="glass-card" style="text-align: center; padding: 40px; margin-top: 20px;">
            <h3 style="color: #FFFFFF; font-size: 20px;">No Campaign Archives Found</h3>
            <p style="color: #94A3B8; font-size: 14px; max-width: 500px; margin: 10px auto;">
                Make sure you have generated copies or check if you cleared the filter settings above.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
