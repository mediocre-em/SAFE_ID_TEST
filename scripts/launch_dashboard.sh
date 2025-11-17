#!/bin/bash
##
# SAFE Intelligence Dashboard Launcher
# Quick start script for the live analytics dashboard
##

echo "=================================================================="
echo "  🛡️  SAFE INTELLIGENCE DASHBOARD"
echo "=================================================================="
echo ""

# Navigate to SAFE directory
cd "$(dirname "$0")/.." || exit 1

# Check if analytics data exists
if [ ! -f "analytics/trend_report.json" ]; then
    echo "⚠️  No analytics data found!"
    echo ""
    echo "Running analytics pipeline first..."
    ./venv/bin/python3 scripts/run_all_analytics.py
    echo ""
fi

echo "🚀 Starting dashboard..."
echo ""
echo "📊 Dashboard will open at: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the dashboard"
echo ""
echo "=================================================================="
echo ""

# Launch Streamlit
./venv/bin/streamlit run dashboard/app.py --server.port 8501

echo ""
echo "✅ Dashboard stopped"
