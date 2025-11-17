#!/usr/bin/env python3
"""
SAFE Intelligence Dashboard
Live visualization of Phase 4B analytics
"""

import streamlit as st
import json
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import networkx as nx
from pathlib import Path
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="SAFE Intelligence Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .alert-high {
        background-color: #ffe6e6;
        border-left: 4px solid #ff4b4b;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .alert-medium {
        background-color: #fff4e6;
        border-left: 4px solid #ffa500;
        padding: 1rem;
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Load analytics data
@st.cache_data(ttl=60)
def load_analytics_data():
    """Load all analytics JSON files"""
    base_path = Path(__file__).parent.parent

    data = {}

    try:
        with open(base_path / 'analytics' / 'trend_report.json') as f:
            data['trends'] = json.load(f)
    except FileNotFoundError:
        data['trends'] = None

    try:
        with open(base_path / 'analytics' / 'triangulation_report.json') as f:
            data['triangulation'] = json.load(f)
    except FileNotFoundError:
        data['triangulation'] = None

    try:
        with open(base_path / 'analytics' / 'cooccurrence_report.json') as f:
            data['cooccurrence'] = json.load(f)
    except FileNotFoundError:
        data['cooccurrence'] = None

    try:
        with open(base_path / 'analytics' / 'crime_scripts.json') as f:
            data['crime_scripts'] = json.load(f)
    except FileNotFoundError:
        data['crime_scripts'] = None

    try:
        with open(base_path / 'collections' / 'all_intelligence.json') as f:
            data['intelligence'] = json.load(f)
    except FileNotFoundError:
        data['intelligence'] = []

    return data

