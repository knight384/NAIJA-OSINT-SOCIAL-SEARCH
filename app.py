import streamlit as st
import pandas as pd
import plotly.express as px
import time
from urllib.parse import quote
import re

# Import our backend modules
from config import Config
from platforms import get_platforms
from utils import create_session
from browser import setup_driver
from search_engine import perform_search
from ai_summary import generate_summary
from google_dorks import get_basic_dorks, get_advanced_dorks
from logger import logger

# Page configuration
st.set_page_config(page_title="Unified Social Search Engine", layout="wide")

# Custom CSS for UI enhancements
st.markdown("""
    <style>
        .stMetric {
            background-color: #f0f2f6;
            padding: 10px;
            border-radius: 5px;
        }
    </style>
""", unsafe_allow_html=True)

# Initialize Session State
if 'username' not in st.session_state:
    st.session_state['username'] = ''
if 'selected_platforms' not in st.session_state:
    st.session_state['selected_platforms'] = []
if 'results' not in st.session_state:
    st.session_state['results'] = []
if 'logs' not in st.session_state:
    st.session_state['logs'] = []
if 'progress' not in st.session_state:
    st.session_state['progress'] = 0
if 'ai_summary' not in st.session_state:
    st.session_state['ai_summary'] = None
if 'is_searching' not in st.session_state:
    st.session_state['is_searching'] = False
if 'search_time' not in st.session_state:
    st.session_state['search_time'] = 0

@st.cache_data
def load_platforms_data():
    return get_platforms()

all_platforms = load_platforms_data()
platform_names = [p['name'] for p in all_platforms]

# Sidebar
with st.sidebar:
    st.header("Search Configuration")
    
    # Use safe fallback for keys
    default_key = Config.OPENAI_API_KEY if Config.OPENAI_API_KEY else Config.OPENROUTER_API_KEY
    api_key = st.text_input("API Key (OpenAI/OpenRouter)", value=default_key or "", type="password", help="Optional. Used for AI summaries")
    delay = st.slider("Request Delay (seconds)", min_value=0.1, max_value=5.0, value=Config.DEFAULT_DELAY, step=0.1)
    
    st.subheader("Platforms")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Select All", use_container_width=True):
            st.session_state['selected_platforms'] = platform_names
    with col2:
        if st.button("Clear All", use_container_width=True):
            st.session_state['selected_platforms'] = []
            
    selected_platform_names = st.multiselect(
        "Select Platforms",
        options=platform_names,
        default=st.session_state['selected_platforms'] if st.session_state['selected_platforms'] else platform_names
    )
    st.session_state['selected_platforms'] = selected_platform_names
    
    start_search = st.button("🚀 Start Search", type="primary", use_container_width=True, disabled=st.session_state['is_searching'])

# Main Content
st.title("🔍 Unified Social Search Engine")
st.markdown("Easily search for usernames across multiple social media platforms, visualize your results, and generate AI-powered insights.")

def is_valid_username(uname):
    if not uname or uname.isspace():
        return False, "Username cannot be empty or whitespace."
    if len(uname) > 50:
        return False, "Username is too long (max 50 characters)."
    # Basic validation allowing alphanumeric, underscore, dots, and hyphens
    if not re.match(r'^[\w\.\-]+$', uname):
        return False, "Username contains invalid special characters."
    return True, ""

