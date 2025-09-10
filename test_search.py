"""
Test script to verify search functionality with different providers.
Tests both free options (DuckDuckGo, Tavily) and fallback mechanisms.

Note: If you encounter import errors with TavilySearchAPIWrapper, try these solutions:
1. Install langchain-tavily: pip install langchain-tavily
2. Make sure tavily-python is installed: pip install tavily-python
3. Try alternate import paths:
   - from langchain_community.utilities.tavily_search import TavilySearchAPIWrapper
   - from langchain_tavily import TavilySearchAPIWrapper
"""

import os
from dotenv import load_dotenv
from config import config_manager
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper
# Import TavilySearchAPIWrapper with proper error handling
try:
    # Try the community import first
    from langchain_community.utilities.tavily_search import TavilySearchAPIWrapper
except ImportError:
    try:
        # Try the dedicated package
        from langchain_tavily import TavilySearchAPIWrapper
    except ImportError:
        print("Warning: Could not import TavilySearchAPIWrapper. Tavily tests will be skipped.")
        # Define a dummy class to prevent errors
        class TavilySearchAPIWrapper:
            def __init__(self, **kwargs):
                print("TavilySearchAPIWrapper is not available. Please install langchain-tavily.")
            def results(self, *args, **kwargs):
                return []
from research import ResearchModule
import sys

def main():
    # Load environment variables
    load_dotenv()
    
    # Parse command line arguments
    provider = "duckduckgo"  # Default provider
    if len(sys.argv) > 1:
        provider = sys.argv[1].lower()
    
    query = "Benefits of renewable energy"  # Default query
    if len(sys.argv) > 2:
        query = sys.argv[2]
    
    print(f"\n===== Testing Search Functionality =====")
    print(f"Current search provider in .env: {os.getenv('DEFAULT_SEARCH_PROVIDER', 'not set')}")
    
    if provider == "all":
        # Test all available providers
        test_duckduckgo(query)
        test_tavily(query)
        test_fallback_mechanism(query)
        test_research_integration(query)
    elif provider == "duckduckgo":
        test_duckduckgo(query)
    elif provider == "tavily":
        test_tavily(query)
    elif provider == "fallback":
        test_fallback_mechanism(query)
    elif provider == "research":
        test_research_integration(query)
    else:
        print(f"Unknown provider: {provider}")
        print("Available options: duckduckgo, tavily, fallback, research, all")

def test_duckduckgo(query):
    """Test DuckDuckGo search (free, no API key required)"""
    print("\n----- Testing DuckDuckGo Search -----")
    
    try:
        # Directly create a DuckDuckGo wrapper
        ddg = DuckDuckGoSearchAPIWrapper()
        
        # Test search
        print(f"Searching for: '{query}'")
        results = ddg.results(query, max_results=2)
        
        # Display results
        print(f"Found {len(results)} results:")
        for i, result in enumerate(results, 1):
            print(f"Result {i}:")
            print(f"- Title: {result.get('title', 'No title')}")
            print(f"- Link: {result.get('link', 'No link')}")
            print(f"- Snippet: {result.get('snippet', 'No snippet')[:100]}...")
        
        print("DuckDuckGo search test completed successfully!")
    except Exception as e:
        print(f"Error testing DuckDuckGo search: {e}")

def test_tavily(query):
    """Test Tavily search (free tier, but requires API key)"""
    print("\n----- Testing Tavily Search -----")
    
    if not os.getenv("TAVILY_API_KEY") or os.getenv("TAVILY_API_KEY") == "your-tavily-api-key":
        print("TAVILY_API_KEY not set or is default value. Skipping Tavily test.")
        return
    
    try:
        # Create a Tavily wrapper
        tavily = TavilySearchAPIWrapper(tavily_api_key=os.getenv("TAVILY_API_KEY"))
        
        # Test search
        print(f"Searching for: '{query}'")
        results = tavily.results(query, max_results=2)
        
        # Display results
        print(f"Found {len(results)} results:")
        for i, result in enumerate(results, 1):
            print(f"Result {i}:")
            print(f"- Title: {result.get('title', 'No title')}")
            print(f"- Link: {result.get('link', 'No link')}")
            print(f"- Snippet: {result.get('snippet', 'No snippet')[:100]}...")
        
        print("Tavily search test completed successfully!")
    except Exception as e:
        print(f"Error testing Tavily search: {e}")

def test_fallback_mechanism(query):
    """Test fallback mechanism to DuckDuckGo when API keys are missing"""
    print("\n----- Testing Fallback Mechanism -----")
    
    # Store original environment variables
    original_provider = os.getenv("DEFAULT_SEARCH_PROVIDER")
    
    try:
        # Test fallback for each paid provider
        for provider in ["serper", "serpapi", "google", "tavily"]:
            # Temporarily set provider
            os.environ["DEFAULT_SEARCH_PROVIDER"] = provider
            
            print(f"\nTesting fallback for provider: {provider}")
            search_client = config_manager.get_search_client()
            
            # Check if fallback to DuckDuckGo occurred
            if isinstance(search_client, DuckDuckGoSearchAPIWrapper):
                print(f"✓ Successfully fell back to DuckDuckGo when {provider} API key was missing")
            else:
                print(f"✗ Did not fall back to DuckDuckGo for {provider} - got {search_client.__class__.__name__}")
            
            # Test search with the client
            try:
                results = search_client.results(query, max_results=1)
                print(f"Search successful, found {len(results)} results")
            except Exception as e:
                print(f"Search failed: {e}")
        
        print("\nFallback mechanism test completed!")
    
    finally:
        # Restore original environment variable
        if original_provider:
            os.environ["DEFAULT_SEARCH_PROVIDER"] = original_provider
        else:
            os.environ.pop("DEFAULT_SEARCH_PROVIDER", None)

def test_research_integration(query):
    """Test how the ResearchModule integrates with search"""
    print("\n----- Testing Research Module Integration -----")
    
    try:
        # Create a Research Module instance
        research_module = ResearchModule()
        
        # Verify which search client is being used
        search_client_name = research_module.search_client.__class__.__name__
        print(f"ResearchModule is using {search_client_name} as search client")
        
        # Process a simple query with minimal output
        print(f"Processing research query: '{query}'")
        result = research_module.process(query, num_pages=1)
        
        # Display results
        print(f"Found {len(result.sources)} sources:")
        for source in result.sources:
            print(f"Source {source.source_id}: {source.title}")
            print(f"- URL: {source.url}")
            print(f"- Confidence: {source.confidence_score}")
            print("- Snippet: " + source.snippet[:100] + "..." if len(source.snippet) > 100 else source.snippet)
        
        print(f"\nGenerated {len(result.research_summary)} summary points")
        print("First 3 summary points:")
        for point in result.research_summary[:3]:
            print(f"- {point}")
        
        print("\nResearch module integration test completed successfully!")
    except Exception as e:
        print(f"Error testing research module integration: {e}")

if __name__ == "__main__":
    main()