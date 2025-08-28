# app.py
import os
import re
import time
from pathlib import Path

import streamlit as st
from crewai import Agent, Task, Crew, Process, LLM
from langchain_google_genai import ChatGoogleGenerativeAI
from crewai_tools import ScrapeWebsiteTool, FileWriterTool

# --- Configuration ---
# Set page config first
st.set_page_config(
    page_title="GenAI Web Scraper & Analyzer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize session state for file management
if 'files' not in st.session_state:
    st.session_state.files = []

# --- LLM and API Key Management ---
# Best practice: Use Streamlit secrets for API keys
try:
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except (FileNotFoundError, KeyError):
    # Fallback for local development if secrets.toml doesn't exist
    GEMINI_API_KEY = "AIzaSyDkcniQhdsN5SKeSPxpesVgDqNON0HBLSk" # IMPORTANT: Replace with your actual key or use secrets

# Configure CrewAI LLM for Gemini
# Using a more standard way to initialize the LLM for CrewAI
llm = LLM(
    model="gemini/gemini-2.0-flash",
    temperature=0.7,
)

# --- Tools ---
scrape_tool = ScrapeWebsiteTool()
file_writer_tool = FileWriterTool()

# --- Workspace Setup ---
WORKSPACE_DIR = Path("workspace")
WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)

# --- Helper Functions ---
def url_to_filename(url: str) -> str:
    """Sanitizes a URL to create a valid filename."""
    if not url:
        return f"page_{int(time.time())}"
    # Remove protocol and trailing slashes
    base = url.strip().lower().replace("https://", "").replace("http://", "").rstrip("/")
    # Replace invalid characters with underscores
    sanitized = re.sub(r'[^a-zA-Z0-9_-]+', '_', base)
    return sanitized or f"page_{int(time.time())}"

def refresh_file_list():
    """Scans the workspace directory and updates the session state."""
    st.session_state.files = sorted(
        [p for p in WORKSPACE_DIR.iterdir() if p.is_file()],
        key=os.path.getmtime,
        reverse=True
    )

# --- Agent Definitions ---
scraper_agent = Agent(
    role="Expert Web Scraper",
    goal="Accurately scrape the content of a given webpage.",
    backstory=(
        "You are a meticulous web scraper. You use your tools to extract clean, "
        "readable text from any website, preparing it for further processing."
    ),
    tools=[scrape_tool],
    allow_delegation=False,
    llm=llm,
    verbose=True,
)

summarizer_agent = Agent(
    role="Content Summarization Specialist",
    goal="Create a concise, easy-to-read summary of the scraped web content.",
    backstory=(
        "You are an expert summarizer who can distill large amounts of text into "
        "the most important bullet points, making it easy for anyone to understand the core message."
    ),
    allow_delegation=False,
    llm=llm,
    verbose=True,
)

analyzer_agent = Agent(
    role="Senior Content Analyst",
    goal="Analyze the scraped content to identify key themes, topics, and sentiment.",
    backstory=(
        "As a seasoned analyst, you have a knack for identifying patterns and insights. "
        "You read through content and provide a high-level analysis of its main themes and overall tone."
    ),
    allow_delegation=False,
    llm=llm,
    verbose=True,
)

archivist_agent = Agent(
    role="File Organization Archivist",
    goal="Save the processed content (scraped text, summary, and analysis) into a well-structured file.",
    backstory=(
        "You are a digital archivist, obsessed with organization. You take the final content "
        "and save it to a specified file, ensuring it's formatted neatly for future reference."
    ),
    tools=[file_writer_tool],
    allow_delegation=False,
    llm=llm,
    verbose=True,
)


# --- Streamlit UI ---

# --- Sidebar ---
with st.sidebar:
    st.image("https://avatars.githubusercontent.com/u/133129331?s=280&v=4", width=100)
    st.title("Scraper Controls")
    st.markdown("Enter the details for the scraping job below.")

    url = st.text_input("🔗 Webpage URL", placeholder="https://example.com")
    output_format = st.radio("📄 Output Format", ["Markdown (.md)", "Text (.txt)"], index=0)
    file_ext = ".md" if output_format == "Markdown (.md)" else ".txt"
    
    suggested_filename = url_to_filename(url)
    custom_fn = st.text_input("📝 Custom Filename (optional)", placeholder=suggested_filename)

    run_button = st.button("🚀 Scrape, Analyze & Save", type="primary", use_container_width=True)

# --- Main Content Area ---
st.title("🤖 GenAI Web Scraper & Analyzer")
st.markdown("Powered by **CrewAI** and **Gemini 2.0 Flash**. This tool scrapes a webpage, summarizes its content, performs a basic analysis, and saves the result.")

