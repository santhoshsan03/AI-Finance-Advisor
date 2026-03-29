"""
Main Streamlit application for AI-Driven Investment Advisor
"""
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
import json

import sys
import os
# Add root directory to path to allow importing app modules and config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import custom modules
from app.ml_models.analyzer import FinancialAnalyzer
from frontend.visualizations import InvestmentVisualizer
from app.services.auth_manager import login_page, logout, AuthManager
from app.services.pdf_generator import PDFGenerator
from app.cv_processing.scanner import PaymentSlipScanner
from app.nlp_processing.extractor import DocumentExtractor
from app.rag_system.vector_store import VectorStore
from app.rag_system.chatbot import AssistantChatbot
import config

# Page configuration
st.set_page_config(
    page_title="AI Investment Advisor",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False

if 'user_id' not in st.session_state:
    st.session_state['user_id'] = None

if 'username' not in st.session_state:
    st.session_state['username'] = None

if 'user_data' not in st.session_state:
    st.session_state['user_data'] = {}

if 'analysis_result' not in st.session_state:
    st.session_state['analysis_result'] = {}

if 'allocation_data' not in st.session_state:
    st.session_state['allocation_data'] = {}

if 'advice_data' not in st.session_state:
    st.session_state['advice_data'] = {}

def main():
    """Main application function"""
    if not st.session_state['authenticated']:
        login_page()
        return
    
    # Sidebar
    with st.sidebar:
        st.title("💰 AI Investment Advisor")
        st.markdown("---")
        
        # User info
        st.write(f"Welcome, {st.session_state.get('username', 'User')}!")
        
        # Navigation
        page = st.selectbox(
            "Navigate",
            [
                "📊 Dashboard", 
                "📝 Input Data", 
                "📈 Analysis", 
                "🧾 Payment Scanner", 
                "📄 Document Intel", 
                "💬 AI Assistant", 
                "📋 Reports", 
                "⚙️ Settings"
            ]
        )
        
        st.markdown("---")
        
        # Logout button
        if st.button("🚪 Logout"):
            logout()
            
        # Debug section
        with st.expander("Debug State"):
            st.write(st.session_state)
    
    # Main content area
    if page == "📊 Dashboard":
        dashboard_page()
    elif page == "📝 Input Data":
        input_data_page()
    elif page == "📈 Analysis":
        analysis_page()
    elif page == "🧾 Payment Scanner":
        scanner_page()
    elif page == "📄 Document Intel":
        document_intel_page()
    elif page == "💬 AI Assistant":
        ai_assistant_page()
    elif page == "📋 Reports":
        reports_page()
    elif page == "⚙️ Settings":
        settings_page()

def dashboard_page():
    """Main dashboard page"""
    st.title("📊 Investment Dashboard")
    
    if not st.session_state.get('user_data'):
        st.warning("Please input your financial data first in the 'Input Data' section.")
        return
    
    # Initialize components
    analyzer = FinancialAnalyzer()
    visualizer = InvestmentVisualizer()
    
    # Get user data and analysis
    user_data = st.session_state['user_data']
    analysis_result = st.session_state.get('analysis_result', {})
    allocation_data = st.session_state.get('allocation_data', {})
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Risk Score",
            f"{analysis_result.get('risk_score', 0):.2f}",
            delta=f"{analysis_result.get('risk_category', 'N/A').title()}"
        )
    
    with col2:
        st.metric(
            "Expected Return",
            f"{analysis_result.get('expected_return', 0):.1%}",
            delta="Annual"
        )
    
    with col3:
        st.metric(
            "Investable Amount",
            f"${user_data.get('savings', 0) * 0.8:,.0f}",
            delta="80% of savings"
        )
    
    with col4:
        st.metric(
            "Age",
            f"{user_data.get('age', 0)}",
            delta="Years"
        )
    
    st.markdown("---")
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Investment Allocation")
        if allocation_data and len(allocation_data) > 0:
            fig = visualizer.create_pie_chart(allocation_data)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Complete the analysis to see investment allocation")
            fig = visualizer.create_pie_chart({})
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Risk vs Return Analysis")
        if analysis_result and analysis_result.get('risk_score') is not None:
            fig = visualizer.create_risk_return_scatter(user_data, analysis_result)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Complete the analysis to see risk assessment")
    
    # Market overview
    st.subheader("Market Overview")
    
    # Popular symbols for market data
    symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'BTC-USD', 'ETH-USD']
    
    try:
        market_data = analyzer.get_market_data(symbols)
        
        if market_data:
            # Create market table
            market_df = pd.DataFrame(market_data).T
            market_df = market_df.reset_index()
            market_df.columns = ['Symbol', 'Price', 'Change %', 'Volume', '52W High', '52W Low']
            
            st.dataframe(market_df, use_container_width=True)
            
            # Market trends chart
            fig = visualizer.create_market_trends(market_data)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Unable to fetch market data. Please check your internet connection.")
    
    except Exception as e:
        st.error(f"Error fetching market data: {str(e)}")
        
    st.markdown("---")
    
    # Platform Intelligence Analytics
    st.subheader("Platform AI Usage")
    
    # Use session state to track mock/real AI usage
    docs_processed = st.session_state.get('docs_processed', 0)
    queries = len(st.session_state.get('messages', [])) // 2  # Approximate bot responses
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Documents Analyzed (CV/NLP)", f"{docs_processed}")
    with col2:
        st.metric("AI Assistant Queries", f"{queries}")
    with col3:
        st.metric("Knowledge Base Size", f"{st.session_state.vector_store.index.ntotal if 'vector_store' in st.session_state else 0} chunks")