# Perform Search Logic
if start_search:
    is_valid, err_msg = is_valid_username(username)
    if not is_valid:
        st.error(err_msg)
    elif not selected_platform_names:
        st.error("Please select at least one platform.")
    else:
        logger.info(f"Application started. Search request for '{username}'")
        
        # Reset state for new search to avoid stale data
        st.session_state['username'] = username
        st.session_state['results'] = []
        st.session_state['logs'] = [f"[{time.strftime('%H:%M:%S')}] Application started. Search request for '{username}'"]
        st.session_state['ai_summary'] = None
        st.session_state['is_searching'] = True
        st.session_state['progress'] = 0
        
        platforms_to_search = [p for p in all_platforms if p['name'] in selected_platform_names]
        
        start_time = time.time()
        
        try:
            # Setup drivers and sessions
            logger.info("Initializing browser and session...")
            session = create_session()
            driver = setup_driver()
            
            # Placeholders for live updates
            status_text = st.empty()
            progress_bar = st.progress(0)
            
            with st.expander("Live Search Logs", expanded=True):
                log_container = st.empty()
                log_container.code("\n".join(st.session_state['logs']))
            
            # Define callbacks that update placeholders
            def on_progress(current, total, platform_name):
                pct = current / total
                progress_bar.progress(pct)
                status_text.text(f"Checking {platform_name} ({current}/{total})...")
                logger.info(f"Platform started: {platform_name}")
                
            def on_result(platform, status, url, last_updated):
                st.session_state['logs'].append(f"[{time.strftime('%H:%M:%S')}] {platform}: {status}")
                log_container.code("\n".join(st.session_state['logs'][-15:]))
                if status == 'Found' or status == 'Not Found':
                    logger.info(f"Platform completed: {platform} - {status}")
                else:
                    logger.error(f"Platform failed: {platform} - {status}")
                
            def on_complete(results):
                for r in results:
                    plat_info = next((p for p in all_platforms if p['name'] == r['platform']), None)
                    r['method'] = plat_info['method'] if plat_info else 'Unknown'
                
                st.session_state['results'] = results
                st.session_state['is_searching'] = False
                progress_bar.progress(1.0)
                status_text.text("Search Completed!")
                logger.info("Search finished.")
                
            # Run the search
            results = perform_search(
                username=username,
                platforms=platforms_to_search,
                session=session,
                driver=driver,
                delay_time=delay,
                progress_callback=on_progress,
                result_callback=on_result,
                completion_callback=on_complete
            )
            
            end_time = time.time()
            st.session_state['search_time'] = end_time - start_time
            logger.info(f"Search duration: {st.session_state['search_time']:.2f}s")
            
            # Generate AI Summary if requested
            if api_key:
                logger.info("AI started.")
                with st.spinner("Generating AI Summary..."):
                    try:
                        st.session_state['ai_summary'] = generate_summary(username, results, api_key)
                        logger.info("AI completed.")
                    except Exception as ai_e:
                        logger.error(f"AI failed: {ai_e}")
                        st.session_state['ai_summary'] = f"Error generating summary: {str(ai_e)}"
                        st.error(f"**Module:** ai_summary.py\n\n**Function:** generate_summary\n\n**Root cause:** {str(ai_e)}\n\n**Recommended fix:** Verify your API key is correct and not rate-limited.")
            
        except Exception as e:
            logger.error(f"Unhandled exception in search: {e}", exc_info=True)
            st.error(f"**Module:** app.py\n\n**Function:** search_block\n\n**Root cause:** {str(e)}\n\n**Recommended fix:** Ensure network connectivity and that WebDriver dependencies are available.")
            st.session_state['is_searching'] = False
        finally:
            # Clean up
            if 'driver' in locals() and driver:
                logger.info("Browser closed.")
                driver.quit()
                
            # Force a rerun to render the results sections cleanly
            st.rerun()

