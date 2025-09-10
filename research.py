from datetime import datetime
from typing import List, Dict, Any
from langchain.prompts import PromptTemplate
from langchain.utilities import GoogleSerperAPIWrapper, SerpAPIWrapper
from core import Module, Source, ResearchOutput, ReflectionOutput, estimate_tokens, truncate_text
from config import config_manager
from prompts import research_prompt # Import the updated prompt

class ResearchModule(Module):
    """Module for gathering and analyzing source material."""
    
    def __init__(self):
        super().__init__("research")
        self.prompt = research_prompt # Use the imported prompt
        self.search_client = config_manager.get_search_client()
        
    def validate_input(self, input_data: str) -> bool:
        """Validate that input is a non-empty string query."""
        return isinstance(input_data, str) and len(input_data.strip()) > 0
        
    def process(self, query: str, max_output_tokens: int = None) -> ResearchOutput:
        """Process the research query and gather sources."""
        if max_output_tokens is None:
            max_output_tokens = config_manager.config.max_output_tokens

        # Perform web search
        search_results = self.search_client.results(query, num_results=6)
        
        # Convert search results to Source objects
        sources = []
        for i, result in enumerate(search_results, 1):
            # Truncate snippet to a reasonable length before creating Source
            snippet = truncate_text(result.get('snippet', ''), max_tokens=120) # Snippet constraint 50-120 chars
            source = Source(
                source_id=f"S{i}",
                title=result.get('title', 'Untitled'),
                url=result.get('link'),
                snippet=snippet,
                extraction_notes=f"Found via {self.search_client.__class__.__name__}",
                date=self._parse_date(result.get('date')),
                confidence_score=self._calculate_confidence(result)
            )
            sources.append(source)
        
        # Generate research summary
        summary_points = self._generate_summary(sources, query, max_output_tokens)
        
        return ResearchOutput(
            sources=sources,
            research_summary=summary_points
        )
    
    def _parse_date(self, date_str: str = None) -> datetime:
        """Parse date from search result or use current date."""
        if date_str:
            try:
                # Add your date parsing logic here based on expected formats
                # Example: "2023-01-15" or "January 15, 2023"
                # For now, a simple attempt, more robust parsing can be added
                return datetime.fromisoformat(date_str)
            except (ValueError, TypeError):
                pass
        return datetime.now()
    
    def _calculate_confidence(self, result: Dict[str, Any]) -> float:
        """Calculate confidence score based on result attributes."""
        score = 0.5  # Base score
        
        # Boost score based on various factors
        if result.get('link', '').endswith(('.edu', '.gov', '.org')):
            score += 0.2
        if result.get('snippet') and len(result.get('snippet', '')) > 100:
            score += 0.1
        if result.get('title') and len(result.get('title', '')) > 30:
            score += 0.1
        
        # Cap score at 1.0
        return min(score, 1.0)
    
    def _generate_summary(self, sources: List[Source], query: str, max_output_tokens: int) -> List[str]:
        """Generate summary points based on gathered sources."""
        llm = config_manager.get_llm()
        
        # Prepare source content for summary, ensuring it fits within context window
        source_texts = [
            f"Source {s.source_id}: {s.title}\n{s.snippet}"
            for s in sources
        ]
        
        # Estimate available input tokens for the summary prompt
        # max_context_tokens - max_output_tokens (for summary) - prompt_template_overhead
        # A rough estimate for prompt_template_overhead
        prompt_overhead = estimate_tokens(self.prompt.template.format(topic="", sources="", max_tokens=max_output_tokens))
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead
        
        # Truncate source texts if they exceed available input tokens
        combined_source_text = "\n\n".join(source_texts)
        truncated_sources = truncate_text(combined_source_text, available_input_tokens)

        summary_text = llm.predict(
            self.prompt.format(
                topic=query,
                sources=truncated_sources,
                max_tokens=max_output_tokens
            ),
            max_tokens=max_output_tokens # Pass max_tokens to LLM call
        )
        
        # Split into bullet points and clean up
        summary_points = [
            point.strip().lstrip('•-*').strip()
            for point in summary_text.split('\n')
            if point.strip() and not point.strip().isspace()
        ][:3]
        
        return summary_points
        
    def reflect(self, output_data: ResearchOutput) -> ReflectionOutput:
        """Reflect on the research results."""
        # Analyze source diversity and quality
        total_sources = len(output_data.sources)
        avg_confidence = sum(s.confidence_score for s in output_data.sources) / total_sources if total_sources > 0 else 0
        
        # Count unique domains
        domains = set(
            s.url.split('/')[2] if s.url and len(s.url.split('/')) > 2 else 'unknown'
            for s in output_data.sources
        )
        
        return ReflectionOutput(
            score=min(total_sources + len(domains) + avg_confidence * 5, 10),
            strengths=[
                f"Found {total_sources} relevant sources",
                f"Average confidence score: {avg_confidence:.2f}",
                f"Diverse sources from {len(domains)} different domains"
            ],
            weaknesses=[
                "Some sources might need manual verification",
                "Date information not always available"
            ] if avg_confidence < 0.8 else ["No major weaknesses identified"],
            issues=[{
                "type": "source_quality",
                "detail": "Some sources have low confidence scores",
                "impact": "May affect content reliability",
                "line_ref": f"sources[{i}]"
            } for i, s in enumerate(output_data.sources) if s.confidence_score < 0.7],
            suggested_actions=[{
                "module": "research",
                "action": "Gather additional high-authority sources",
                "priority": "high"
            }] if avg_confidence < 0.8 else [],
            confidence=avg_confidence,
            rerun=avg_confidence < 0.7
        )

# Register module instance
from core import registry
registry.register(ResearchModule())