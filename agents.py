from crewai import Agent
from crewai_tools import ScrapeWebsiteTool, FileWriterTool, TXTSearchTool
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize tools
scrape_tool = ScrapeWebsiteTool()
file_writer_tool = FileWriterTool()
txt_search_tool = TXTSearchTool()

# Web Scraper Agent
web_scraper = Agent(
    role='Web Content Scraper',
    goal='Scrape and extract content from websites efficiently',
    backstory="""You are an expert web scraper who specializes in extracting 
    clean, relevant content from websites. You understand how to navigate 
    different website structures and extract meaningful information.""",
    tools=[scrape_tool],
    verbose=True,
    llm="gemini/gemini-2.5-flash"
)

# Content Analyzer Agent
content_analyzer = Agent(
    role='Content Analyzer and Writer',
    goal='Analyze scraped content and save it in organized formats',
    backstory="""You are a skilled content analyst who can process raw web content,
    clean it up, organize it logically, and save it in well-structured formats.
    You excel at identifying key information and presenting it clearly.""",
    tools=[file_writer_tool],
    verbose=True,
    llm="gemini/gemini-2.5-flash"
)

# Search Specialist Agent
search_specialist = Agent(
    role='Content Search Specialist',
    goal='Search through saved content to find relevant information',
    backstory="""You are a search expert who can quickly find relevant information
    from large amounts of text content. You understand context and can identify
    the most pertinent information based on user queries.""",
    tools=[txt_search_tool],
    verbose=True,
    llm="gemini/gemini-2.5-flash"
)