# Display Results if they exist
if st.session_state['results'] and not st.session_state.get('is_searching', False):
    results = st.session_state['results']
    
    # Calculate Metrics
    total_searched = len(results)
    found = sum(1 for r in results if r['status'] == 'Found')
    not_found = sum(1 for r in results if r['status'] == 'Not Found')
    errors = sum(1 for r in results if r['status'] == 'Error')
    success_rate = f"{(found / total_searched * 100):.1f}%" if total_searched > 0 else "0%"
    avg_time = st.session_state['search_time'] / total_searched if total_searched > 0 else 0
    
    logger.info(f"Performance: Avg platform response time: {avg_time:.2f}s, Successful platforms: {found + not_found}, Failed platforms: {errors}")
    
    # Top Metrics
    st.subheader("Search Statistics")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Total Platforms", total_searched)
    m2.metric("Profiles Found", found)
    m3.metric("Not Found", not_found)
    m4.metric("Errors", errors)
    m5.metric("Success Rate", success_rate)
    
    st.divider()
    
    # AI Summary Container
    if st.session_state['ai_summary']:
        st.subheader("🤖 AI Summary")
        with st.container(border=True):
            st.markdown(st.session_state['ai_summary'])
        st.divider()
    
    # DataFrame and Visual Analytics in Tabs
    tab1, tab2, tab3 = st.tabs(["Data Table", "Visual Analytics", "Google Dorks"])
    
    df = pd.DataFrame(results)
    
    with tab1:
        # Filtering
        col1, col2 = st.columns(2)
        with col1:
            status_filter = st.selectbox("Filter by Status", ["All", "Found", "Not Found", "Error"])
        with col2:
            search_filter = st.text_input("Search in Results")
            
        filtered_df = df.copy()
        if status_filter != "All":
            filtered_df = filtered_df[filtered_df['status'] == status_filter]
        if search_filter:
            # Case insensitive search across all columns
            mask = filtered_df.astype(str).apply(lambda x: x.str.contains(search_filter, case=False)).any(axis=1)
            filtered_df = filtered_df[mask]
            
        # Select specific columns to display
        if not filtered_df.empty:
            display_df = filtered_df[['platform', 'status', 'url', 'method', 'last_updated']].copy()
            display_df.rename(columns={
                'platform': 'Platform', 
                'status': 'Status', 
                'url': 'Profile URL', 
                'method': 'Method Used',
                'last_updated': 'Notes/Last Updated'
            }, inplace=True)
            
            st.dataframe(display_df, use_container_width=True, hide_index=True)
            
            # CSV Export
            csv = display_df.to_csv(index=False).encode('utf-8')
            if st.download_button(
                label="Download Results as CSV",
                data=csv,
                file_name=f"osint_results_{st.session_state['username']}.csv",
                mime="text/csv",
            ):
                logger.info("CSV export downloaded.")
        else:
            st.info("No results match the current filters.")
        
    with tab2:
        if not df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                # Pie Chart
                status_counts = df['status'].value_counts().reset_index()
                status_counts.columns = ['Status', 'Count']
                fig_pie = px.pie(status_counts, values='Count', names='Status', title="Results by Status",
                                 color='Status', color_discrete_map={'Found':'#00cc96', 'Not Found':'#ef553b', 'Error':'#ab63fa'})
                st.plotly_chart(fig_pie, use_container_width=True)
                
            with col2:
                # Bar Chart
                fig_bar = px.histogram(df, x='platform', color='status', title="Status by Platform",
                                      color_discrete_map={'Found':'#00cc96', 'Not Found':'#ef553b', 'Error':'#ab63fa'})
                fig_bar.update_layout(xaxis_title="Platform", yaxis_title="Count")
                st.plotly_chart(fig_bar, use_container_width=True)

    with tab3:
        current_user = st.session_state['username']
        st.markdown(f"Google Dorks for **{current_user}**")
        
        dork_tab1, dork_tab2 = st.tabs(["Basic Dorks", "Advanced Dorks"])
        
        with dork_tab1:
            basic_dorks = get_basic_dorks(current_user)
            for dork in basic_dorks:
                st.code(dork, language="text")
                
        with dork_tab2:
            advanced_dorks = get_advanced_dorks(current_user)
            for desc, dork in advanced_dorks:
                st.markdown(f"**{desc}**")
                st.code(dork, language="text")
else:
    if not st.session_state.get('is_searching', False):
        st.info("👈 Please enter a username and select platforms in the sidebar to begin.")
