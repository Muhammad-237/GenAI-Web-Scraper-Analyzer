from crewai import Task
from agents import web_scraper, content_analyzer, search_specialist

def create_scraping_task(url):
    """Create a task for scraping website content"""
    return Task(
        description=f"""
        Scrape the content from the website: {url}
        
        Your task is to:
        1. Access the website and extract all relevant text content
        2. Clean up the content by removing unnecessary elements like navigation, ads, etc.
        3. Focus on the main content of the page
        4. Return the scraped content in a clean, readable format
        
        Make sure to handle any errors gracefully and provide meaningful feedback.
        """,
        agent=web_scraper,
        expected_output="Clean, well-formatted text content from the specified website"
    )

def create_analysis_task(filename):
    """Create a task for analyzing and saving content"""
    return Task(
        description=f"""
        Take the scraped content from the previous task and analyze it for key information.
        
        Your task is to:
        1. Review the scraped content thoroughly
        2. Organize the content into logical sections
        3. Extract key points, headings, and important information
        4. Save the organized content to a file named: {filename}
        5. Ensure the saved content is well-structured and easy to read
        
        The file should contain:
        - A clear title/header
        - Well-organized sections
        - Key information highlighted
        - Clean formatting
        """,
        agent=content_analyzer,
        expected_output=f"Well-organized content saved to {filename} with clear structure and key information highlighted"
    )

def create_search_task(query, search_directory):
    """Create a task for searching through saved content"""
    return Task(
        description=f"""
        Search through the saved content files in the directory: {search_directory}
        to find information related to the query: "{query}"
        
        Your task is to:
        1. Search through all text files in the specified directory
        2. Find content that matches or relates to the search query
        3. Extract relevant passages and context
        4. Rank the results by relevance
        5. Provide a comprehensive summary of findings
        
        Focus on:
        - Direct matches to the query
        - Related concepts and topics
        - Context around the matches
        - Clear presentation of results
        """,
        agent=search_specialist,
        expected_output="Comprehensive search results with relevant passages, context, and a summary of findings related to the query"
    )

