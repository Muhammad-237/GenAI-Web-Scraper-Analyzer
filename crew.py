from crewai import Crew, Process
from agents import web_scraper, content_analyzer, search_specialist
from tasks import create_scraping_task, create_analysis_task, create_search_task
import os
from datetime import datetime

class WebSearchCrew:
    def __init__(self):
        self.scraped_content_dir = "scraped_content"
        # Create directory if it doesn't exist
        if not os.path.exists(self.scraped_content_dir):
            os.makedirs(self.scraped_content_dir)
    
    def scrape_and_save(self, url):
        """Scrape a website and save the content"""
        try:
            # Generate filename based on URL and timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            domain = url.replace("https://", "").replace("http://", "").replace("/", "_")
            filename = f"{self.scraped_content_dir}/{domain}_{timestamp}.txt"
            
            # Create tasks
            scraping_task = create_scraping_task(url)
            analysis_task = create_analysis_task(filename)
            
            # Create crew for scraping and saving
            crew = Crew(
                agents=[web_scraper, content_analyzer],
                tasks=[scraping_task, analysis_task],
                process=Process.sequential,
                verbose=True
            )
            
            # Execute the crew
            result = crew.kickoff()
            
            return {
                "success": True,
                "message": f"Successfully scraped and saved content from {url}",
                "filename": filename,
                "result": str(result)
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Error scraping {url}: {str(e)}",
                "filename": None,
                "result": None
            }
    
    def search_content(self, query):
        """Search through saved content"""
        try:
            # Create search task
            search_task = create_search_task(query, self.scraped_content_dir)
            
            # Create crew for searching
            crew = Crew(
                agents=[search_specialist],
                tasks=[search_task],
                process=Process.sequential,
                verbose=True
            )
            
            # Execute the crew
            result = crew.kickoff()
            
            return {
                "success": True,
                "message": f"Search completed for query: {query}",
                "result": str(result)
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Error searching for '{query}': {str(e)}",
                "result": None
            }
    
    def get_saved_files(self):
        """Get list of saved content files"""
        try:
            files = []
            if os.path.exists(self.scraped_content_dir):
                for filename in os.listdir(self.scraped_content_dir):
                    if filename.endswith('.txt'):
                        filepath = os.path.join(self.scraped_content_dir, filename)
                        file_size = os.path.getsize(filepath)
                        files.append({
                            "name": filename,
                            "size": file_size,
                            "path": filepath
                        })
            return files
        except Exception as e:
            return []