def input_data_page():
    """User input data page"""
    st.title("📝 Financial Data Input")
    
    # Initialize goals in session state if not exists
    if 'goals' not in st.session_state:
        st.session_state['goals'] = []
    
    # Financial Goals Section (Outside of form)
    st.subheader("Financial Goals (Optional)")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        goal_description = st.text_input("Goal Description", key="goal_desc")
    with col2:
        goal_amount = st.number_input("Target Amount ($)", min_value=0, value=0, step=1000, key="goal_amount")
    with col3:
        goal_timeframe = st.number_input("Timeframe (years)", min_value=1, max_value=50, value=5, key="goal_timeframe")
    
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("Add Goal"):
            if goal_description and goal_amount > 0:
                st.session_state['goals'].append({
                    "description": goal_description,
                    "amount": goal_amount,
                    "timeframe": goal_timeframe
                })
                st.success(f"Added goal: {goal_description}")
                st.rerun()
            else:
                st.warning("Please enter both description and amount")
    
    # Display current goals
    if st.session_state['goals']:
        st.write("**Current Goals:**")
        for i, goal in enumerate(st.session_state['goals']):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"{i+1}. {goal['description']} - ${goal['amount']:,} in {goal['timeframe']} years")
            with col2:
                if st.button("Remove", key=f"remove_{i}"):
                    st.session_state['goals'].pop(i)
                    st.rerun()
    
    st.markdown("---")
    
    # Main form for financial data
    with st.form("financial_data_form"):
        st.subheader("Personal Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            age = st.number_input("Age", min_value=18, max_value=100, value=30)
            income = st.number_input("Annual Income ($)", min_value=0, value=50000, step=1000)
        
        with col2:
            expenses = st.number_input("Annual Expenses ($)", min_value=0, value=30000, step=1000)
            savings = st.number_input("Current Savings ($)", min_value=0, value=10000, step=1000)
        
        st.subheader("Risk Assessment")
        
        risk_tolerance = st.select_slider(
            "Risk Tolerance",
            options=["Conservative", "Moderate", "Aggressive"],
            value="Moderate"
        )
        
        submitted = st.form_submit_button("Analyze My Profile")
        
        if submitted:
            # Convert risk tolerance to numeric
            risk_mapping = {"Conservative": 0.2, "Moderate": 0.5, "Aggressive": 0.8}
            risk_score = risk_mapping[risk_tolerance]
            
            # Store user data
            user_data = {
                'age': age,
                'income': income,
                'expenses': expenses,
                'savings': savings,
                'risk_tolerance': risk_score,
                'goals': st.session_state['goals']
            }
            
            st.session_state['user_data'] = user_data
            
            # Perform analysis
            analyzer = FinancialAnalyzer()
            analysis_result = analyzer.analyze_user_profile(user_data)
            allocation_data = analyzer.calculate_investment_allocation(user_data, analysis_result)
            advice_data = analyzer.generate_advice_report(user_data, analysis_result, allocation_data, {})
            
            # Store results
            st.session_state['analysis_result'] = analysis_result
            st.session_state['allocation_data'] = allocation_data
            st.session_state['advice_data'] = advice_data
            
            st.success("Analysis complete! Check the 'Analysis' tab for detailed results.")
            st.rerun()

def analysis_page():
    """Analysis and recommendations page"""
    st.title("📈 Investment Analysis")
    
    if not st.session_state.get('user_data'):
        st.warning("Please input your financial data first.")
        return
    
    user_data = st.session_state['user_data']
    analysis_result = st.session_state.get('analysis_result', {})
    allocation_data = st.session_state.get('allocation_data', {})
    advice_data = st.session_state.get('advice_data', {})
    
    # Initialize visualizer
    visualizer = InvestmentVisualizer()
    
    # Analysis summary
    st.subheader("Analysis Summary")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info(f"**Risk Category:** {analysis_result.get('risk_category', 'N/A').title()}")
        st.info(f"**Risk Score:** {analysis_result.get('risk_score', 0):.2f}")
    
    with col2:
        st.success(f"**Expected Return:** {analysis_result.get('expected_return', 0):.1%}")
        st.success(f"**Investable Amount:** ${user_data.get('savings', 0) * 0.8:,.0f}")
    
    st.markdown("---")
    
    # Investment allocation
    st.subheader("Recommended Investment Allocation")
    
    if allocation_data and len(allocation_data) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = visualizer.create_pie_chart(allocation_data)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Allocation table
            try:
                # Use advice_data for detailed breakdown if available
                if advice_data and 'investment_breakdown' in advice_data:
                    table_data = advice_data['investment_breakdown']
                    allocation_df = pd.DataFrame([
                        {
                            'Category': data.get('description', category.replace('_', ' ').title()),
                            'Percentage': f"{data['percentage']:.1f}%",
                            'Amount': f"${data['amount']:,.0f}",
                            'Description': data.get('description', 'N/A')
                        }
                        for category, data in table_data.items()
                    ])
                else:
                    # Fallback to allocation_data if advice_data is missing
                    allocation_df = pd.DataFrame([
                        {
                            'Category': category.replace('_', ' ').title(),
                            'Percentage': f"{percentage*100:.1f}%",
                            'Amount': "N/A",
                            'Description': "N/A"
                        }
                        for category, percentage in allocation_data.items()
                        if percentage > 0
                    ])
                
                if not allocation_df.empty:
                    st.dataframe(allocation_df, use_container_width=True)
                else:
                    st.info("No allocation data available.")
            except Exception as e:
                st.error(f"Error displaying allocation data: {str(e)}")
    else:
        st.write(f"Debug: allocation_data is empty or None. Type: {type(allocation_data)}")
        st.info("No allocation data available. Please complete the analysis in the 'Input Data' tab first.")
        # Show empty pie chart
        fig = visualizer.create_pie_chart({})
        st.plotly_chart(fig, use_container_width=True)
    
    # Recommendations
    if advice_data:
        st.subheader("Personalized Recommendations")
        
        # Check for AI Analysis
        if advice_data.get('ai_analysis'):
            st.markdown("### 🤖 AI Financial Advisor")
            st.markdown(advice_data['ai_analysis'])
            st.markdown("---")
            st.caption("AI-generated advice based on your profile and goals.")
        else:
            # Fallback to rule-based
            st.write(advice_data.get('summary', 'No summary available.'))
            
            st.write("**Key Recommendations:**")
            for i, recommendation in enumerate(advice_data.get('recommendations', []), 1):
                st.write(f"{i}. {recommendation}")
    
    # Additional visualizations
    st.subheader("Additional Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = visualizer.create_age_risk_analysis(user_data, analysis_result)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = visualizer.create_income_allocation_chart(user_data, allocation_data)
        st.plotly_chart(fig, use_container_width=True)
    
    # Goals timeline
    if user_data.get('goals'):
        st.subheader("Goal Achievement Timeline")
        fig = visualizer.create_goal_timeline(user_data, analysis_result)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

def reports_page():
    """Reports and export page"""
    st.title("📋 Reports & Export")
    
    if not st.session_state.get('user_data'):
        st.warning("Please complete the analysis first.")
        return
    
    user_data = st.session_state['user_data']
    analysis_result = st.session_state.get('analysis_result', {})
    allocation_data = st.session_state.get('allocation_data', {})
    advice_data = st.session_state.get('advice_data', {})
    
    # Generate market data for report
    analyzer = FinancialAnalyzer()
    symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'BTC-USD', 'ETH-USD']
    
    try:
        market_data = analyzer.get_market_data(symbols)
    except:
        market_data = {}
    
    # PDF Generation
    st.subheader("Export Reports")
    
    pdf_generator = PDFGenerator()
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📄 Generate Full Report (PDF)"):
            try:
                pdf_content = pdf_generator.generate_investment_report(
                    user_data, analysis_result, allocation_data, advice_data, market_data
                )
                
                st.download_button(
                    label="Download Full Report",
                    data=pdf_content,
                    file_name=f"investment_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf"
                )
                st.success("Full report generated successfully!")
            except Exception as e:
                st.error(f"Error generating report: {str(e)}")
    
    with col2:
        if st.button("📋 Generate Quick Summary (PDF)"):
            try:
                pdf_content = pdf_generator.generate_simple_report(
                    user_data, analysis_result, allocation_data
                )
                
                st.download_button(
                    label="Download Quick Summary",
                    data=pdf_content,
                    file_name=f"quick_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf"
                )
                st.success("Quick summary generated successfully!")
            except Exception as e:
                st.error(f"Error generating summary: {str(e)}")
    
    # Session management
    st.subheader("Session Management")
    
    auth_manager = AuthManager()
    user_id = st.session_state.get('user_id')
    
    if user_id:
        # Save current session
        if st.button("💾 Save Current Session"):
            session_data = {
                'user_data': user_data,
                'analysis_result': analysis_result,
                'allocation_data': allocation_data,
                'advice_data': advice_data,
                'timestamp': datetime.now().isoformat()
            }
            
            if auth_manager.save_session(user_id, session_data):
                st.success("Session saved successfully!")
            else:
                st.error("Failed to save session.")
        
        # Load previous sessions
        st.write("**Previous Sessions:**")
        sessions = auth_manager.get_user_sessions(user_id)
        
        if sessions:
            for session in sessions[:5]:  # Show last 5 sessions
                session_data = session[1]
                timestamp = session[2]
                
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.write(f"Session from {timestamp}")
                
                with col2:
                    if st.button(f"Load", key=f"load_{session[0]}"):
                        try:
                            data = json.loads(session_data)
                            st.session_state['user_data'] = data.get('user_data', {})
                            st.session_state['analysis_result'] = data.get('analysis_result', {})
                            st.session_state['allocation_data'] = data.get('allocation_data', {})
                            st.session_state['advice_data'] = data.get('advice_data', {})
                            st.success("Session loaded!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to load session: {str(e)}")
                
                with col3:
                    if st.button(f"Delete", key=f"delete_{session[0]}"):
                        if auth_manager.delete_session(session[0]):
                            st.success("Session deleted!")
                            st.rerun()
                        else:
                            st.error("Failed to delete session.")
        else:
            st.write("No previous sessions found.")

def settings_page():
    """Settings and configuration page"""
    st.title("⚙️ Settings")
    
    st.subheader("User Preferences")
    
    # Theme selection
    theme = st.selectbox("Theme", ["Light", "Dark", "Auto"])
    
    # Notification preferences
    st.subheader("Notifications")
    email_notifications = st.checkbox("Email notifications", value=True)
    market_alerts = st.checkbox("Market alerts", value=False)
    
    # Data preferences
    st.subheader("Data Preferences")
    auto_refresh = st.checkbox("Auto-refresh market data", value=True)
    refresh_interval = st.slider("Refresh interval (minutes)", 1, 60, 5)
    
    # Save settings
    if st.button("Save Settings"):
        st.success("Settings saved successfully!")
    
    st.markdown("---")
    
    # About section
    st.subheader("About")
    st.write("**AI-Driven Investment Advisor v1.0**")
    st.write("Built with Python, Streamlit, and Machine Learning")
    st.write("For educational and informational purposes only.")
    
    # Disclaimer
    st.subheader("Disclaimer")
    st.warning("""
    This application is for educational purposes only and should not be considered as professional financial advice. 
    Always consult with qualified financial advisors before making investment decisions.
    """)

def scanner_page():
    st.title("🧾 Payment Slip Scanner")
    st.markdown("Upload a payment slip, receipt, or bank statement to auto-extract financial data.")
    
    uploaded_file = st.file_uploader("Choose an image file", type=["png", "jpg", "jpeg"], accept_multiple_files=False)
    
    if uploaded_file is not None:
        if uploaded_file.size > 10 * 1024 * 1024:
            st.error("File size exceeds 10MB limit.")
            return
            
        st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)
        
        if st.button("Extract Data"):
            with st.spinner("Processing image with Computer Vision..."):
                scanner = PaymentSlipScanner()
                bytes_data = uploaded_file.getvalue()
                result = scanner.process_image(bytes_data)
                
            if "error" in result:
                st.error(result["error"])
            else:
                st.success("Extraction Complete!")
                st.json(result)
                
                # Option to add to goals or expenses
                if result['amount'] > 0:
                    if st.button(f"Add ${result['amount']} to Annual Expenses"):
                        if 'user_data' in st.session_state and 'expenses' in st.session_state['user_data']:
                            st.session_state['user_data']['expenses'] += result['amount']
                            st.success("Added to expenses! Return to 'Input Data' to see changes.")
                        else:
                            st.warning("Please initialize your financial profile in 'Input Data' first.")

