# CrewAI Multi-Agent Web Search Tool

A powerful web scraping and content search application built with CrewAI, featuring multiple specialized agents and a user-friendly Streamlit interface.

## Features

- **Multi-Agent System**: Three specialized agents working together:
  - **Web Scraper Agent**: Extracts clean content from websites
  - **Content Analyzer Agent**: Organizes and saves content in structured formats
  - **Search Specialist Agent**: Searches through saved content intelligently

- **Built-in Tools Integration**:
  - `ScrapeWebsiteTool`: For web content extraction
  - `FileWriterTool`: For saving organized content
  - `TXTSearchTool`: For searching through saved files

- **Streamlit Web Interface**: Easy-to-use web interface with:
  - Website scraping functionality
  - Content search capabilities
  - File management system

## Setup Instructions

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Key**:
   - Edit the `.env` file
   - Replace `your_gemini_api_key_here` with your actual Google Gemini API key:
     ```
     GOOGLE_API_KEY=your_actual_gemini_api_key_here
     ```

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

## How to Use

### 1. Scrape Website Content
- Navigate to the "Scrape Website" page
- Enter a website URL
- Click "Scrape Website" to extract and save content
- The agents will work together to scrape, analyze, and save the content

### 2. Search Saved Content
- Go to the "Search Content" page
- Enter your search query
- Click "Search Content" to find relevant information
- The search agent will analyze all saved files and return relevant results

### 3. View Saved Files
- Visit the "View Saved Files" page
- See all your scraped content files
- View file details and content

## Project Structure

```
crewai_web_search/
├── app.py              # Main Streamlit application
├── agents.py           # Agent definitions
├── tasks.py            # Task definitions
├── crew.py             # Crew orchestration
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (API keys)
├── README.md          # This file
└── scraped_content/   # Directory for saved content (created automatically)
```

## Technical Details

- **LLM**: Uses Google Gemini-2.5-flash for all agent operations
- **Framework**: Built with CrewAI for multi-agent orchestration
- **Interface**: Streamlit for the web interface
- **Tools**: Uses CrewAI's built-in tools for web scraping, file operations, and text search

## Requirements

- Python 3.7+
- Google Gemini API key
- Internet connection for web scraping

## Notes

- All scraped content is saved locally in the `scraped_content/` directory
- Files are automatically named with timestamps and domain information
- The application handles errors gracefully and provides user feedback
- All agent operations are logged for transparency

