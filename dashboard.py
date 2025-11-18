"""
SAFE Intelligence Analytics Dashboard
Interactive visualizations of harm patterns and intelligence data
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import psycopg2
from datetime import datetime

# Page config
st.set_page_config(
    page_title="SAFE Intelligence Analytics",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database connection
@st.cache_resource
def get_database_connection():
    """Connect to PostgreSQL database"""
    return psycopg2.connect(
        dbname='safe_platform',
        user='safe_user',
        password='SafeP@ssw0rd2024',
        host='localhost',
        port=5432
    )

@st.cache_data(ttl=600)
def load_data(query):
    """Load data from database with caching"""
    conn = get_database_connection()
    df = pd.read_sql_query(query, conn)
    return df

# Load all data
@st.cache_data(ttl=600)
def load_all_analytics():
    """Load all analytics data"""
    conn = get_database_connection()

    # Pattern prevalence
    pattern_prevalence = pd.read_sql_query("""
        SELECT
            hp.name as pattern_name,
            hp.lethality_multiplier,
            COUNT(DISTINCT ipd.intelligence_item_id) as case_count,
            ROUND(COUNT(DISTINCT ipd.intelligence_item_id) * 100.0 /
                  (SELECT COUNT(*) FROM intelligence_items), 1) as prevalence_pct
        FROM harm_patterns hp
        LEFT JOIN intelligence_pattern_detections ipd ON hp.id = ipd.pattern_id
        GROUP BY hp.id, hp.name, hp.lethality_multiplier
        ORDER BY case_count DESC
    """, conn)

    # Risk distribution
    risk_distribution = pd.read_sql_query("""
        SELECT
            ra.risk_level,
            COUNT(*) as count
        FROM risk_assessments ra
        GROUP BY ra.risk_level
        ORDER BY
            CASE ra.risk_level
                WHEN 'CRITICAL' THEN 1
                WHEN 'HIGH' THEN 2
                WHEN 'MEDIUM' THEN 3
                WHEN 'LOW' THEN 4
            END
    """, conn)

    # Temporal trends
    temporal_trends = pd.read_sql_query("""
        SELECT
            EXTRACT(YEAR FROM published_date) as year,
            COUNT(*) as case_count
        FROM intelligence_items
        WHERE published_date IS NOT NULL
        GROUP BY EXTRACT(YEAR FROM published_date)
        ORDER BY year
    """, conn)

    # Jurisdictional comparison
    jurisdictional = pd.read_sql_query("""
        SELECT
            COALESCE(jurisdiction, 'Unknown') as jurisdiction,
            COUNT(*) as case_count
        FROM intelligence_items
        GROUP BY jurisdiction
        ORDER BY case_count DESC
    """, conn)

    # Relationship context
    relationship_context = pd.read_sql_query("""
        SELECT
            relationship_context,
            COUNT(*) as count
        FROM intelligence_items
        WHERE relationship_context IS NOT NULL
        GROUP BY relationship_context
        ORDER BY count DESC
    """, conn)

    # Tech abuse patterns
    tech_patterns = pd.read_sql_query("""
        SELECT
            hp.name as pattern_name,
            COUNT(DISTINCT ipd.intelligence_item_id) as case_count,
            ROUND(COUNT(DISTINCT ipd.intelligence_item_id) * 100.0 /
                  (SELECT COUNT(*) FROM intelligence_items), 1) as prevalence_pct
        FROM harm_patterns hp
        LEFT JOIN intelligence_pattern_detections ipd ON hp.id = ipd.pattern_id
        WHERE hp.name ILIKE '%tech%'
           OR hp.name ILIKE '%gps%'
           OR hp.name ILIKE '%digital%'
           OR hp.name ILIKE '%stalkerware%'
           OR hp.name ILIKE '%smart home%'
           OR hp.name ILIKE '%account%'
        GROUP BY hp.id, hp.name
        ORDER BY case_count DESC
    """, conn)

    # Lethality patterns (high multipliers)
    lethality_patterns = pd.read_sql_query("""
        SELECT
            hp.name as pattern_name,
            hp.lethality_multiplier,
            COUNT(DISTINCT ipd.intelligence_item_id) as case_count,
            ROUND(COUNT(DISTINCT ipd.intelligence_item_id) * 100.0 /
                  (SELECT COUNT(*) FROM intelligence_items), 1) as prevalence_pct
        FROM harm_patterns hp
        LEFT JOIN intelligence_pattern_detections ipd ON hp.id = ipd.pattern_id
        WHERE hp.lethality_multiplier >= 2.0
        GROUP BY hp.id, hp.name, hp.lethality_multiplier
        ORDER BY hp.lethality_multiplier DESC, case_count DESC
    """, conn)

    # Overall statistics
    stats = pd.read_sql_query("""
        SELECT
            (SELECT COUNT(*) FROM harm_patterns) as pattern_count,
            (SELECT COUNT(*) FROM intelligence_items) as intelligence_count,
            (SELECT COUNT(*) FROM intelligence_pattern_detections) as detection_count,
            (SELECT COUNT(*) FROM risk_assessments WHERE risk_level = 'CRITICAL') as critical_count
    """, conn)

    conn.close()

    return {
        'pattern_prevalence': pattern_prevalence,
        'risk_distribution': risk_distribution,
        'temporal_trends': temporal_trends,
        'jurisdictional': jurisdictional,
        'relationship_context': relationship_context,
        'tech_patterns': tech_patterns,
        'lethality_patterns': lethality_patterns,
        'stats': stats
    }

# Main dashboard
def main():
    # Header
    st.title("🛡️ SAFE Intelligence Analytics Dashboard")
    st.markdown("**Real-time analysis of Australian harm pattern intelligence**")
    st.markdown("---")

    # Load data
    with st.spinner("Loading intelligence data..."):
        data = load_all_analytics()

    # Top-level metrics
    stats = data['stats'].iloc[0]
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Harm Patterns", f"{int(stats['pattern_count'])}")
    with col2:
        st.metric("Intelligence Items", f"{int(stats['intelligence_count'])}")
    with col3:
        st.metric("Pattern Detections", f"{int(stats['detection_count']):,}")
    with col4:
        critical_pct = (stats['critical_count'] / stats['intelligence_count'] * 100)
        st.metric("CRITICAL Risk Cases", f"{int(stats['critical_count'])} ({critical_pct:.0f}%)")

    st.markdown("---")

    # Sidebar navigation
    st.sidebar.title("Analytics Sections")
    section = st.sidebar.radio(
        "Select Analysis",
        ["Overview", "Pattern Prevalence", "Lethality Analysis", "Tech-Facilitated Abuse",
         "Risk Distribution", "Temporal Trends", "Jurisdictional Analysis"]
    )

    # Section: Overview
    if section == "Overview":
        st.header("📊 Intelligence Overview")

        col1, col2 = st.columns(2)

        with col1:
            # Top 10 patterns
            st.subheader("Top 10 Most Prevalent Patterns")
            top_patterns = data['pattern_prevalence'].head(10)

            fig = px.bar(
                top_patterns,
                x='prevalence_pct',
                y='pattern_name',
                orientation='h',
                text='case_count',
                labels={'prevalence_pct': 'Prevalence (%)', 'pattern_name': 'Pattern'},
                color='prevalence_pct',
                color_continuous_scale='Reds'
            )
            fig.update_traces(texttemplate='%{text} cases', textposition='outside')
            fig.update_layout(height=500, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Risk distribution pie
            st.subheader("Risk Level Distribution")
            fig = px.pie(
                data['risk_distribution'],
                values='count',
                names='risk_level',
                color='risk_level',
                color_discrete_map={
                    'CRITICAL': '#DC2626',
                    'HIGH': '#F59E0B',
                    'MEDIUM': '#FBBF24',
                    'LOW': '#10B981'
                }
            )
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)

        # Relationship context
        st.subheader("Relationship Context Distribution")
        fig = px.bar(
            data['relationship_context'],
            x='relationship_context',
            y='count',
            labels={'relationship_context': 'Relationship Context', 'count': 'Cases'},
            color='count',
            color_continuous_scale='Blues'
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    # Section: Pattern Prevalence
    elif section == "Pattern Prevalence":
        st.header("📈 Pattern Prevalence Analysis")
        st.markdown("**Frequency of harm patterns across all intelligence items**")

        # Full pattern table
        st.subheader("All Patterns by Prevalence")
        pattern_df = data['pattern_prevalence'][['pattern_name', 'case_count', 'prevalence_pct', 'lethality_multiplier']]
        pattern_df.columns = ['Pattern', 'Cases', 'Prevalence (%)', 'Lethality Multiplier']
        st.dataframe(
            pattern_df.style.background_gradient(subset=['Cases'], cmap='Reds'),
            use_container_width=True,
            height=600
        )

        # Bubble chart
        st.subheader("Pattern Prevalence vs Lethality")
        fig = px.scatter(
            data['pattern_prevalence'],
            x='prevalence_pct',
            y='lethality_multiplier',
            size='case_count',
            hover_name='pattern_name',
            labels={
                'prevalence_pct': 'Prevalence (%)',
                'lethality_multiplier': 'Lethality Multiplier',
                'case_count': 'Cases'
            },
            color='lethality_multiplier',
            color_continuous_scale='RdYlBu_r',
            size_max=60
        )
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)

    # Section: Lethality Analysis
    elif section == "Lethality Analysis":
        st.header("⚠️ Lethality Indicator Analysis")
        st.markdown("**High-risk patterns with lethality multipliers ≥ 2.0x**")

        lethality_df = data['lethality_patterns']

        # Warning callout
        critical_patterns = lethality_df[lethality_df['lethality_multiplier'] >= 4.0]
        if not critical_patterns.empty:
            st.error(f"🚨 **{len(critical_patterns)} CRITICAL lethality indicators detected** (≥4.0x multiplier)")
            for _, row in critical_patterns.iterrows():
                st.markdown(f"- **{row['pattern_name']}**: {row['lethality_multiplier']}x multiplier, {int(row['case_count'])} cases ({row['prevalence_pct']}%)")

        st.markdown("---")

        # Lethality multiplier chart
        fig = px.bar(
            lethality_df,
            x='lethality_multiplier',
            y='pattern_name',
            orientation='h',
            text='case_count',
            labels={
                'lethality_multiplier': 'Lethality Multiplier',
                'pattern_name': 'Pattern',
                'case_count': 'Cases'
            },
            color='lethality_multiplier',
            color_continuous_scale='Reds'
        )
        fig.update_traces(texttemplate='%{text} cases', textposition='outside')
        fig.update_layout(height=600)
        fig.add_vline(x=4.0, line_dash="dash", line_color="red", annotation_text="Critical Threshold (4.0x)")
        st.plotly_chart(fig, use_container_width=True)

        # Detailed table
        st.subheader("Lethality Pattern Details")
        lethality_display = lethality_df[['pattern_name', 'lethality_multiplier', 'case_count', 'prevalence_pct']]
        lethality_display.columns = ['Pattern', 'Lethality Multiplier', 'Cases', 'Prevalence (%)']
        st.dataframe(
            lethality_display.style.background_gradient(subset=['Lethality Multiplier'], cmap='Reds'),
            use_container_width=True
        )

    # Section: Tech-Facilitated Abuse
    elif section == "Tech-Facilitated Abuse":
        st.header("💻 Tech-Facilitated Abuse Analysis")
        st.markdown("**Technology-enabled harm patterns**")

        tech_df = data['tech_patterns']

        if not tech_df.empty:
            # Summary metrics
            total_tech_cases = tech_df['case_count'].sum()
            avg_prevalence = tech_df['prevalence_pct'].mean()

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Tech Pattern Types", len(tech_df))
            with col2:
                st.metric("Avg Prevalence", f"{avg_prevalence:.1f}%")

            st.markdown("---")

            # Tech patterns chart
            fig = px.bar(
                tech_df,
                x='prevalence_pct',
                y='pattern_name',
                orientation='h',
                text='case_count',
                labels={
                    'prevalence_pct': 'Prevalence (%)',
                    'pattern_name': 'Technology Pattern',
                    'case_count': 'Cases'
                },
                color='prevalence_pct',
                color_continuous_scale='Purples'
            )
            fig.update_traces(texttemplate='%{text} cases', textposition='outside')
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)

            # Table
            st.subheader("Tech Pattern Details")
            tech_display = tech_df[['pattern_name', 'case_count', 'prevalence_pct']]
            tech_display.columns = ['Technology Pattern', 'Cases', 'Prevalence (%)']
            st.dataframe(tech_display, use_container_width=True)
        else:
            st.info("No technology-facilitated abuse patterns detected in current dataset.")

    # Section: Risk Distribution
    elif section == "Risk Distribution":
        st.header("🎯 Risk Assessment Distribution")
        st.markdown("**Risk levels across all intelligence items**")

        risk_df = data['risk_distribution']

        col1, col2 = st.columns(2)

        with col1:
            # Pie chart
            fig = px.pie(
                risk_df,
                values='count',
                names='risk_level',
                title='Risk Level Distribution',
                color='risk_level',
                color_discrete_map={
                    'CRITICAL': '#DC2626',
                    'HIGH': '#F59E0B',
                    'MEDIUM': '#FBBF24',
                    'LOW': '#10B981'
                },
                hole=0.4
            )
            fig.update_traces(textinfo='value+percent')
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Bar chart
            fig = px.bar(
                risk_df,
                x='risk_level',
                y='count',
                labels={'risk_level': 'Risk Level', 'count': 'Cases'},
                color='risk_level',
                color_discrete_map={
                    'CRITICAL': '#DC2626',
                    'HIGH': '#F59E0B',
                    'MEDIUM': '#FBBF24',
                    'LOW': '#10B981'
                },
                text='count'
            )
            fig.update_traces(textposition='outside')
            fig.update_layout(height=500, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

        # Statistics
        st.subheader("Risk Statistics")
        total_cases = risk_df['count'].sum()
        for _, row in risk_df.iterrows():
            pct = (row['count'] / total_cases * 100)
            st.metric(
                f"{row['risk_level']} Risk",
                f"{int(row['count'])} cases",
                f"{pct:.1f}% of total"
            )

    # Section: Temporal Trends
    elif section == "Temporal Trends":
        st.header("📅 Temporal Trend Analysis")
        st.markdown("**Intelligence items over time (2004-2025)**")

        temporal_df = data['temporal_trends']

        if not temporal_df.empty:
            # Line chart
            fig = px.line(
                temporal_df,
                x='year',
                y='case_count',
                markers=True,
                labels={'year': 'Year', 'case_count': 'Number of Cases'},
                title='Cases by Year'
            )
            fig.update_traces(line_color='#2563EB', line_width=3, marker_size=10)
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)

            # Statistics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Years", int(temporal_df['year'].nunique()))
            with col2:
                st.metric("Peak Year", f"{int(temporal_df.loc[temporal_df['case_count'].idxmax(), 'year'])}")
            with col3:
                st.metric("Peak Cases", int(temporal_df['case_count'].max()))

            # Table
            st.subheader("Year-by-Year Breakdown")
            temporal_display = temporal_df.copy()
            temporal_display.columns = ['Year', 'Cases']
            temporal_display['Year'] = temporal_display['Year'].astype(int)
            st.dataframe(temporal_display, use_container_width=True)
        else:
            st.info("No temporal data available.")

    # Section: Jurisdictional Analysis
    elif section == "Jurisdictional Analysis":
        st.header("🗺️ Jurisdictional Analysis")
        st.markdown("**Cross-jurisdictional intelligence comparison**")

        juris_df = data['jurisdictional']

        # Bar chart
        fig = px.bar(
            juris_df,
            x='jurisdiction',
            y='case_count',
            labels={'jurisdiction': 'Jurisdiction', 'case_count': 'Cases'},
            color='case_count',
            color_continuous_scale='Greens',
            text='case_count'
        )
        fig.update_traces(textposition='outside')
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)

        # Table
        st.subheader("Jurisdictional Breakdown")
        juris_display = juris_df.copy()
        juris_display.columns = ['Jurisdiction', 'Cases']
        total = juris_display['Cases'].sum()
        juris_display['Percentage'] = (juris_display['Cases'] / total * 100).round(1)
        st.dataframe(juris_display, use_container_width=True)

    # Footer
    st.markdown("---")
    st.markdown(f"**Last updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    st.markdown("**Data source:** SAFE Intelligence Platform | PostgreSQL Database")

if __name__ == "__main__":
    main()
