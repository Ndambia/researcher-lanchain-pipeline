import logging
from datetime import datetime
from typing import List, Dict, Any
from langchain_core.prompts import PromptTemplate
from langchain_community.utilities import GoogleSerperAPIWrapper, SerpAPIWrapper
from core import (
    Module, Source, ResearchOutput, ReflectionOutput,
    estimate_tokens, truncate_text, sanitize_filename, ensure_directory
)
from config import config_manager
from prompts import research_prompt # Import the updated prompt

logger = logging.getLogger(__name__)

class ResearchModule(Module):
    """Module for gathering and analyzing source material."""
    
    def __init__(self):
        super().__init__("research")
        self.prompt = research_prompt # Use the imported prompt
        self.search_client = config_manager.get_search_client()
        
    def validate_input(self, input_data: str) -> bool:
        """Validate that input is a non-empty string query."""
        return isinstance(input_data, str) and len(input_data.strip()) > 0
        
    def process(self, query: str, num_pages: int = 1, max_output_tokens: int = None) -> ResearchOutput:
        """Process the research query and gather sources.
        
        Args:
            query: The original search query
            num_pages: Target length in pages
            max_output_tokens: Maximum output tokens
            
        Returns:
            ResearchOutput with original query preserved
        """
        # Log the original query for topic tracking
        logger.info(f"Processing query topic: '{query}'")
        
        # Create sanitized filename from query
        filename = sanitize_filename(query)
        output_dir = "output/researches"
        ensure_directory(output_dir)
        
        # Adjust max_output_tokens based on num_pages if not provided
        if max_output_tokens is None:
            max_output_tokens = num_pages * 500

        # Adjust max_results for search query based on num_pages
        max_results = num_pages * 2
        if max_results == 0: # Ensure at least one result
            max_results = 1

        # Perform web search
        search_results = self.search_client.results(query, max_results=max_results)
        
        # Convert search results to Source objects with enhanced relevance filtering
        sources = []
        keyword_matches = []
        
        # Extract key terms from query for relevance matching
        query_terms = set(term.lower() for term in query.split() if len(term) > 3)
        
        for i, result in enumerate(search_results, 1):
            # Truncate snippet to a reasonable length before creating Source
            snippet = truncate_text(result.get('snippet', ''), max_tokens=120) # Snippet constraint 50-120 chars
            
            # Calculate relevance metrics
            confidence_score = self._calculate_confidence(result, query, query_terms)
            
            # Skip results with confidence below minimum threshold
            if confidence_score < 0.4:  # Minimum relevance threshold
                logger.debug(f"Skipping low-relevance result (score: {confidence_score:.2f}): {result.get('title', 'Untitled')}")
                continue
                
            source = Source(
                source_id=f"S{i}",
                title=result.get('title', 'Untitled'),
                url=result.get('link'),
                snippet=snippet,
                extraction_notes=f"Found via {self.search_client.__class__.__name__}",
                date=self._parse_date(result.get('date')),
                confidence_score=confidence_score
            )
            sources.append(source)
            
            # Track keywords matched for debugging
            result_text = (result.get('title', '') + ' ' + result.get('snippet', '')).lower()
            matched_terms = [term for term in query_terms if term in result_text]
            keyword_matches.append((source.source_id, matched_terms))
        
        # If no sources passed the relevance filter, implement fallback mechanism
        if not sources:
            logger.warning(f"No relevant sources found for query: '{query}'")
            # Use original unfiltered results as fallback, but with clear warning
            for i, result in enumerate(search_results[:2], 1):  # Take at most 2 results as fallback
                snippet = truncate_text(result.get('snippet', ''), max_tokens=120)
                source = Source(
                    source_id=f"S{i}-fallback",
                    title=result.get('title', 'Untitled'),
                    url=result.get('link'),
                    snippet=snippet,
                    extraction_notes=f"FALLBACK: Low relevance result from {self.search_client.__class__.__name__}",
                    date=self._parse_date(result.get('date')),
                    confidence_score=0.3  # Indicate low confidence
                )
                sources.append(source)
        
        # Debug output for keyword matching
        logger.debug("==== KEYWORD MATCHING ====")
        logger.debug(f"Query terms: {query_terms}")
        for source_id, matched in keyword_matches:
            match_ratio = len(matched) / len(query_terms) if query_terms else 0
            logger.debug(f"Source {source_id}: matched {len(matched)}/{len(query_terms)} terms ({match_ratio:.2f}): {matched}")
        
        # Generate research summary
        summary_points = self._generate_summary(sources, query, max_output_tokens)
        
        # Create markdown content
        markdown_content = f"# Research: {query}\n\n"
        markdown_content += "## Sources\n\n"
        for source in sources:
            markdown_content += f"- [{source.title}]({source.url})\n"
            markdown_content += f"  - Confidence: {source.confidence_score:.2f}\n"
            markdown_content += f"  - {source.snippet}\n\n"
        
        markdown_content += "## Summary\n\n"
        for point in summary_points:
            markdown_content += f"- {point}\n"
            
        # Save to markdown file
        output_path = f"{output_dir}/{filename}.md"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
            
        print(f"Research output saved to: {output_path}")
        
        return ResearchOutput(
            sources=sources,
            research_summary=summary_points,
            original_query=query  # Store the original query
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
    
    def _calculate_confidence(self, result: Dict[str, Any], original_query: str, query_terms: set) -> float:
        """Calculate confidence score based on result attributes and relevance to query."""
        score = 0.2  # Lower base score to emphasize relevance factors
        
        # Get combined text for relevance checking
        result_title = result.get('title', '').lower()
        result_snippet = result.get('snippet', '').lower()
        result_text = result_title + ' ' + result_snippet
        
        # 1. Language matching - detect if result is in a different language
        # Simple heuristic: check if snippet contains mostly non-ASCII characters
        non_ascii_ratio = sum(1 for c in result_snippet if ord(c) > 127) / max(len(result_snippet), 1)
        if non_ascii_ratio > 0.3:  # High non-ASCII might indicate different language
            score -= 0.3
            logger.warning(f"Potential language mismatch detected in: {result.get('title', 'Untitled')}")
        
        # 2. Keyword matching between query and result
        matched_terms = [term for term in query_terms if term in result_text]
        term_match_ratio = len(matched_terms) / len(query_terms) if query_terms else 0
        
        # Heavily weight term matching in scoring
        if term_match_ratio >= 0.8:  # Most query terms found
            score += 0.4
        elif term_match_ratio >= 0.5:  # At least half of query terms found
            score += 0.3
        elif term_match_ratio >= 0.3:  # Some query terms found
            score += 0.1
        else:  # Few or no query terms found
            score -= 0.2
            
        # Check if title specifically contains query terms
        title_matched_terms = [term for term in query_terms if term in result_title]
        if len(title_matched_terms) > 0:
            score += 0.2  # Bonus for title matches
            
        # 3. Traditional authority signals
        if result.get('link', '').endswith(('.edu', '.gov', '.org')):
            score += 0.1
        if result.get('snippet') and len(result.get('snippet', '')) > 100:
            score += 0.05
        if result.get('title') and len(result.get('title', '')) > 30:
            score += 0.05
            
        # 4. Check if exact phrases from the query appear in the result
        if len(original_query.split()) > 2:  # Only for queries with multiple words
            # Check for 2-3 word phrases from query
            phrases = []
            query_words = original_query.lower().split()
            for i in range(len(query_words) - 1):
                phrases.append(' '.join(query_words[i:i+2]))  # 2-word phrases
            if len(query_words) >= 3:
                for i in range(len(query_words) - 2):
                    phrases.append(' '.join(query_words[i:i+3]))  # 3-word phrases
                    
            phrase_matches = sum(1 for phrase in phrases if phrase in result_text)
            if phrase_matches > 0:
                score += min(0.2, phrase_matches * 0.05)  # Bonus for phrase matches
                
        # Cap score at 1.0 and floor at 0.0
        return max(0.0, min(score, 1.0))
    
    def _generate_summary(self, sources: List[Source], query: str, max_output_tokens: int) -> List[str]:
        """Generate summary points based on gathered sources.
        
        Ensures summary stays focused on the original query topic.
        Includes topic repair to realign with original query if needed.
        """
        llm = config_manager.get_llm()
        
        # Log that we're generating a summary for the specific topic
        logger.info(f"Generating summary for topic: '{query}'")
        
        # Validate source relevance to query - if poor quality, add topic guidance
        avg_confidence = sum(s.confidence_score for s in sources) / len(sources) if sources else 0
        topic_guidance = ""
        
        if avg_confidence < 0.6 or any("fallback" in s.source_id for s in sources):
            print(f"ResearchModule: Low confidence sources detected (avg: {avg_confidence:.2f}). Adding topic repair guidance.")
            topic_guidance = f"""
IMPORTANT: Some search results may not be closely aligned with the original query.
You MUST stay strictly focused on answering: "{query}"
If the search results contain irrelevant information, DO NOT include it in your summary.
If you cannot find enough relevant information to address the query from these sources,
state this clearly and summarize only what is directly relevant.
"""
        
        # DEBUG: Print search results data
        logger.debug("==== SEARCH RESULTS ====")
        logger.debug(f"Number of sources: {len(sources)}")
        for s in sources:
            logger.debug(f"Source {s.source_id}: {s.title}")
            logger.debug(f"URL: {s.url}")
            logger.debug(f"Confidence: {s.confidence_score}")
            logger.debug(f"Snippet length: {len(s.snippet)} chars")
        
        # Prepare source content for summary, ensuring it fits within context window
        source_texts = [
            f"Source {s.source_id}: {s.title}\n{s.snippet}"
            for s in sources
        ]
        
        # DEBUG: Print actual source texts being sent to LLM
        logger.debug("==== SOURCE TEXTS ====")
        for i, text in enumerate(source_texts):
            logger.debug(f"Source text {i+1}:")
            logger.debug(text[:200] + "..." if len(text) > 200 else text)
            logger.debug(f"Length: {len(text)} chars")
        
        # Estimate available input tokens for the summary prompt
        # max_context_tokens - max_output_tokens (for summary) - prompt_template_overhead
        # A rough estimate for prompt_template_overhead
        prompt_overhead = estimate_tokens(self.prompt.template.format(topic="", sources="", max_tokens=max_output_tokens))
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead
        
        # DEBUG: Print token calculations
        logger.debug("==== TOKEN CALCULATIONS ====")
        logger.debug(f"Max context tokens: {config_manager.config.max_context_tokens}")
        logger.debug(f"Max output tokens: {max_output_tokens}")
        logger.debug(f"Prompt overhead tokens: {prompt_overhead}")
        logger.debug(f"Available input tokens: {available_input_tokens}")
        
        # Truncate source texts if they exceed available input tokens
        combined_source_text = "\n\n".join(source_texts)
        logger.debug(f"Combined source text length before truncation: {len(combined_source_text)} chars")
        logger.debug(f"Estimated tokens before truncation: {estimate_tokens(combined_source_text)}")
        
        truncated_sources = truncate_text(combined_source_text, available_input_tokens)
        
        # DEBUG: Print truncated source text
        logger.debug("==== TRUNCATED SOURCE TEXT ====")
        logger.debug(f"Truncated text length: {len(truncated_sources)} chars")
        logger.debug(f"Estimated tokens after truncation: {estimate_tokens(truncated_sources)}")
        logger.debug("First 300 chars of truncated text:")
        logger.debug(truncated_sources[:300] + "...")
        logger.debug("Last 300 chars of truncated text:")
        logger.debug("..." + truncated_sources[-300:] if len(truncated_sources) > 300 else truncated_sources)

        # Create the prompt, including topic repair guidance if needed
        prompt = self.prompt.format(
            topic=query,
            sources=truncated_sources,
            max_tokens=max_output_tokens
        )
        
        # Insert topic repair guidance if needed
        if topic_guidance:
            # Insert before the "Output:" line
            output_index = prompt.find("Output:")
            if output_index > 0:
                prompt = prompt[:output_index] + topic_guidance + "\n\n" + prompt[output_index:]
            else:
                # If can't find the exact spot, just append to the end of constraints
                constraints_index = prompt.find("Constraints:")
                if constraints_index > 0:
                    end_constraints = prompt.find("\n\n", constraints_index)
                    if end_constraints > 0:
                        prompt = prompt[:end_constraints] + "\n" + topic_guidance + prompt[end_constraints:]
                    else:
                        prompt += "\n\n" + topic_guidance
        
        # DEBUG: Print the prompt being sent to LLM
        logger.debug("==== PROMPT SENT TO LLM ====")
        logger.debug(f"Prompt length: {len(prompt)} chars")
        logger.debug(f"Estimated prompt tokens: {estimate_tokens(prompt)}")
        logger.debug("First 300 chars of prompt:")
        logger.debug(prompt[:300] + "...")
        logger.debug("Last 300 chars of prompt:")
        logger.debug("..." + prompt[-300:] if len(prompt) > 300 else prompt)

        # Call the LLM
        try:
            # For Ollama, don't pass max_tokens
            if config_manager.config.provider == "ollama":
                response = llm.invoke(prompt)
            else:
                response = llm.invoke(prompt, max_tokens=max_output_tokens)
            summary_text = response.content  # Extract content from AIMessage object
        except Exception as e:
            logger.error(f"LLM invocation error: {e}")
            # Return a basic summary if LLM fails
            return ["Error generating summary. Please try again."]
        
        # DEBUG: Print the LLM response
        logger.debug("==== LLM RESPONSE ====")
        logger.debug(f"Response length: {len(summary_text)} chars")
        logger.debug("Summary text:")
        logger.debug(summary_text)
        
        # Split into bullet points and clean up
        summary_points = [
            point.strip().lstrip('•-*').strip()
            for point in summary_text.split('\n')
            if point.strip() and not point.strip().isspace()
        ]
        
        # DEBUG: Print number of summary points
        logger.debug("==== SUMMARY POINTS ====")
        logger.debug(f"Number of summary points: {len(summary_points)}")
        logger.debug(f"First 5 summary points: {summary_points[:5]}")
        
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
        
        # Check for topic drift in research summary
        query_terms = set(term.lower() for term in output_data.original_query.split() if len(term) > 3)
        summary_text = ' '.join(output_data.research_summary).lower()
        
        # Count how many key terms from the query appear in the summary
        matching_terms = [term for term in query_terms if term in summary_text]
        term_match_ratio = len(matching_terms) / len(query_terms) if query_terms else 1.0
        
        # More strict topic drift detection
        topic_drift_issues = []
        
        # Always check for topic drift, not just when sources < 2
        if term_match_ratio < 0.7:  # If less than 70% of query terms present
            topic_drift_issues.append({
                "type": "topic_drift",
                "detail": f"Research has drifted from original query: '{output_data.original_query}'",
                "impact": "Content may not address user's information need",
                "line_ref": "research_summary",
                "severity": "high"
            })
            logger.critical(f"Topic drift detected! Match ratio: {term_match_ratio:.2f}")
            logger.critical(f"Query terms: {query_terms}")
            logger.critical(f"Matching terms: {matching_terms}")
        elif total_sources < 2:
            # Still add the issue for low source count, but with medium severity
            topic_drift_issues.append({
                "type": "source_scarcity",
                "detail": "Too few sources may indicate research limitations",
                "impact": "May not provide comprehensive coverage of topic",
                "line_ref": "sources",
                "severity": "medium"
            })
        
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
            } for i, s in enumerate(output_data.sources) if s.confidence_score < 0.7] + topic_drift_issues,
            suggested_actions=[{
                "module": "research",
                "action": "Gather additional high-authority sources",
                "priority": "high"
            }] if avg_confidence < 0.8 else [] + ([{
                "module": "research",
                "action": f"Refocus research on original topic: '{output_data.original_query}'",
                "priority": "critical"
            }] if topic_drift_issues else []),
            confidence=avg_confidence,
            # Force rerun if severe topic drift detected
            rerun=avg_confidence < 0.7 or any(issue.get("severity") == "high" for issue in topic_drift_issues)
        )

# Register module instance with enhanced registry
from enhanced_core import enhanced_registry
enhanced_registry.register(ResearchModule())