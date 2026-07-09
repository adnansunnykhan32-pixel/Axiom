"""Internet Search Tool
====================
Searches the internet using DuckDuckGo.
"""

from app.tools.base_tool import BaseTool
from ddgs import DDGS


class InternetSearchTool(BaseTool):
    """A tool to search the internet using DuckDuckGo."""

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
        """Search the internet using DuckDuckGo."""
        try:
            # Clean query - remove "search" prefix if present
            query = query.replace("search ", "").replace("find ", "").strip()
            
            print(f"[InternetSearch] Searching: '{query}'")

            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))

            if not results:
                return "No results found for this query."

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


internet_search_tool = InternetSearchTool()