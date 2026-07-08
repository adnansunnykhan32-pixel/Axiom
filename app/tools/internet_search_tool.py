"""
Internet Search Tool
====================
Searches the internet using DuckDuckGo (free, no API key needed).
Gemini uses this when it needs real-time or external information.
"""

from app.tools.base_tool import BaseTool
from duckduckgo_search import DDGS


class InternetSearchTool(BaseTool):
    """
    A tool to search the internet using DuckDuckGo.
    
    Features:
    - Free, no API key required
    - Returns top search results with titles, snippets, and URLs
    - Perfect for research, fact-checking, and current events
    """
    
    @property
    def name(self) -> str:
        return "internet_search"
    
    @property
    def description(self) -> str:
        return (
            "Search the internet for real-time information. "
            "Use this when the user asks about current events, recent news, "
            "specific facts you don't know, or anything requiring up-to-date information. "
            "Examples: 'What is the weather in Lahore?', 'Latest news about AI', "
            "'Who won the match yesterday?', 'Current price of Bitcoin'"
        )
    
    def execute(self, query: str, max_results: int = 5) -> str:
        """
        Search the internet using DuckDuckGo.
        
        Args:
            query: The search query.
            max_results: Number of results to return (default 5).
            
        Returns:
            Formatted search results.
        """
        try:
            print(f"[InternetSearch] Searching: '{query}'")
            
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
            
            if not results:
                return "No results found for this query."
            
            # Format results
            formatted = f"Search results for '{query}':\n\n"
            for i, result in enumerate(results, 1):
                title = result.get('title', 'No title')
                body = result.get('body', 'No description')
                href = result.get('href', 'No URL')
                
                formatted += f"{i}. {title}\n"
                formatted += f"   {body[:150]}...\n"
                formatted += f"   URL: {href}\n\n"
            
            return formatted
            
        except Exception as e:
            return f"Error searching internet: {str(e)}"


# Create instance
internet_search_tool = InternetSearchTool()