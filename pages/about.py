import streamlit as st

# Header
st.markdown('<h1 class="gradient-text" style="font-size:38px;">About CopyWriter AI</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#94A3B8; font-size:16px;">SaaS-grade copywriting suite driven by NVIDIA NIM technology.</p>', unsafe_allow_html=True)

col_info, col_tech = st.columns(2, gap="large")

with col_info:
    st.markdown('<div class="glass-card" style="height: 100%;">', unsafe_allow_html=True)
    st.markdown('<h3 style="color:#FFFFFF; margin-top:0px;">Platform Capabilities</h3>', unsafe_allow_html=True)
    
    st.markdown(
        """
        <p style="color: #94A3B8; font-size: 14px; line-height: 1.6;">
            <b>CopyWriter AI</b> is designed for high-velocity marketing teams. It integrates deep copywriting templates with 
            NVIDIA's ultra-low-latency Inference Microservices (NIM) to deliver multi-platform creative copy instantly.
        </p>
        <h4 style="color:#FFFFFF;">Key Features:</h4>
        <ul style="color:#94A3B8; font-size:13px; line-height:1.6; padding-left:15px;">
            <li><b>Multi-Output Campaigns</b>: Generate primary copy, alternative styles, short versions, SEO tags, and CTAs in one click.</li>
            <li><b>Quality Analytics</b>: Real-time scoring of readability, persuasiveness, engagement, and brand consistency.</li>
            <li><b>Tone Transformer</b>: Paste existing copies and adapt their style to Luxury, Professional, Humorous, and Startup styles.</li>
            <li><b>Export Pipelines</b>: Download custom-formatted Word Documents (.docx), PDF Portfolios, or Plain Text (.txt) reports.</li>
            <li><b>Campaign Archives</b>: Persistent history SQLite storage for keeping track of all successful generations.</li>
        </ul>
        """,
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

with col_tech:
    st.markdown('<div class="glass-card" style="height: 100%;">', unsafe_allow_html=True)
    st.markdown('<h3 style="color:#FFFFFF; margin-top:0px;">Technology Stack</h3>', unsafe_allow_html=True)
    
    st.markdown(
        """
        <p style="color: #94A3B8; font-size: 14px; line-height: 1.6;">
            Our modular codebase follows professional coding and design standards:
        </p>
        <div style="margin-top: 15px;">
            <div style="background: rgba(124, 58, 237, 0.1); border: 1px solid rgba(124, 58, 237, 0.3); border-radius: 8px; padding: 10px 15px; margin-bottom: 10px;">
                <span style="font-weight: 600; color: #FFFFFF; font-size: 14px;">⚡ Frontend Dashboard</span>
                <p style="color: #94A3B8; font-size: 12px; margin: 5px 0 0 0;">Streamlit with programmatic st.navigation and custom Glassmorphic styling.</p>
            </div>
            <div style="background: rgba(59, 130, 246, 0.1); border: 1px solid rgba(59, 130, 246, 0.3); border-radius: 8px; padding: 10px 15px; margin-bottom: 10px;">
                <span style="font-weight: 600; color: #FFFFFF; font-size: 14px;">🧠 Large Language Models</span>
                <p style="color: #94A3B8; font-size: 12px; margin: 5px 0 0 0;">NVIDIA NIM API endpoints running Llama-3.3-70B, Llama-3.1-405B, and Mixtral models.</p>
            </div>
            <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.3); border-radius: 8px; padding: 10px 15px; margin-bottom: 10px;">
                <span style="font-weight: 600; color: #FFFFFF; font-size: 14px;">🛠️ Prompt Orchestration</span>
                <p style="color: #94A3B8; font-size: 12px; margin: 5px 0 0 0;">LangChain core structures and JSON parsing output chains.</p>
            </div>
            <div style="background: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.3); border-radius: 8px; padding: 10px 15px;">
                <span style="font-weight: 600; color: #FFFFFF; font-size: 14px;">📦 Storage & Document Exporters</span>
                <p style="color: #94A3B8; font-size: 12px; margin: 5px 0 0 0;">SQLite local database, ReportLab PDF rendering, and python-docx writer.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)
