# SAFE Intelligence Dashboard

Real-time visualization of Phase 4B analytics for tech-facilitated harm intelligence.

## Features

### 📊 Overview Page
- **Live Metrics**: Intelligence count, emerging patterns, validated patterns, confidence scores, gateway patterns
- **Emerging Threats Alert**: Real-time display of rapidly growing patterns
- **Confidence Distribution**: Visual breakdown of pattern validation confidence
- **Intelligence Stream Distribution**: Pie chart of data sources
- **Top Gateway Patterns**: Bar chart of early warning indicators

### 📈 Trend Detection Page
- **Emerging Patterns Analysis**: Growth rates, velocity, and classification
- **Platform-Specific Trends**: Which platforms are being used for harm
- **Temporal Analysis**: Pattern evolution over time
- **NEW Pattern Detection**: Highlights patterns appearing for the first time

### ✅ Pattern Validation Page
- **Cross-Stream Triangulation**: Confidence scoring across 5 intelligence streams
- **Confidence Heatmap**: Interactive scatter plot showing validation quality
- **Pattern Details Table**: Sortable, filterable table with confidence scoring
- **Survivor Voice Indicator**: Highlights patterns with direct survivor testimony

### 🔗 Tactic Networks Page
- **Tactic Clusters**: Groups of patterns that appear together
- **Gateway Pattern Network**: Interactive network graph showing pattern relationships
- **Gateway Rankings**: Scored list of early warning indicators
- **Platform-Specific Tactics**: What tactics are used on which platforms

### 📜 Crime Scripts Page
- **Behavioral Sequences**: Step-by-step progression through harm lifecycle
- **9-Phase Harm Model**: Formation → Discovery → Conditioning → Enforcement → Escalation → Entrapment → Crisis → Separation → Recidivism
- **Perpetrator Actions**: What attackers do at each phase
- **Victim Experience**: What survivors experience at each phase
- **Observable Indicators**: What defenders can see
- **Intervention Opportunities**: Where and how to intervene effectively
- **Leverage Scoring**: 0-10 score for intervention effectiveness at each phase

### 📄 Reports Page
- **Generated Intelligence Reports**: View all analytical reports
- **Markdown Preview**: Read reports directly in browser
- **Download Options**: Export as JSON or Markdown
- **Report Types**:
  - 🚨 Threat Assessment (Emerging patterns)
  - 🔍 Intelligence Assessment (High confidence patterns)
  - 📊 Quarterly Assessment (Comprehensive analysis)

## Quick Start

### Option 1: Launch Script (Recommended)
```bash
./scripts/launch_dashboard.sh
```

### Option 2: Manual Launch
```bash
./venv/bin/streamlit run dashboard/app.py
```

The dashboard will automatically open at **http://localhost:8501**

## Data Sources

The dashboard reads from:
- `analytics/trend_report.json` - Trend detection results
- `analytics/triangulation_report.json` - Pattern validation results
- `analytics/cooccurrence_report.json` - Network analysis results
- `analytics/crime_scripts.json` - Behavioral sequences
- `collections/all_intelligence.json` - Raw intelligence data
- `reports/SAFE_*.{json,md}` - Generated intelligence reports

## Auto-Refresh

The dashboard caches data for 60 seconds. To manually refresh:
1. Press `R` in the browser
2. Or click the "Rerun" button in the top-right corner

## System Requirements

- Python 3.9+
- Streamlit 1.51.0+
- Plotly 6.4.0+
- NetworkX 3.5+
- Pandas 2.3.3+

All dependencies are included in the virtual environment.

## Architecture

```
dashboard/
├── app.py           # Main Streamlit application (1,000+ lines)
├── README.md        # This file
└── .streamlit/      # Configuration (auto-generated)

Data Flow:
Intelligence Collection → Analytics Engines → JSON Reports → Dashboard Visualization
```

## Navigation

