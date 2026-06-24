import streamlit as st
import plotly.express as px
import pandas as pd
from core.database import get_dashboard_stats, get_history

# Heading banner
st.markdown('<h1 class="gradient-text" style="font-size:38px;">Performance Dashboard</h1>', unsafe_allow_html=True)
st.markdown('<p style="color:#94A3B8; font-size:16px;">Monitor your content generation statistics and copywriting efficiency.</p>', unsafe_allow_html=True)

# Fetch stats from db
stats = get_dashboard_stats()
total_gen = stats["total_generations"]

if total_gen == 0:
    # Empty State UI
    st.markdown(
        """
        <div class="glass-card" style="text-align: center; padding: 40px; margin-top: 20px;">
            <h2 style="color: #FFFFFF; font-size: 24px;">Welcome to CopyWriter AI!</h2>
            <p style="color: #94A3B8; font-size: 16px; max-width: 600px; margin: 15px auto;">
                You haven't generated any marketing copy yet. Head over to the Copy Generator page to start creating high-converting, platform-optimized copies.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Large CTA Button
    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        if st.button("🚀 Write First Copy", use_container_width=True):
            st.switch_page("pages/generator.py")
            
else:
    # 1. Summary Metrics
    st.markdown("### Campaign Metrics Summary")
    
    m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)
    
    with m_col1:
        st.markdown(
            f"""
            <div class="glass-card" style="text-align: center; padding: 15px;">
                <div style="font-size: 14px; color: #94A3B8; margin-bottom: 5px;">Total Assets</div>
                <div style="font-size: 32px; font-weight: 700; color: #7C3AED;">{total_gen}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with m_col2:
        st.markdown(
            f"""
            <div class="glass-card" style="text-align: center; padding: 15px;">
                <div style="font-size: 14px; color: #94A3B8; margin-bottom: 5px;">Readability Avg</div>
                <div style="font-size: 32px; font-weight: 700; color: #10B981;">{stats['avg_readability']}%</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with m_col3:
        st.markdown(
            f"""
            <div class="glass-card" style="text-align: center; padding: 15px;">
                <div style="font-size: 14px; color: #94A3B8; margin-bottom: 5px;">Engagement Avg</div>
                <div style="font-size: 32px; font-weight: 700; color: #3B82F6;">{stats['avg_engagement']}%</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with m_col4:
        st.markdown(
            f"""
            <div class="glass-card" style="text-align: center; padding: 15px;">
                <div style="font-size: 14px; color: #94A3B8; margin-bottom: 5px;">Persuasion Avg</div>
                <div style="font-size: 32px; font-weight: 700; color: #F59E0B;">{stats['avg_persuasiveness']}%</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with m_col5:
        st.markdown(
            f"""
            <div class="glass-card" style="text-align: center; padding: 15px;">
                <div style="font-size: 14px; color: #94A3B8; margin-bottom: 5px;">Brand Alignment</div>
                <div style="font-size: 32px; font-weight: 700; color: #EC4899;">{stats['avg_brand_consistency']}%</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    st.markdown("---")
    
    # 2. Charts & Analytics
    st.markdown("### Distribution & Trends")
    c_col1, c_col2 = st.columns(2)
    
    with c_col1:
        # Platform Distribution
        plat_data = stats["platforms_distribution"]
        df_plat = pd.DataFrame(list(plat_data.items()), columns=["Platform", "Generations"])
        fig_plat = px.pie(
            df_plat, 
            values="Generations", 
            names="Platform", 
            title="Generations by Platform",
            hole=0.4,
            color_discrete_sequence=px.colors.sequential.Purples_r
        )
        fig_plat.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#E2E8F0',
            title_font_family='Outfit',
            title_font_size=16
        )
        st.plotly_chart(fig_plat, use_container_width=True)
        
    with c_col2:
        # Tone Distribution
        tone_data = stats["tones_distribution"]
        df_tone = pd.DataFrame(list(tone_data.items()), columns=["Tone", "Generations"])
        fig_tone = px.bar(
            df_tone, 
            x="Generations", 
            y="Tone", 
            orientation="h",
            title="Generations by Tone",
            color="Generations",
            color_continuous_scale="Purples"
        )
        fig_tone.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#E2E8F0',
            title_font_family='Outfit',
            title_font_size=16,
            coloraxis_showscale=False
        )
        st.plotly_chart(fig_tone, use_container_width=True)
        
    # Activity over time
    activity_data = stats["activity_over_time"]
    if activity_data:
        st.markdown("### Generation Activity Trend")
        df_act = pd.DataFrame(activity_data)
        df_act["date"] = pd.to_datetime(df_act["date"])
        fig_act = px.line(
            df_act, 
            x="date", 
            y="count", 
            title="Generations per Day",
            markers=True,
            line_shape="linear"
        )
        fig_act.update_traces(line_color="#7C3AED", marker=dict(size=8, color="#A855F7"))
        fig_act.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#E2E8F0',
            xaxis_title="Date",
            yaxis_title="Generations Count",
            title_font_family='Outfit',
            title_font_size=16
        )
        st.plotly_chart(fig_act, use_container_width=True)
        
    st.markdown("---")
    
    # 3. Recent Generations List & Quick Actions
    col_rec, col_qa = st.columns([3, 1])
    
    with col_rec:
        st.markdown("### Recent Generations")
        recent = get_history(limit=3)
        for item in recent:
            st.markdown(
                f"""
                <div class="glass-card" style="padding: 15px; margin-bottom: 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <span style="font-weight: 600; color: #FFFFFF; font-size: 16px;">{item['product_name']}</span>
                        <span style="color: #6B7280; font-size: 12px;">{item['timestamp'].split('.')[0]}</span>
                    </div>
                    <div style="margin-bottom: 6px;">
                        <span class="score-badge score-high">{item['platform']}</span>
                        <span class="score-badge score-medium">{item['tone']}</span>
                    </div>
                    <p style="color: #94A3B8; font-size: 13px; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-top: 5px;">
                        {item['generated_main']}
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
    with col_qa:
        st.markdown("### Quick Actions")
        st.markdown('<div class="glass-card" style="padding: 20px;">', unsafe_allow_html=True)
        
        if st.button("✍️ New Copy Campaign", use_container_width=True):
            st.switch_page("pages/generator.py")
            
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        
        if st.button("🔄 Tone Transformer", use_container_width=True):
            st.switch_page("pages/rewriter.py")
            
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        
        if st.button("📜 History Hub", use_container_width=True):
            st.switch_page("pages/history.py")
            
        st.markdown('</div>', unsafe_allow_html=True)
