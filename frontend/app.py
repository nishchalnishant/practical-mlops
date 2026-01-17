import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from datetime import datetime
import json

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Page Configuration
st.set_page_config(
    page_title="SmartInvest - AI Financial Analyst",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load Custom CSS
def load_css():
    css_file = os.path.join(os.getcwd(), "frontend", "style.css")
    if os.path.exists(css_file):
        with open(css_file) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        # Try alternative path
        css_file_alt = os.path.join(os.path.dirname(__file__), "style.css")
        if os.path.exists(css_file_alt):
            with open(css_file_alt) as f:
                st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# Initialize Session State
if 'analysis_data' not in st.session_state:
    st.session_state.analysis_data = None
if 'loading' not in st.session_state:
    st.session_state.loading = False
if 'error_message' not in st.session_state:
    st.session_state.error_message = None
if 'history' not in st.session_state:
    st.session_state.history = []
if 'current_ticker' not in st.session_state:
    st.session_state.current_ticker = "NVDA"
if 'current_ticker_base' not in st.session_state:
    st.session_state.current_ticker_base = "NVDA"
if 'forecast_days' not in st.session_state:
    st.session_state.forecast_days = 7

# Header
st.title("SmartInvest | AI-Powered Financial Analyst")
st.markdown("""
<div style='background: rgba(30, 41, 59, 0.4); padding: 1rem; border-radius: 8px; border-left: 3px solid #3b82f6; margin-bottom: 2rem;'>
    <p style='margin: 0; color: #cbd5e1; font-size: 0.95rem;'>
        <b>Premium AI Analysis</b> | Combining quantitative forecasting with sentiment analysis to deliver actionable investment insights
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar Configuration
st.sidebar.header("Configuration")

# Market Selection
st.sidebar.subheader("Stock Market")
market = st.sidebar.selectbox(
    "Select Market:",
    ["US (NASDAQ/NYSE)", "India - NSE (Nifty)", "India - BSE (Sensex)"],
    help="Choose the stock exchange for analysis"
)

# Map market selection to suffix
market_suffix_map = {
    "US (NASDAQ/NYSE)": "",
    "India - NSE (Nifty)": ".NS",
    "India - BSE (Sensex)": ".BO"
}
ticker_suffix = market_suffix_map[market]

# Ticker input with market-specific placeholder
if "India" in market:
    placeholder = "e.g., RELIANCE, TCS, INFY"
    help_text = "Enter Indian stock symbol (suffix will be added automatically)"
else:
    placeholder = "e.g., AAPL, TSLA, NVDA"
    help_text = "Enter US stock ticker symbol"

ticker_input = st.sidebar.text_input(
    "Stock Ticker",
    value=st.session_state.get('current_ticker_base', "NVDA" if ticker_suffix == "" else "RELIANCE"),
    max_chars=20,
    help=help_text,
    placeholder=placeholder
).upper()

# Construct full ticker with suffix
ticker = ticker_input + ticker_suffix if ticker_input else ""

# Display full ticker if suffix exists
if ticker_suffix and ticker_input:
    st.sidebar.caption(f"Full ticker: **{ticker}**")

st.sidebar.markdown("---")

# Multi-timeframe selection
st.sidebar.subheader("Forecast Timeframe")
timeframe_option = st.sidebar.radio(
    "Select forecast period:",
    ["Quick (7 days)", "Medium (14 days)", "Long (30 days)"],
    index=0
)

# Map selection to days
timeframe_map = {
    "Quick (7 days)": 7,
    "Medium (14 days)": 14,
    "Long (30 days)": 30
}
days_forecast = timeframe_map[timeframe_option]

st.sidebar.markdown("---")

# Fetch Analysis Function
def fetch_analysis():
    """Fetch analysis data from API and store in session state"""
    st.session_state.loading = True
    st.session_state.error_message = None
    st.session_state.current_ticker = ticker
    st.session_state.current_ticker_base = ticker_input  # Save base ticker without suffix
    st.session_state.forecast_days = days_forecast
    
    try:
        response = requests.post(
            f"{API_URL}/analyze",
            json={"ticker": ticker, "days_forecast": days_forecast},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            st.session_state.analysis_data = data
            
            # Add to history
            history_entry = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "ticker": ticker,
                "days": days_forecast,
                "recommendation": data.get("recommendation", "N/A"),
                "current_price": data.get('quant_analysis', {}).get('current_price', 0),
                "predicted_price": data.get('quant_analysis', {}).get('predicted_price_7d', 0),
                "sentiment": data.get('sentiment_analysis', {}).get('score', 0)
            }
            st.session_state.history.insert(0, history_entry)
            # Keep only last 10 analyses
            st.session_state.history = st.session_state.history[:10]
            
        else:
            st.session_state.error_message = f"❌ API Error: {response.status_code} - {response.text}"
            st.session_state.analysis_data = None
    
    except requests.exceptions.ConnectionError:
        st.session_state.error_message = "❌ Could not connect to the Backend API. Please ensure it's running on port 8000."
        st.session_state.analysis_data = None
    except requests.exceptions.Timeout:
        st.session_state.error_message = "⏱️ Request timed out. The analysis is taking longer than expected."
        st.session_state.analysis_data = None
    except Exception as e:
        st.session_state.error_message = f"❌ Unexpected error: {str(e)}"
        st.session_state.analysis_data = None
    finally:
        st.session_state.loading = False

# Analyze Button
analyze_btn = st.sidebar.button(
    "Analyze Stock",
    on_click=fetch_analysis,
    use_container_width=True
)

st.sidebar.markdown("---")

# Additional Sidebar Options
with st.sidebar.expander("Analysis History", expanded=False):
    if st.session_state.history:
        for i, entry in enumerate(st.session_state.history[:5]):
            st.markdown(f"""
            **{entry['ticker']}** - {entry['timestamp']}  
            {entry['recommendation']} | ${entry['predicted_price']:.2f}
            """)
            if i < len(st.session_state.history) - 1:
                st.markdown("---")
    else:
        st.info("No analysis history yet")

with st.sidebar.expander("About", expanded=False):
    st.markdown("""
    **SmartInvest** uses:
    - AI-powered forecasting
    - Real-time sentiment analysis
    - Advanced technical indicators
    
    *Version 1.0*
    """)

# Main Content Area
if st.session_state.loading:
    st.markdown("""
    <div style='text-align: center; padding: 4rem;'>
        <h2 style='color: #f1f5f9;'>Analyzing {ticker}...</h2>
        <p style='color: #94a3b8;'>Our AI agents are gathering data and generating insights. This may take up to 30 seconds.</p>
    </div>
    """.replace("{ticker}", ticker), unsafe_allow_html=True)
    st.spinner("Processing...")

# Show Error
if st.session_state.error_message:
    st.error(st.session_state.error_message)

# Display Analysis Results
if st.session_state.analysis_data and not st.session_state.loading:
    data = st.session_state.analysis_data
    
    # === TOP SECTION: KEY METRICS ===
    st.markdown("### Key Metrics Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    recommendation = data.get("recommendation", "HOLD")
    current_price = data.get('quant_analysis', {}).get('current_price', 0)
    pred_price = data.get('quant_analysis', {}).get('predicted_price_7d', 0)
    sentiment_score = data.get('sentiment_analysis', {}).get('score', 0)
    
    with col1:
        # Recommendation with color coding
        if "BUY" in recommendation:
            badge_color = "#10b981"
            badge_bg = "rgba(16, 185, 129, 0.2)"
        elif "SELL" in recommendation:
            badge_color = "#ef4444"
            badge_bg = "rgba(239, 68, 68, 0.2)"
        else:
            badge_color = "#f59e0b"
            badge_bg = "rgba(245, 158, 11, 0.2)"
        
        st.markdown(f"""
        <div style='text-align: center;'>
            <h4 style='color: #94a3b8; margin-bottom: 0.5rem;'>Recommendation</h4>
            <div style='background: {badge_bg}; border: 2px solid {badge_color}; border-radius: 8px; padding: 1rem; margin-top: 0.5rem;'>
                <h3 style='margin: 0; color: {badge_color}; font-weight: 700;'>{recommendation}</h3>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.metric("Current Price", f"${current_price:.2f}", help="Latest market price")
    
    with col3:
        delta = round(pred_price - current_price, 2)
        delta_pct = round((delta / current_price) * 100, 2) if current_price > 0 else 0
        st.metric(
            f"Predicted ({days_forecast}d)",
            f"${pred_price:.2f}",
            delta=f"{delta_pct}%",
            help=f"Forecasted price after {days_forecast} days"
        )
    
    with col4:
        # Sentiment as percentage
        sentiment_pct = int((sentiment_score + 1) / 2 * 100)
        if sentiment_score > 0.3:
            sent_color = "#10b981"
            sent_label = "Positive"
        elif sentiment_score > -0.3:
            sent_color = "#f59e0b"
            sent_label = "Neutral"
        else:
            sent_color = "#ef4444"
            sent_label = "Negative"
        
        st.markdown(f"""
        <div style='text-align: center;'>
            <h4 style='color: #94a3b8; margin-bottom: 0.5rem;'>Market Sentiment</h4>
            <h2 style='margin: 0.5rem 0; color: {sent_color};'>{sentiment_pct}%</h2>
            <p style='margin: 0; color: #94a3b8; font-size: 0.9rem;'>{sent_label}</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # === MIDDLE SECTION: CHARTS AND ANALYSIS ===
    tab1, tab2, tab3 = st.tabs(["Price Forecast", "Sentiment Analysis", "Detailed Metrics"])
    
    with tab1:
        col_chart, col_insights = st.columns([2, 1])
        
        with col_chart:
            st.subheader("Price Prediction Chart")
            
            # Create interactive forecast chart
            fig = go.Figure()
            
            # Main forecast line with vibrant gradient colors
            fig.add_trace(go.Scatter(
                x=["Today", f"+{days_forecast} Days"],
                y=[current_price, pred_price],
                mode='lines+markers',
                name='Price Forecast',
                line=dict(color='#06b6d4', width=4),
                marker=dict(
                    size=12,
                    color=['#8b5cf6', '#06b6d4'],
                    line=dict(color='white', width=2)
                )
            ))
            
            # Confidence interval with colorful fill
            ci = data.get('quant_analysis', {}).get('confidence_interval')
            if ci and isinstance(ci, list) and len(ci) >= 2:
                # Upper bound
                fig.add_trace(go.Scatter(
                    x=["Today", f"+{days_forecast} Days"],
                    y=[current_price, ci[1]],
                    mode='lines',
                    name='Upper Bound',
                    line=dict(color='#10b981', width=2, dash='dot'),
                    showlegend=True
                ))
                # Lower bound
                fig.add_trace(go.Scatter(
                    x=["Today", f"+{days_forecast} Days"],
                    y=[current_price, ci[0]],
                    mode='lines',
                    name='Lower Bound',
                    line=dict(color='#ef4444', width=2, dash='dot'),
                    fill='tonexty',
                    fillcolor='rgba(59, 130, 246, 0.15)',
                    showlegend=True
                ))
            
            fig.update_layout(
                template='plotly_dark',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e2e8f0'),
                hovermode='x unified',
                showlegend=True,
                height=400,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            
            fig.update_xaxes(showgrid=True, gridcolor='rgba(51, 65, 85, 0.5)', zeroline=False)
            fig.update_yaxes(showgrid=True, gridcolor='rgba(51, 65, 85, 0.5)', zeroline=False)
            
            st.plotly_chart(fig, key=f"chart_{ticker}_{days_forecast}")
        
        with col_insights:
            st.subheader("Quick Insights")
            
            # Price change
            price_change = pred_price - current_price
            price_change_pct = (price_change / current_price * 100) if current_price > 0 else 0
            
            if price_change > 0:
                st.success(f"Expected gain: ${abs(price_change):.2f} ({abs(price_change_pct):.1f}%)")
            else:
                st.error(f"Expected loss: ${abs(price_change):.2f} ({abs(price_change_pct):.1f}%)")
            
            # Confidence interval
            if ci and len(ci) >= 2:
                st.info(f"Price range: ${ci[0]:.2f} - ${ci[1]:.2f}")
            
            # Risk assessment
            volatility = abs(price_change_pct)
            if volatility < 5:
                risk_level = "Low"
                risk_color = "#10b981"
                risk_desc = "Stable outlook"
            elif volatility < 10:
                risk_level = "Medium"
                risk_color = "#f59e0b"
                risk_desc = "Moderate volatility"
            else:
                risk_level = "High"
                risk_color = "#ef4444"
                risk_desc = "High volatility"
            
            st.markdown(f"""
            <div style='background: rgba(30, 41, 59, 0.4); padding: 1rem; border-radius: 8px; border-left: 3px solid {risk_color};'>
                <p style='margin: 0; color: #cbd5e1;'><b>Risk Level:</b> <span style='color: {risk_color};'>{risk_level}</span></p>
                <p style='margin: 0.5rem 0 0 0; color: #94a3b8; font-size: 0.9rem;'>{risk_desc}</p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("---")
            st.markdown("**Forecast Period**")
            st.info(f"{days_forecast} days ahead")
    
    with tab2:
        col_sent, col_news = st.columns([1, 2])
        
        with col_sent:
            st.subheader("Sentiment Score")
            
            # Sentiment gauge with vibrant colors
            # Determine bar color based on sentiment
            if sentiment_pct >= 66:
                bar_color = "#10b981"  # Green for positive
            elif sentiment_pct >= 33:
                bar_color = "#f59e0b"  # Orange for neutral
            else:
                bar_color = "#ef4444"  # Red for negative
            
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=sentiment_pct,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Market Sentiment", 'font': {'color': '#f1f5f9', 'size': 16}},
                number={'suffix': "%", 'font': {'color': '#f1f5f9', 'size': 32}},
                gauge={
                    'axis': {'range': [0, 100], 'tickcolor': '#94a3b8', 'tickfont': {'color': '#94a3b8'}},
                    'bar': {'color': bar_color, 'thickness': 0.7},
                    'bgcolor': 'rgba(30, 41, 59, 0.5)',
                    'borderwidth': 2,
                    'bordercolor': '#334155',
                    'steps': [
                        {'range': [0, 33], 'color': 'rgba(239, 68, 68, 0.2)'},
                        {'range': [33, 66], 'color': 'rgba(245, 158, 11, 0.2)'},
                        {'range': [66, 100], 'color': 'rgba(16, 185, 129, 0.2)'}
                    ]
                }
            ))
            
            fig_gauge.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                font={'color': '#e2e8f0'},
                height=300,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            
            st.plotly_chart(fig_gauge, key=f"gauge_{ticker}")
            
            st.markdown(f"""
            **Score:** {sentiment_score:.2f}  
            **Range:** -1 (Negative) to +1 (Positive)
            """)
        
        with col_news:
            st.subheader("News Summary")
            sentiment_summary = data.get('sentiment_analysis', {}).get('summary', 'No sentiment data available.')
            
            st.markdown(f"""
            <div style='background: rgba(30, 41, 59, 0.4); padding: 1.5rem; border-radius: 8px; border-left: 3px solid #3b82f6;'>
                <p style='margin: 0; color: #e2e8f0; line-height: 1.6;'>{sentiment_summary}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Mock news headlines (if backend provides)
            st.markdown("---")
            st.markdown("**Recent Headlines** *(Coming soon)*")
            st.info("News headline integration will be added in the next update")
    
    with tab3:
        st.subheader("Detailed Analysis Metrics")
        
        metrics_col1, metrics_col2 = st.columns(2)
        
        with metrics_col1:
            st.markdown("#### Quantitative Analysis")
            quant_data = data.get('quant_analysis', {})
            
            metrics_df = pd.DataFrame({
                "Metric": [
                    "Current Price",
                    f"Predicted Price ({days_forecast}d)",
                    "Expected Change",
                    "Confidence Level"
                ],
                "Value": [
                    f"${current_price:.2f}",
                    f"${pred_price:.2f}",
                    f"${price_change:.2f} ({price_change_pct:.2f}%)",
                    f"{ci[0]:.2f} - {ci[1]:.2f}" if ci and len(ci) >= 2 else "N/A"
                ]
            })
            
            st.dataframe(metrics_df, hide_index=True)
        
        with metrics_col2:
            st.markdown("#### Sentiment Analysis")
            
            sentiment_df = pd.DataFrame({
                "Metric": [
                    "Sentiment Score",
                    "Sentiment Percentage",
                    "Market Outlook",
                    "Confidence"
                ],
                "Value": [
                    f"{sentiment_score:.2f}",
                    f"{sentiment_pct}%",
                    "Positive" if sentiment_score > 0.3 else "Neutral" if sentiment_score > -0.3 else "Negative",
                    "High" if abs(sentiment_score) > 0.6 else "Medium" if abs(sentiment_score) > 0.3 else "Low"
                ]
            })
            
            st.dataframe(sentiment_df, hide_index=True)
    
    st.markdown("---")
    
    # === ANALYST REPORT ===
    st.subheader("AI-Generated Analyst Report")
    report = data.get("generated_report", "No report available.")
    
    st.markdown(f"""
    <div style='background: rgba(30, 41, 59, 0.4); padding: 2rem; border-radius: 8px; border: 1px solid #334155;'>
        <p style='margin: 0; color: #e2e8f0; line-height: 1.7;'>{report}</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # === EXPORT OPTIONS ===
    st.subheader("Export & Share")
    
    export_col1, export_col2, export_col3 = st.columns(3)
    
    with export_col1:
        # Download JSON
        json_data = json.dumps(data, indent=2)
        st.download_button(
            label="Download JSON",
            data=json_data,
            file_name=f"{ticker}_analysis_{datetime.now().strftime('%Y%m%d')}.json",
            mime="application/json"
        )
    
    with export_col2:
        # Download CSV (simplified data)
        csv_data = pd.DataFrame([{
            "Ticker": ticker,
            "Date": datetime.now().strftime('%Y-%m-%d'),
            "Current Price": current_price,
            "Predicted Price": pred_price,
            "Recommendation": recommendation,
            "Sentiment Score": sentiment_score
        }])
        st.download_button(
            label="Download CSV",
            data=csv_data.to_csv(index=False),
            file_name=f"{ticker}_analysis_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    with export_col3:
        st.info("PDF export coming soon")

elif not st.session_state.loading and not st.session_state.error_message:
    # Welcome screen
    st.markdown("""
    <div style='text-align: center; padding: 4rem 2rem;'>
        <h2 style='color: #f1f5f9; margin-bottom: 1rem;'>Welcome to SmartInvest</h2>
        <p style='color: #94a3b8; font-size: 1.1rem; max-width: 600px; margin: 0 auto;'>
            Get started by entering a stock ticker in the sidebar and clicking <b>"Analyze Stock"</b>.
            Our AI agents will provide you with comprehensive investment insights.
        </p>
        <br>
        <div style='display: flex; justify-content: center; gap: 2rem; margin-top: 2rem; flex-wrap: wrap;'>
            <div style='background: rgba(30, 41, 59, 0.4); padding: 1.5rem; border-radius: 8px; border: 1px solid #334155; min-width: 180px;'>
                <div style='width: 48px; height: 48px; margin: 0 auto 1rem; background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%); border-radius: 8px; display: flex; align-items: center; justify-content: center;'>
                    <span style='font-size: 24px; color: white;'>📊</span>
                </div>
                <p style='color: #cbd5e1; margin: 0; text-align: center;'><b>Quantitative</b><br><span style='color: #94a3b8; font-size: 0.9rem;'>ML-powered forecasting</span></p>
            </div>
            <div style='background: rgba(30, 41, 59, 0.4); padding: 1.5rem; border-radius: 8px; border: 1px solid #334155; min-width: 180px;'>
                <div style='width: 48px; height: 48px; margin: 0 auto 1rem; background: linear-gradient(135deg, #8b5cf6 0%, #a78bfa 100%); border-radius: 8px; display: flex; align-items: center; justify-content: center;'>
                    <span style='font-size: 24px; color: white;'>📰</span>
                </div>
                <p style='color: #cbd5e1; margin: 0; text-align: center;'><b>Qualitative</b><br><span style='color: #94a3b8; font-size: 0.9rem;'>Sentiment analysis</span></p>
            </div>
            <div style='background: rgba(30, 41, 59, 0.4); padding: 1.5rem; border-radius: 8px; border: 1px solid #334155; min-width: 180px;'>
                <div style='width: 48px; height: 48px; margin: 0 auto 1rem; background: linear-gradient(135deg, #10b981 0%, #059669 100%); border-radius: 8px; display: flex; align-items: center; justify-content: center;'>
                    <span style='font-size: 24px; color: white;'>🤖</span>
                </div>
                <p style='color: #cbd5e1; margin: 0; text-align: center;'><b>AI Synthesis</b><br><span style='color: #94a3b8; font-size: 0.9rem;'>Expert recommendations</span></p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #64748b; font-size: 0.875rem; padding: 1rem;'>
    <p style='margin: 0;'>SmartInvest v1.0 | Powered by AI & Machine Learning</p>
    <p style='margin: 0.25rem 0 0 0;'><i>Disclaimer: This is not financial advice. Always do your own research.</i></p>
</div>
""", unsafe_allow_html=True)