def document_intel_page():
    st.title("📄 Document Intelligence")
    st.markdown("Analyze financial contracts, reports, or logs for key entities using NLP.")
    
    text_input = st.text_area("Paste document text here:", height=200)
    uploaded_file = st.file_uploader("Or upload a text document", type=["txt"])
    
    if uploaded_file is not None:
        if uploaded_file.size > 10 * 1024 * 1024:
            st.error("File size exceeds 10MB limit.")
            return
        text_input = uploaded_file.getvalue().decode("utf-8")
        st.text_area("File Content", text_input, height=150)
        
    if st.button("Analyze Document"):
        if not text_input:
            st.warning("Please provide text to analyze.")
            return
            
        with st.spinner("Extracting entities with NLP..."):
            extractor = DocumentExtractor()
            result = extractor.process_document(text_input)
            
        if result.get("error"):
            st.error(result["error"])
        else:
            st.subheader("Summary")
            st.write(result["summary"])
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write("**Organizations**")
                for org in result["organizations"]:
                    st.write(f"- {org}")
            with col2:
                st.write("**Monetary Values**")
                for m in result["money"]:
                    st.write(f"- {m}")
            with col3:
                st.write("**Dates**")
                for d in result["dates"]:
                    st.write(f"- {d}")

            if result["account_numbers"]:
                st.write("**Detected Account Numbers:**")
                st.write(", ".join(result["account_numbers"]))

