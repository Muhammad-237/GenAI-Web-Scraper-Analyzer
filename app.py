import streamlit as st
import os
from crew import WebSearchCrew
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="CrewAI Web Search Tool",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize the crew
@st.cache_resource
def get_crew():
    return WebSearchCrew()

def main():
    st.title("🔍 CrewAI Multi-Agent Web Search Tool")
    st.markdown("---")
    
    # Check if API key is set
    if not os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_API_KEY") == "your_gemini_api_key_here":
        st.error("⚠️ Please set your Google API key in the .env file!")
        st.info("Edit the .env file and add your Gemini API key: GOOGLE_API_KEY=your_actual_api_key")
        return
    
    crew = get_crew()
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a function:", ["Scrape Website", "Search Content", "View Saved Files"])
    
    if page == "Scrape Website":
        scrape_page(crew)
    elif page == "Search Content":
        search_page(crew)
    elif page == "View Saved Files":
        files_page(crew)

def scrape_page(crew):
    st.header("🌐 Scrape Website Content")
    st.markdown("Enter a URL to scrape and save its content using our multi-agent system.")
    
    # URL input
    url = st.text_input("Website URL:", placeholder="https://example.com")
    
    if st.button("🚀 Scrape Website", type="primary"):
        if url:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            with st.spinner("🤖 Agents are working on scraping the website..."):
                # Create progress bar
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Simulate progress updates
                for i in range(100):
                    progress_bar.progress(i + 1)
                    if i < 30:
                        status_text.text("🕷️ Web Scraper Agent: Accessing website...")
                    elif i < 70:
                        status_text.text("📝 Content Analyzer Agent: Processing content...")
                    else:
                        status_text.text("💾 Saving organized content...")
                    time.sleep(0.05)
                
                # Execute scraping
                result = crew.scrape_and_save(url)
                
                progress_bar.empty()
                status_text.empty()
                
                if result["success"]:
                    st.success(f"✅ {result['message']}")
                    st.info(f"📁 Content saved to: {result['filename']}")
                    
                    # Show result details
                    with st.expander("View Scraping Results"):
                        st.text_area("Agent Output:", result["result"], height=200)
                else:
                    st.error(f"❌ {result['message']}")
        else:
            st.warning("⚠️ Please enter a valid URL.")

def search_page(crew):
    st.header("🔍 Search Saved Content")
    st.markdown("Search through previously scraped content using our intelligent search agent.")
    
    # Search query input
    query = st.text_input("Search Query:", placeholder="Enter your search terms...")
    
    if st.button("🔎 Search Content", type="primary"):
        if query:
            with st.spinner("🤖 Search Specialist Agent is analyzing content..."):
                # Create progress bar
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Simulate progress updates
                for i in range(100):
                    progress_bar.progress(i + 1)
                    if i < 50:
                        status_text.text("🔍 Searching through saved files...")
                    else:
                        status_text.text("📊 Analyzing and ranking results...")
                    time.sleep(0.03)
                
                # Execute search
                result = crew.search_content(query)
                
                progress_bar.empty()
                status_text.empty()
                
                if result["success"]:
                    st.success(f"✅ {result['message']}")
                    
                    # Show search results
                    st.subheader("🎯 Search Results")
                    st.markdown(result["result"])
                else:
                    st.error(f"❌ {result['message']}")
        else:
            st.warning("⚠️ Please enter a search query.")

def files_page(crew):
    st.header("📁 Saved Content Files")
    st.markdown("View and manage your scraped content files.")
    
    # Get saved files
    files = crew.get_saved_files()
    
    if files:
        st.success(f"📊 Found {len(files)} saved files")
        
        # Display files in a table
        for i, file in enumerate(files):
            with st.expander(f"📄 {file['name']} ({file['size']} bytes)"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.text(f"File: {file['name']}")
                    st.text(f"Size: {file['size']} bytes")
                    st.text(f"Path: {file['path']}")
                
                with col2:
                    if st.button(f"View Content", key=f"view_{i}"):
                        try:
                            with open(file['path'], 'r', encoding='utf-8') as f:
                                content = f.read()
                            st.text_area("File Content:", content, height=300, key=f"content_{i}")
                        except Exception as e:
                            st.error(f"Error reading file: {str(e)}")
    else:
        st.info("📭 No saved files found. Start by scraping some websites!")

if __name__ == "__main__":
    main()

