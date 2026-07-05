import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Data Center EDA", page_icon="🏭",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .stApp { background-color: #f5f7fa; color: #1a1a2e; }
    [data-testid="stSidebar"] { background-color: #eef1f8; border-right: 1px solid #dde2ef; }
    [data-testid="stSidebar"] * { color: #2c3060 !important; }
    .kpi-card {
        background: #ffffff; border: 1px solid #dde2ef;
        border-top: 4px solid #5b6af0; border-radius: 12px;
        padding: 16px 18px; text-align: center;
        box-shadow: 0 2px 10px rgba(91,106,240,0.08);
    }
    .kpi-value { font-size: 1.7rem; font-weight: 800; color: #5b6af0; margin: 0; }
    .kpi-label { font-size: 0.72rem; color: #6b7280; margin-top: 4px;
                 letter-spacing: 0.5px; text-transform: uppercase; }
    .section-header {
        font-size: 1.2rem; font-weight: 700; color: #2c3060;
        border-left: 4px solid #5b6af0; padding-left: 10px;
        margin: 22px 0 14px 0;
    }
    .stTabs [data-baseweb="tab"] { color: #6b7280; font-weight: 500; }
    .stTabs [data-baseweb="tab"][aria-selected="true"] { color: #5b6af0; font-weight: 700; }
    h1, h2, h3 { color: #2c3060; }
</style>
""", unsafe_allow_html=True)

COLORS = ['#5b6af0','#f0834a','#2ecc71','#e74c3c','#9b59b6','#1abc9c','#f39c12']
FTYPE_PALETTE = {'Enterprise/Standard':'#5b6af0','Colocation':'#f0834a','Hyperscale/AI':'#2ecc71'}
COOL_PALETTE  = {'Air Cooled':'#5b6af0','Evaporative':'#f0834a','Liquid Cooled':'#2ecc71'}
STRESS_PALETTE= {'Low':'#2ecc71','Medium':'#f39c12','High':'#e74c3c'}
PT = 'plotly_white'

@st.cache_data
def load_data():
    return pd.read_csv('data_center_hybrid.csv')

df = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏭 Data Center EDA")
    st.markdown("**Global Hybrid Analysis**")
    st.markdown("---")
    st.markdown("### 🔎 Filters")
    year_filter = st.multiselect("Year", sorted(df['Year'].unique().tolist()),
                                 default=sorted(df['Year'].unique().tolist()))
    ftype_filter = st.multiselect("Facility Type", df['Facility_Type'].unique().tolist(),
                                  default=df['Facility_Type'].unique().tolist())
    cool_filter = st.multiselect("Cooling System", df['Cooling_System_Type'].unique().tolist(),
                                 default=df['Cooling_System_Type'].unique().tolist())
    stress_filter = st.multiselect("Water Stress Tier",
                                   df['Surrounding_Water_Stress_Tier'].unique().tolist(),
                                   default=df['Surrounding_Water_Stress_Tier'].unique().tolist())
    top_n = st.slider("Top N Countries", 5, 20, 10)
    st.markdown("---")
    st.markdown("**📊 Dataset:** Data Center Hybrid")
    st.markdown(f"**🗃️ Records:** {len(df):,}")
    st.markdown("**🏭 Facilities:** 18,110 | **Years:** 2019–2025")

fdf = df[
    df['Year'].isin(year_filter) &
    df['Facility_Type'].isin(ftype_filter) &
    df['Cooling_System_Type'].isin(cool_filter) &
    df['Surrounding_Water_Stress_Tier'].isin(stress_filter)
]
if fdf.empty:
    st.warning("⚠️ No data for selected filters. Please adjust.")
    st.stop()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("<h1 style='color:#5b6af0;'>🏭 Global Data Center — EDA Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='color:#6b7280;'>Analyzing 18,110 global data centers across 2019–2025 — energy efficiency (PUE), water usage (WUE), cooling systems, and sustainability trends.</p>", unsafe_allow_html=True)
st.markdown("---")

# ── KPIs ──────────────────────────────────────────────────────────────────────
k1,k2,k3,k4,k5,k6 = st.columns(6)
kpis = [
    (f"{fdf['Facility_ID'].nunique():,}", "Unique Facilities"),
    (f"{fdf['PUE'].mean():.3f}", "Avg PUE"),
    (f"{fdf['WUE_L_per_kWh'].mean():.3f}", "Avg WUE (L/kWh)"),
    (f"{fdf['Daily_Electricity_Usage_MWh'].mean():.1f}", "Avg MWh/Day"),
    (f"{fdf['Country'].nunique()}", "Countries"),
    (f"{fdf['Daily_Water_Usage_Gallons'].mean():,.0f}", "Avg Water (Gal/Day)"),
]
for col,(val,label) in zip([k1,k2,k3,k4,k5,k6],kpis):
    with col:
        st.markdown(f"""<div class='kpi-card'>
            <p class='kpi-value'>{val}</p>
            <p class='kpi-label'>{label}</p>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

tab1,tab2,tab3,tab4,tab5 = st.tabs([
    "🏭 Facility Overview",
    "⚡ PUE Efficiency",
    "💧 Water & Cooling",
    "🌍 Geographic Analysis",
    "🔗 Correlations"
])

# ── Tab 1: Facility Overview ──────────────────────────────────────────────────
with tab1:
    st.markdown("<div class='section-header'>Facility Type Distribution</div>", unsafe_allow_html=True)
    ft = fdf['Facility_Type'].value_counts().reset_index()
    ft.columns = ['Facility Type','Count']
    col1,col2 = st.columns(2)
    with col1:
        fig = go.Figure(go.Pie(
            labels=ft['Facility Type'], values=ft['Count'],
            marker_colors=[FTYPE_PALETTE[f] for f in ft['Facility Type']],
            hole=0.42, textinfo='label+percent+value'
        ))
        fig.update_layout(title='Facility Type Share', template=PT,
                          height=380, paper_bgcolor='#ffffff')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        avg_elec = fdf.groupby('Facility_Type')['Daily_Electricity_Usage_MWh'].mean().reset_index()
        avg_elec.columns = ['Facility Type','Avg MWh/Day']
        fig = px.bar(avg_elec, x='Facility Type', y='Avg MWh/Day', color='Facility Type',
                     color_discrete_map=FTYPE_PALETTE, text='Avg MWh/Day',
                     title='Avg Daily Electricity by Facility Type', template=PT)
        fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
        fig.update_layout(height=380, showlegend=False,
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Electricity Usage Trend by Facility Type</div>", unsafe_allow_html=True)
    elec_trend = fdf.groupby(['Year','Facility_Type'])['Daily_Electricity_Usage_MWh'].mean().reset_index()
    fig = px.line(elec_trend, x='Year', y='Daily_Electricity_Usage_MWh',
                  color='Facility_Type', color_discrete_map=FTYPE_PALETTE,
                  markers=True, title='Avg Daily Electricity Usage Trend (2019–2025)',
                  labels={'Daily_Electricity_Usage_MWh':'Avg MWh/Day','Facility_Type':'Facility Type'},
                  template=PT)
    fig.update_layout(height=400, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Capacity Distribution</div>", unsafe_allow_html=True)
    fig = px.histogram(fdf, x='Estimated_Capacity_MW', color='Facility_Type',
                       barmode='overlay', color_discrete_map=FTYPE_PALETTE,
                       nbins=40, opacity=0.7, title='Estimated Capacity (MW) Distribution',
                       template=PT)
    fig.update_layout(height=380, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 2: PUE ────────────────────────────────────────────────────────────────
with tab2:
    st.markdown("<div class='section-header'>Global PUE Trend (2019–2025)</div>", unsafe_allow_html=True)
    pue_year = fdf.groupby('Year')['PUE'].mean().reset_index()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=pue_year['Year'], y=pue_year['PUE'],
        mode='lines+markers+text', name='Avg PUE',
        line=dict(color='#5b6af0', width=3),
        marker=dict(size=10),
        text=[f"{v:.3f}" for v in pue_year['PUE']],
        textposition='top center',
        fill='tozeroy', fillcolor='rgba(91,106,240,0.1)'
    ))
    fig.update_layout(title='Global Average PUE Trend', template=PT,
                      height=400, yaxis_title='Avg PUE', xaxis_title='Year',
                      paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>PUE by Facility Type</div>", unsafe_allow_html=True)
    col1,col2 = st.columns(2)
    with col1:
        pue_ftype = fdf.groupby(['Year','Facility_Type'])['PUE'].mean().reset_index()
        fig = px.line(pue_ftype, x='Year', y='PUE', color='Facility_Type',
                      color_discrete_map=FTYPE_PALETTE, markers=True,
                      title='PUE Trend by Facility Type', template=PT)
        fig.update_layout(height=380, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.box(fdf, x='Facility_Type', y='PUE', color='Facility_Type',
                     color_discrete_map=FTYPE_PALETTE,
                     title='PUE Distribution by Facility Type', template=PT)
        fig.update_layout(height=380, showlegend=False,
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>PUE by Cooling System</div>", unsafe_allow_html=True)
    pue_cool = fdf.groupby(['Year','Cooling_System_Type'])['PUE'].mean().reset_index()
    fig = px.line(pue_cool, x='Year', y='PUE', color='Cooling_System_Type',
                  color_discrete_map=COOL_PALETTE, markers=True,
                  title='PUE Trend by Cooling System', template=PT)
    fig.update_layout(height=380, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 3: Water & Cooling ────────────────────────────────────────────────────
with tab3:
    st.markdown("<div class='section-header'>WUE by Cooling System Type</div>", unsafe_allow_html=True)
    col1,col2 = st.columns(2)
    with col1:
        wue_cool = fdf.groupby('Cooling_System_Type')['WUE_L_per_kWh'].mean().reset_index()
        wue_cool.columns = ['Cooling System','Avg WUE']
        fig = px.bar(wue_cool, x='Cooling System', y='Avg WUE', color='Cooling System',
                     color_discrete_map=COOL_PALETTE, text='Avg WUE',
                     title='Avg WUE by Cooling System', template=PT)
        fig.update_traces(texttemplate='%{text:.3f}', textposition='outside')
        fig.update_layout(height=380, showlegend=False,
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        cool_counts = fdf['Cooling_System_Type'].value_counts().reset_index()
        cool_counts.columns = ['Cooling System','Count']
        fig = go.Figure(go.Pie(
            labels=cool_counts['Cooling System'], values=cool_counts['Count'],
            marker_colors=[COOL_PALETTE[c] for c in cool_counts['Cooling System']],
            hole=0.42, textinfo='label+percent'
        ))
        fig.update_layout(title='Cooling System Distribution', template=PT,
                          height=380, paper_bgcolor='#ffffff')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Water Stress Tier Analysis</div>", unsafe_allow_html=True)
    col1,col2 = st.columns(2)
    with col1:
        stress_c = fdf['Surrounding_Water_Stress_Tier'].value_counts().reset_index()
        stress_c.columns = ['Tier','Count']
        fig = px.bar(stress_c, x='Tier', y='Count', color='Tier',
                     color_discrete_map=STRESS_PALETTE, text='Count',
                     title='Data Centers by Water Stress Tier', template=PT)
        fig.update_traces(textposition='outside')
        fig.update_layout(height=380, showlegend=False,
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        water_stress = fdf.groupby('Surrounding_Water_Stress_Tier')['Daily_Water_Usage_Gallons'].mean().reset_index()
        water_stress.columns = ['Stress Tier','Avg Gallons/Day']
        fig = px.bar(water_stress, x='Stress Tier', y='Avg Gallons/Day', color='Stress Tier',
                     color_discrete_map=STRESS_PALETTE, text='Avg Gallons/Day',
                     title='Avg Daily Water Usage by Stress Tier', template=PT)
        fig.update_traces(texttemplate='%{text:,.0f}', textposition='outside')
        fig.update_layout(height=380, showlegend=False,
                          paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>WUE Trend by Cooling System (2019–2025)</div>", unsafe_allow_html=True)
    wue_trend = fdf.groupby(['Year','Cooling_System_Type'])['WUE_L_per_kWh'].mean().reset_index()
    fig = px.line(wue_trend, x='Year', y='WUE_L_per_kWh', color='Cooling_System_Type',
                  color_discrete_map=COOL_PALETTE, markers=True,
                  title='WUE Trend by Cooling System Type', template=PT,
                  labels={'WUE_L_per_kWh':'WUE (L/kWh)','Cooling_System_Type':'Cooling System'})
    fig.update_layout(height=400, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 4: Geographic ─────────────────────────────────────────────────────────
with tab4:
    st.markdown("<div class='section-header'>Top Countries by Data Center Facilities</div>", unsafe_allow_html=True)
    unique_fac = fdf.drop_duplicates('Facility_ID')
    country_c = unique_fac[unique_fac['Country']!='Unknown']['Country'].value_counts().head(top_n).reset_index()
    country_c.columns = ['Country','Facilities']
    fig = px.bar(country_c, x='Facilities', y='Country', orientation='h',
                 color='Facilities', color_continuous_scale='Blues',
                 text='Facilities', title=f'Top {top_n} Countries by Facilities', template=PT)
    fig.update_traces(textposition='outside')
    fig.update_layout(height=max(420,top_n*45), title_font_size=16,
                      yaxis={'categoryorder':'total ascending'},
                      paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Avg PUE by Top Countries</div>", unsafe_allow_html=True)
    top_countries = country_c['Country'].tolist()
    pue_country = fdf[fdf['Country'].isin(top_countries)].groupby('Country')['PUE'].mean().sort_values().reset_index()
    fig = px.bar(pue_country, x='PUE', y='Country', orientation='h',
                 color='PUE', color_continuous_scale='RdYlGn_r',
                 text='PUE', title='Avg PUE by Country (lower = more efficient)',
                 template=PT)
    fig.update_traces(texttemplate='%{text:.3f}', textposition='outside')
    fig.update_layout(height=max(380,len(pue_country)*40),
                      yaxis={'categoryorder':'total ascending'},
                      paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Facility Type by Top Countries</div>", unsafe_allow_html=True)
    ftype_country = fdf[fdf['Country'].isin(top_countries[:8])].groupby(
        ['Country','Facility_Type']).size().reset_index(name='Count')
    fig = px.bar(ftype_country, x='Country', y='Count', color='Facility_Type',
                 barmode='stack', color_discrete_map=FTYPE_PALETTE,
                 title='Facility Type Breakdown by Country', template=PT)
    fig.update_layout(height=420, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
    st.plotly_chart(fig, use_container_width=True)

# ── Tab 5: Correlations ───────────────────────────────────────────────────────
with tab5:
    st.markdown("<div class='section-header'>Feature Correlation Heatmap</div>", unsafe_allow_html=True)
    num_cols = ['Estimated_Capacity_MW','PUE','WUE_L_per_kWh',
                'Daily_Electricity_Usage_MWh','Daily_Water_Usage_Gallons']
    corr = fdf[num_cols].corr().round(3)
    fig = px.imshow(corr, text_auto=True, color_continuous_scale='RdBu_r',
                    zmin=-1, zmax=1, title='Correlation Heatmap', template=PT)
    fig.update_layout(height=480, paper_bgcolor='#ffffff')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div class='section-header'>Key Relationships</div>", unsafe_allow_html=True)
    col1,col2 = st.columns(2)
    with col1:
        sample = fdf.sample(min(3000,len(fdf)), random_state=42)
        fig = px.scatter(sample, x='Estimated_Capacity_MW', y='Daily_Electricity_Usage_MWh',
                         color='Facility_Type', color_discrete_map=FTYPE_PALETTE,
                         opacity=0.5, title='Capacity vs Daily Electricity', template=PT)
        fig.update_layout(height=380, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.scatter(sample, x='PUE', y='WUE_L_per_kWh',
                         color='Cooling_System_Type', color_discrete_map=COOL_PALETTE,
                         opacity=0.5, title='PUE vs WUE by Cooling System', template=PT)
        fig.update_layout(height=380, paper_bgcolor='#ffffff', plot_bgcolor='#f9fafb')
        st.plotly_chart(fig, use_container_width=True)

st.markdown("---")
st.markdown("<p style='text-align:center; color:#9ca3af; font-size:0.8rem;'>"
            "Built with ❤️ using Streamlit & Plotly | Global Data Center EDA | Portfolio Project"
            "</p>", unsafe_allow_html=True)