def ai_assistant_page():
    st.title("💬 Generative AI Financial Assistant")
    st.markdown("Ask questions about your portfolio, upload documents to query against, and get AI insights.")
    
    # Initialize chat history and vector store in session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "vector_store" not in st.session_state:
        st.session_state.vector_store = VectorStore()
        
    # Document upload for RAG
    with st.expander("📚 Add Knowledge Base (RAG)"):
        uploaded_doc = st.file_uploader("Upload a text document to use as context", type=["txt"])
        if uploaded_doc and st.button("Process Document for Chat"):
            if uploaded_doc.size > 10 * 1024 * 1024:
                st.error("File size exceeds 10MB limit.")
            else:
                with st.spinner("Chunking and Embedding document..."):
                    text = uploaded_doc.getvalue().decode("utf-8")
                    chunks_added = st.session_state.vector_store.add_documents(text, source_info=uploaded_doc.name)
                    st.success(f"Added {chunks_added} chunks to Vector Knowledge Base!")
                    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
    # Chat input
    if prompt := st.chat_input("What is your financial question?"):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
            
        # Assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                chatbot = AssistantChatbot(vector_store=st.session_state.vector_store)
                user_context = st.session_state.get('user_data', {})
                response = chatbot.ask(prompt, user_context=user_context)
                st.markdown(response)
        
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})

if __name__ == "__main__":
    main()