Use the sidebar to navigate between pages:
1. **📊 Overview** - High-level system status
2. **📈 Trend Detection** - Pattern emergence analysis
3. **✅ Pattern Validation** - Cross-stream confidence scoring
4. **🔗 Tactic Networks** - Co-occurrence and gateway patterns
5. **📜 Crime Scripts** - Behavioral sequences and interventions
6. **📄 Reports** - Generated intelligence assessments

## Features by Page

| Feature | Overview | Trends | Validation | Networks | Scripts | Reports |
|---------|----------|--------|------------|----------|---------|---------|
| Real-time Metrics | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Interactive Charts | ✅ | ✅ | ✅ | ✅ | ✅ | - |
| Network Graphs | - | - | - | ✅ | - | - |
| Data Tables | - | ✅ | ✅ | ✅ | - | - |
| Filters | - | - | ✅ | - | - | ✅ |
| Downloads | - | - | - | - | - | ✅ |
| Expandable Details | ✅ | ✅ | - | ✅ | ✅ | - |

## Color Coding

- **🔴 Red/High Alert**: Emerging threats, high gateway scores, severe patterns
- **🟡 Yellow/Medium**: Moderate confidence, medium priority
- **🟢 Green/Good**: High confidence, validated patterns
- **🔵 Blue/Info**: General information, system metrics

## Confidence Levels

Pattern validation uses 4 confidence levels:

- **VERY HIGH (80%+)**: Multiple streams + sources + survivor voice
- **HIGH (60-79%)**: Multiple streams + sources OR survivor voice
- **MODERATE (40-59%)**: 2+ streams OR 2+ sources
- **LOW (<40%)**: Single stream/source (needs more evidence)

## Gateway Score Interpretation

Gateway patterns are scored by:
- **Score = num_connections × total_cooccurrences**
- **High score (30+)**: Strong early warning indicator
- **Medium score (10-29)**: Moderate predictor
- **Low score (<10)**: Weak correlation

## Leverage Score Interpretation

Intervention effectiveness (0-10 scale):
- **9-10 (VERY HIGH)**: Maximum impact, early phase, highly reversible
- **7-8 (HIGH)**: Strong impact, observable, good reversibility
- **5-6 (MEDIUM)**: Moderate impact, some observable indicators
- **3-4 (LOW)**: Limited impact, difficult to observe
- **1-2 (VERY LOW)**: Minimal impact, late phase, hard to reverse

## Performance

- **Load Time**: <2 seconds with 7 intelligence items
- **Refresh Rate**: 60 second cache (configurable)
- **Memory Usage**: ~200MB for typical datasets
- **Concurrent Users**: Supports multiple simultaneous viewers

## Troubleshooting

**Dashboard won't start:**
```bash
# Check if port 8501 is in use
lsof -i :8501

# Kill existing Streamlit processes
pkill -9 streamlit

# Restart dashboard
./scripts/launch_dashboard.sh
```

**No data showing:**
```bash
# Run analytics first
./venv/bin/python3 scripts/run_all_analytics.py

# Then launch dashboard
./scripts/launch_dashboard.sh
```

**Charts not rendering:**
- Clear browser cache (Cmd+Shift+R on Mac)
- Try different browser (Chrome recommended)
- Check browser console for JavaScript errors

## Development

To modify the dashboard:

1. Edit `dashboard/app.py`
2. Streamlit auto-reloads on file changes
3. Use `st.write()` for debugging
4. Check `~/.streamlit/` for logs

## Future Enhancements

Potential additions:
- [ ] Real-time data streaming
- [ ] Alert system for emerging threats
- [ ] Export visualizations as images
- [ ] Customizable dashboards
- [ ] User authentication
- [ ] API integration
- [ ] Mobile-responsive design
- [ ] Dark mode toggle
- [ ] Multi-language support

## License

Part of the SAFE Intelligence System.

## Support

For issues or questions:
1. Check the main SAFE README
2. Review analytics documentation
3. Check Streamlit logs

---

**Built with:**
- Streamlit (UI framework)
- Plotly (Interactive charts)
- NetworkX (Network graphs)
- Pandas (Data manipulation)