if run_button:
    if not url or not url.startswith("http"):
        st.error("❌ Please enter a valid URL (e.g., https://example.com).")
    elif GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        st.error("🚨 Please add your Gemini API Key in the script or via st.secrets.")
    else:
        fname_base = custom_fn.strip() or suggested_filename
        fname = fname_base + file_ext
        out_path = WORKSPACE_DIR / fname

        # --- Task Definitions ---
        scrape_task = Task(
            description=f"Scrape the website: {url}. Focus on extracting the main content.",
            expected_output="A string containing the clean, scraped text from the webpage.",
            agent=scraper_agent,
            tools=[scrape_tool],
        )

        summarize_task = Task(
            description="Summarize the scraped content into 3-5 key bullet points.",
            expected_output="A concise summary as a list of bullet points.",
            agent=summarizer_agent,
            context=[scrape_task],
        )

        analyze_task = Task(
            description="Analyze the scraped content for key themes and overall sentiment.",
            expected_output="A short paragraph analyzing the content's main topics and tone.",
            agent=analyzer_agent,
            context=[scrape_task],
        )
        
        # This task now combines all the outputs into one formatted string
        save_task = Task(
            description=f"Combine the scraped text, summary, and analysis, then save it to the file: '{fname}'.",
            expected_output=f"The final content successfully written to '{fname}'.",
            agent=archivist_agent,
            tools=[file_writer_tool],
            context=[scrape_task, summarize_task, analyze_task],
        )

        # --- Crew Definition & Kickoff ---
        crew = Crew(
            agents=[scraper_agent, summarizer_agent, analyzer_agent, archivist_agent],
            tasks=[scrape_task, summarize_task, analyze_task, save_task],
            process=Process.sequential,
            verbose=True,
        )

        with st.status("🚀 Running CrewAI tasks...", expanded=True) as status:
            st.write("🚀 Kicking off the crew...")
            try:
                # The kickoff returns a CrewOutput object
                result = crew.kickoff()
                
                # Access individual task outputs from the CrewOutput object
                # The tasks are executed in order, so we can access them by index
                scraped_content = str(result.tasks_output[0].raw) if len(result.tasks_output) > 0 else "No content scraped."
                summary = str(result.tasks_output[1].raw) if len(result.tasks_output) > 1 else "No summary generated."
                analysis = str(result.tasks_output[2].raw) if len(result.tasks_output) > 2 else "No analysis generated."
                
                # Format the final content based on the chosen output format
                if file_ext == ".md":
                    final_content = f"""# Scrape & Analysis Report for: {url}

## Summary
{summary}

## Analysis
{analysis}

---

## Full Scraped Content
```
{scraped_content}
```
"""
                else:  # .txt
                    final_content = f"""Scrape & Analysis Report for: {url}
=======================================

[ Summary ]
{summary}

---------------------------------------

[ Analysis ]
{analysis}

---------------------------------------

[ Full Scraped Content ]
{scraped_content}
"""
                
                # Use the file writer tool directly to save the constructed content
                file_writer_tool.run(file_path=str(out_path), text=final_content.strip())
                
                status.update(label="✅ Crew finished successfully!", state="complete")
                
                st.success(f"File '{fname}' saved successfully!")
                
                # Display the results in expanders
                with st.expander("📝 Summary", expanded=True):
                    st.markdown(summary)
                with st.expander("📊 Analysis", expanded=True):
                    st.markdown(analysis)
                with st.expander("📄 Full Scraped Text"):
                    st.text(scraped_content)
                
                # Add a download button for the newly created file
                st.download_button(
                    "⬇️ Download Full Report",
                    data=final_content.strip(),
                    file_name=fname,
                    mime="text/markdown" if file_ext == ".md" else "text/plain",
                    use_container_width=True,
                )

            except Exception as e:
                st.error(f"An error occurred: {e}")
                status.update(label=f"❌ Error: {e}", state="error")
                # Add some debug information
                st.write("Debug info:", str(e))
                if 'result' in locals():
                    st.write("Result type:", type(result))
                    st.write("Available attributes:", [attr for attr in dir(result) if not attr.startswith('_')])

        # Refresh the file list after the operation
        refresh_file_list()

# --- Workspace File Manager ---
st.divider()
st.header("🗂️ Workspace Files")

# Refresh file list on every run to catch manual deletions etc.
refresh_file_list()

if not st.session_state.files:
    st.info("No files in workspace yet. Run a job to create one.")
else:
    col1, col2, col3 = st.columns([4, 2, 1])
    col1.markdown("**Filename**")
    col2.markdown("**Last Modified**")
    col3.markdown("**Actions**")

    for i, file_path in enumerate(st.session_state.files):
        with st.container():
            c1, c2, c3 = st.columns([4, 2, 1])
            file_name = file_path.name
            last_mod_time = time.ctime(os.path.getmtime(file_path))
            
            c1.text(file_name)
            c2.text(last_mod_time)
            
            # Use unique keys for each button
            if c3.button("🗑️", key=f"del_{i}", help=f"Delete {file_name}"):
                try:
                    file_path.unlink()
                    st.toast(f"Deleted {file_name}")
                    refresh_file_list()
                    st.rerun() # Rerun to update the UI immediately
                except Exception as e:
                    st.error(f"Error deleting file: {e}")

        with st.expander(f"👀 Preview '{file_name}'"):
            try:
                content = file_path.read_text(encoding="utf-8")
                st.code(content, language="markdown" if file_path.suffix == ".md" else "text")
            except Exception as e:
                st.error(f"Could not read file: {e}")

st.caption("---")
st.caption("Built with ❤️ using CrewAI")