# Sidebar navigation
st.sidebar.markdown("# 🛡️ SAFE Dashboard")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    ["📊 Overview", "📈 Trend Detection", "✅ Pattern Validation",
     "🔗 Tactic Networks", "📜 Crime Scripts", "📄 Reports"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### System Status")

# Load data
data = load_analytics_data()

# Show data status in sidebar
if data['intelligence']:
    st.sidebar.success(f"✅ {len(data['intelligence'])} Intelligence Items")
else:
    st.sidebar.warning("⚠️ No intelligence data")

if data['trends']:
    st.sidebar.success("✅ Trend Analysis Active")
else:
    st.sidebar.error("❌ Trend Analysis Missing")

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# Main content based on selected page
if page == "📊 Overview":
    st.markdown('<div class="main-header">🛡️ SAFE Intelligence Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Real-Time Tech-Facilitated Harm Analytics</div>', unsafe_allow_html=True)

    # Top metrics
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric(
            label="Intelligence Items",
            value=len(data['intelligence']) if data['intelligence'] else 0,
            delta="Live"
        )

    with col2:
        emerging_count = len(data['trends']['emerging_patterns']) if data['trends'] else 0
        st.metric(
            label="Emerging Patterns",
            value=emerging_count,
            delta="+NEW" if emerging_count > 0 else None,
            delta_color="inverse"
        )

    with col3:
        total_patterns = data['triangulation']['total_patterns'] if data['triangulation'] else 0
        st.metric(
            label="Validated Patterns",
            value=total_patterns,
            delta=None
        )

    with col4:
        avg_confidence = data['triangulation']['average_confidence'] if data['triangulation'] else 0
        st.metric(
            label="Avg Confidence",
            value=f"{avg_confidence:.0f}%",
            delta=None
        )

    with col5:
        gateway_count = len(data['cooccurrence']['gateway_patterns']) if data['cooccurrence'] else 0
        st.metric(
            label="Gateway Patterns",
            value=gateway_count,
            delta=None
        )

    st.markdown("---")

    # Two-column layout
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("🚨 Emerging Threats")

        if data['trends'] and data['trends']['emerging_patterns']:
            for pattern in data['trends']['emerging_patterns']:
                st.markdown(f"""
                <div class="alert-high">
                    <strong>⚠️ {pattern['pattern']}</strong><br>
                    Growth: <strong>{pattern['growth_rate']}</strong><br>
                    Velocity: {pattern['velocity']} new mentions<br>
                    Classification: {pattern['classification']}
                </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
        else:
            st.info("No emerging patterns detected in current dataset")

        st.markdown("---")

        st.subheader("🎯 Top Gateway Patterns")
        if data['cooccurrence'] and data['cooccurrence']['gateway_patterns']:
            gateway_df = pd.DataFrame(data['cooccurrence']['gateway_patterns'][:5])

            fig = px.bar(
                gateway_df,
                x='pattern',
                y='gateway_score',
                color='num_connections',
                title='Early Warning Indicators',
                labels={'pattern': 'Pattern', 'gateway_score': 'Gateway Score'},
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Run co-occurrence analysis to see gateway patterns")

    with col_right:
        st.subheader("🔍 Pattern Confidence Distribution")

        if data['triangulation']:
            confidence_dist = data['triangulation']['confidence_distribution']

            fig = go.Figure(data=[
                go.Bar(
                    x=['Very High', 'High', 'Moderate', 'Low'],
                    y=[
                        confidence_dist.get('very_high', 0),
                        confidence_dist.get('high', 0),
                        confidence_dist.get('moderate', 0),
                        confidence_dist.get('low', 0)
                    ],
                    marker=dict(color=['#2ecc71', '#3498db', '#f39c12', '#e74c3c'])
                )
            ])

            fig.update_layout(
                title='Cross-Stream Validation Results',
                xaxis_title='Confidence Level',
                yaxis_title='Number of Patterns',
                showlegend=False
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Run triangulation analysis to see confidence distribution")

        st.markdown("---")

        st.subheader("📊 Intelligence Stream Distribution")

        if data['intelligence']:
            streams = {}
            for item in data['intelligence']:
                stream = item.get('custom_properties', {}).get('x_safe_intelligence_stream', 'Unknown')
                streams[stream] = streams.get(stream, 0) + 1

            fig = go.Figure(data=[
                go.Pie(
                    labels=list(streams.keys()),
                    values=list(streams.values()),
                    hole=0.3
                )
            ])

            fig.update_layout(
                title='Intelligence by Stream',
                showlegend=True
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No intelligence data available")

elif page == "📈 Trend Detection":
    st.markdown('<div class="main-header">📈 Trend Detection</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Emerging Pattern Analysis</div>', unsafe_allow_html=True)

    if not data['trends']:
        st.error("No trend data available. Run analytics first.")
        st.stop()

    # Analysis period info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Analysis Period", f"{data['trends']['analysis_period_days']} days")
    with col2:
        st.metric("Total Items", data['trends']['total_items_analyzed'])
    with col3:
        st.metric("Emerging Patterns", len(data['trends']['emerging_patterns']))

    st.markdown("---")

    # Emerging patterns details
    st.subheader("🚨 Rapidly Growing Patterns")

    if data['trends']['emerging_patterns']:
        for pattern in data['trends']['emerging_patterns']:
            with st.expander(f"⚠️ {pattern['pattern']} ({pattern['growth_rate']})"):
                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Current Count", pattern['current_count'])
                with col2:
                    st.metric("Previous Count", pattern['previous_count'])
                with col3:
                    st.metric("Velocity", f"+{pattern['velocity']}")
                with col4:
                    st.metric("Classification", pattern['classification'])
    else:
        st.info("No emerging patterns in current timeframe")

    st.markdown("---")

    # Platform trends
    st.subheader("🌐 Platform-Specific Trends")

    if data['trends']['platform_trends']:
        platform_data = []

        for platform, metrics in data['trends']['platform_trends'].items():
            platform_data.append({
                'Platform': platform,
                'Total Mentions': metrics['total_mentions'],
                'Recent Mentions': metrics['recent_mentions'],
                'Growth Rate': metrics['growth_rate'],
                'First Seen': metrics['first_seen'][:10],
                'Last Seen': metrics['last_seen'][:10]
            })

        platform_df = pd.DataFrame(platform_data)

        # Platform comparison chart
        fig = go.Figure()

        fig.add_trace(go.Bar(
            name='Total Mentions',
            x=platform_df['Platform'],
            y=platform_df['Total Mentions'],
            marker_color='#3498db'
        ))

        fig.add_trace(go.Bar(
            name='Recent Mentions',
            x=platform_df['Platform'],
            y=platform_df['Recent Mentions'],
            marker_color='#e74c3c'
        ))

        fig.update_layout(
            title='Platform Activity Comparison',
            xaxis_title='Platform',
            yaxis_title='Mentions',
            barmode='group'
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(platform_df, use_container_width=True)
    else:
        st.info("No platform-specific trends detected")

elif page == "✅ Pattern Validation":
    st.markdown('<div class="main-header">✅ Cross-Stream Validation</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Pattern Confidence Analysis</div>', unsafe_allow_html=True)

    if not data['triangulation']:
        st.error("No triangulation data available. Run analytics first.")
        st.stop()

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Patterns", data['triangulation']['total_patterns'])
    with col2:
        very_high = data['triangulation']['confidence_distribution'].get('very_high', 0)
        st.metric("Very High Confidence", very_high, delta="80%+" if very_high > 0 else None)
    with col3:
        high = data['triangulation']['confidence_distribution'].get('high', 0)
        st.metric("High Confidence", high, delta="60-79%" if high > 0 else None)
    with col4:
        st.metric("Avg Confidence", f"{data['triangulation']['average_confidence']:.1f}%")

    st.markdown("---")

    # Confidence heatmap
    st.subheader("🔥 Pattern Confidence Heatmap")

    if data['triangulation']['needs_validation']:
        patterns_data = []

        for pattern in data['triangulation']['needs_validation']:
            patterns_data.append({
                'Pattern': pattern['pattern'],
                'Confidence': pattern['confidence_score'],
                'Streams': pattern['num_streams'],
                'Sources': pattern['num_sources'],
                'Survivor Voice': 'Yes' if pattern['survivor_voice_present'] else 'No',
                'Level': pattern['confidence_level']
            })

        patterns_df = pd.DataFrame(patterns_data)

        # Create heatmap
        fig = px.scatter(
            patterns_df,
            x='Streams',
            y='Sources',
            size='Confidence',
            color='Confidence',
            hover_data=['Pattern', 'Level', 'Survivor Voice'],
            title='Pattern Validation Matrix (size = confidence score)',
            color_continuous_scale='RdYlGn',
            size_max=30
        )

        fig.update_layout(
            xaxis_title='Number of Intelligence Streams',
            yaxis_title='Number of Sources',
            height=500
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # Pattern details table
        st.subheader("📋 Pattern Details")

        # Filter options
        filter_level = st.multiselect(
            "Filter by Confidence Level",
            options=['LOW', 'MODERATE', 'HIGH', 'VERY HIGH'],
            default=['LOW', 'MODERATE', 'HIGH', 'VERY HIGH']
        )

        filtered_df = patterns_df[patterns_df['Level'].isin(filter_level)]

        st.dataframe(
            filtered_df.style.background_gradient(subset=['Confidence'], cmap='RdYlGn'),
            use_container_width=True
        )
    else:
        st.info("No patterns available for validation")

elif page == "🔗 Tactic Networks":
    st.markdown('<div class="main-header">🔗 Tactic Networks</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Pattern Co-Occurrence Analysis</div>', unsafe_allow_html=True)

    if not data['cooccurrence']:
        st.error("No co-occurrence data available. Run analytics first.")
        st.stop()

    # Summary metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Tactic Clusters", len(data['cooccurrence']['tactic_clusters']))
    with col2:
        st.metric("Gateway Patterns", len(data['cooccurrence']['gateway_patterns']))
    with col3:
        st.metric("Matrix Size", data['cooccurrence']['cooccurrence_matrix_size'])

    st.markdown("---")

    # Tactic clusters
    st.subheader("🎯 Tactic Clusters")
    st.markdown("*Patterns that frequently appear together in the same intelligence items*")

    if data['cooccurrence']['tactic_clusters']:
        for i, cluster in enumerate(data['cooccurrence']['tactic_clusters'], 1):
            with st.expander(f"Cluster {i}: {cluster['size']} Tactics ({cluster['connections']} connections)"):
                st.write("**Patterns in this cluster:**")
                for pattern in cluster['patterns']:
                    st.markdown(f"- {pattern}")
    else:
        st.info("No tactic clusters detected")

    st.markdown("---")

    # Gateway patterns network graph
    st.subheader("🌐 Gateway Pattern Network")
    st.markdown("*Early warning indicators that predict other patterns*")

    if data['cooccurrence']['gateway_patterns']:
        # Create network graph
        G = nx.Graph()

        # Add nodes and edges
        for gw in data['cooccurrence']['gateway_patterns']:
            pattern = gw['pattern']
            for connected in gw['connects_to']:
                G.add_edge(pattern, connected, weight=gw['gateway_score'])

        # Calculate layout
        pos = nx.spring_layout(G, k=2, iterations=50)

        # Create edge traces
        edge_trace = go.Scatter(
            x=[],
            y=[],
            line=dict(width=0.5, color='#888'),
            hoverinfo='none',
            mode='lines'
        )

        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_trace['x'] += tuple([x0, x1, None])
            edge_trace['y'] += tuple([y0, y1, None])

        # Create node traces
        node_trace = go.Scatter(
            x=[],
            y=[],
            text=[],
            mode='markers+text',
            hoverinfo='text',
            marker=dict(
                showscale=True,
                colorscale='YlOrRd',
                size=[],
                color=[],
                colorbar=dict(
                    thickness=15,
                    title=dict(text='Connections', side='right'),
                    xanchor='left'
                )
            ),
            textposition="top center"
        )

        for node in G.nodes():
            x, y = pos[node]
            node_trace['x'] += tuple([x])
            node_trace['y'] += tuple([y])
            node_trace['text'] += tuple([node])
            node_trace['marker']['size'] += tuple([G.degree(node) * 5 + 10])
            node_trace['marker']['color'] += tuple([G.degree(node)])

        # Create figure
        fig = go.Figure(
            data=[edge_trace, node_trace],
            layout=go.Layout(
                title='Pattern Co-Occurrence Network',
                showlegend=False,
                hovermode='closest',
                margin=dict(b=0, l=0, r=0, t=40),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                height=600
            )
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # Gateway patterns table
        st.subheader("📊 Gateway Pattern Rankings")

        gw_data = []
        for gw in data['cooccurrence']['gateway_patterns']:
            gw_data.append({
                'Pattern': gw['pattern'],
                'Connections': gw['num_connections'],
                'Co-occurrences': gw['total_cooccurrences'],
                'Gateway Score': gw['gateway_score']
            })

        gw_df = pd.DataFrame(gw_data)

        st.dataframe(
            gw_df.style.background_gradient(subset=['Gateway Score'], cmap='YlOrRd'),
            use_container_width=True
        )
    else:
        st.info("No gateway patterns detected")

    # Platform-specific tactics
    if data['cooccurrence']['platform_tactics']:
        st.markdown("---")
        st.subheader("🌐 Platform-Specific Tactics")

        for platform, tactics in data['cooccurrence']['platform_tactics'].items():
            with st.expander(f"{platform}"):
                tactic_df = pd.DataFrame(tactics)

                fig = px.bar(
                    tactic_df,
                    x='pattern',
                    y='count',
                    title=f'Most Common Tactics on {platform}',
                    labels={'pattern': 'Tactic', 'count': 'Mentions'}
                )

                st.plotly_chart(fig, use_container_width=True)

elif page == "📜 Crime Scripts":
    st.markdown('<div class="main-header">📜 Crime Scripts</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Behavioral Sequences & Intervention Points</div>', unsafe_allow_html=True)

    if not data['crime_scripts']:
        st.error("No crime script data available. Run analytics first.")
        st.stop()

    # Script selector
    script_names = list(data['crime_scripts'].keys())
    selected_script = st.selectbox("Select Pattern", script_names)

    if selected_script:
        script = data['crime_scripts'][selected_script]

        # Script overview
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Phases", len(script['phases']))
        with col2:
            st.metric("Typical Duration", script['typical_duration'])
        with col3:
            st.metric("Interventions", len(script['interventions']))

        st.markdown("---")

        st.subheader(f"📖 {script['pattern_name']}")
        st.markdown(f"*{script['description']}*")

        st.markdown("---")

        # Phase timeline
        st.subheader("⏱️ Harm Lifecycle Timeline")

        phase_names = [p['phase'] for p in script['phases']]
        phase_numbers = list(range(1, len(phase_names) + 1))

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=phase_numbers,
            y=[1] * len(phase_numbers),
            mode='markers+text',
            marker=dict(size=20, color=phase_numbers, colorscale='Reds'),
            text=phase_names,
            textposition='top center',
            hoverinfo='text',
            hovertext=[f"Phase {i}: {name}" for i, name in zip(phase_numbers, phase_names)]
        ))

        fig.update_layout(
            title='Harm Escalation Timeline',
            xaxis_title='Phase',
            yaxis=dict(showticklabels=False, showgrid=False),
            height=200,
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # Phase details
        st.subheader("📋 Phase Details")

        for phase in script['phases']:
            with st.expander(f"**{phase['phase']}** - {phase['timeline']}"):

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("**Perpetrator Actions:**")
                    for action in phase['perpetrator_actions']:
                        st.markdown(f"- {action}")

                    st.markdown("")
                    st.markdown("**Observable Indicators:**")
                    for indicator in phase['observable_indicators']:
                        st.markdown(f"- {indicator}")

                with col2:
                    st.markdown("**Victim Experience:**")
                    for exp in phase['victim_experience']:
                        st.markdown(f"- {exp}")

                    st.markdown("")
                    st.markdown("**Escalation Triggers:**")
                    for trigger in phase['escalation_triggers']:
                        st.markdown(f"- {trigger}")

        st.markdown("---")

        # Intervention opportunities
        st.subheader("🎯 Intervention Opportunities")

        intervention_data = []
        for interv in script['interventions']:
            intervention_data.append({
                'Phase': interv['phase'],
                'Leverage Score': interv['leverage_score'],
                'Leverage Rating': interv['leverage_rating'],
                'Type': interv['intervention_type'],
                'Who Can Intervene': ', '.join(interv['who_can_intervene'][:3])
            })

        interv_df = pd.DataFrame(intervention_data)

        # Leverage score chart
        fig = px.bar(
            interv_df,
            x='Phase',
            y='Leverage Score',
            color='Leverage Score',
            title='Intervention Effectiveness by Phase (Higher = Better)',
            color_continuous_scale='RdYlGn',
            range_color=[0, 10]
        )

        st.plotly_chart(fig, use_container_width=True)

        # Intervention details
        for interv in script['interventions']:
            with st.expander(f"{interv['phase']} - Leverage: {interv['leverage_score']}/10 ({interv['leverage_rating']})"):
                st.markdown(f"**Type:** {interv['intervention_type']}")
                st.markdown(f"**Who Can Intervene:** {', '.join(interv['who_can_intervene'])}")

                st.markdown("**Recommended Actions:**")
                for action in interv['recommended_actions']:
                    st.markdown(f"- {action}")

elif page == "📄 Reports":
    st.markdown('<div class="main-header">📄 Intelligence Reports</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Generated Assessments</div>', unsafe_allow_html=True)

    # Find all report files
    reports_path = Path(__file__).parent.parent / 'reports'

    if not reports_path.exists():
        st.error("No reports directory found")
        st.stop()

    # Get all markdown reports
    md_reports = sorted(reports_path.glob('SAFE_*.md'), reverse=True)

    if not md_reports:
        st.warning("No reports generated yet. Run analytics first.")
        st.stop()

    # Report selector
    report_names = [r.name for r in md_reports]
    selected_report = st.selectbox("Select Report", report_names)

    if selected_report:
        report_path = reports_path / selected_report

        # Show report metadata
        col1, col2, col3 = st.columns(3)

        with col1:
            if 'Threat' in selected_report:
                st.info("🚨 Threat Assessment")
            elif 'Intelligence' in selected_report:
                st.info("🔍 Intelligence Assessment")
            elif 'Quarterly' in selected_report:
                st.info("📊 Quarterly Assessment")

        with col2:
            timestamp = selected_report.split('_')[-1].replace('.md', '')
            st.metric("Generated", timestamp[:8])

        with col3:
            # Check if JSON version exists
            json_path = report_path.with_suffix('.json')
            if json_path.exists():
                st.success("✅ JSON Available")
            else:
                st.warning("⚠️ JSON Missing")

        st.markdown("---")

        # Display report content
        with open(report_path, 'r') as f:
            report_content = f.read()

        st.markdown(report_content)

        st.markdown("---")

        # Download buttons
        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                label="📥 Download Markdown",
                data=report_content,
                file_name=selected_report,
                mime="text/markdown"
            )

        with col2:
            if json_path.exists():
                with open(json_path, 'r') as f:
                    json_content = f.read()

                st.download_button(
                    label="📥 Download JSON",
                    data=json_content,
                    file_name=json_path.name,
                    mime="application/json"
                )

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem;'>
    <strong>SAFE Intelligence Dashboard</strong> | Phase 4B Advanced Analytics<br>
    Real-time visualization of tech-facilitated harm patterns
</div>
""", unsafe_allow_html=True)
