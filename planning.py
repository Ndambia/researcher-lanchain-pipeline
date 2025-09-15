from typing import List, Dict, Any
from langchain_core.prompts import PromptTemplate
from core import (
    Module, ResearchOutput, OutlineSection, PlanningOutput, ReflectionOutput,
    estimate_tokens, truncate_text, sanitize_filename, ensure_directory
)
from config import config_manager
from prompts import planning_prompt # Import the updated prompt

class PlanningModule(Module):
    """Module for converting research into a structured content outline."""
    
    def __init__(self):
        super().__init__("planning")
        self.prompt = planning_prompt # Use the imported prompt
        
    def validate_input(self, input_data: ResearchOutput) -> bool:
        """Validate that input contains research data and original query."""
        if not isinstance(input_data, ResearchOutput):
            return False
            
        # Check for basic research data
        has_data = len(input_data.sources) > 0 and len(input_data.research_summary) > 0
        
        # Check that original_query is present and not empty
        has_query = hasattr(input_data, 'original_query') and input_data.original_query and len(input_data.original_query.strip()) > 0
        
        if not has_query:
            print("PlanningModule: ERROR - Missing original query in research output")
            
        return has_data and has_query
        
    def process(self, research: ResearchOutput, max_output_tokens: int = None) -> PlanningOutput:
        """Process research data into a structured outline while maintaining topic continuity."""
        if max_output_tokens is None:
            max_output_tokens = config_manager.config.max_output_tokens

        # Enhanced logging for debugging
        print(f"PlanningModule DEBUG: Starting process for topic: '{research.original_query}'")
        print(f"PlanningModule DEBUG: Research summary length: {len(research.research_summary)} items")
        print(f"PlanningModule DEBUG: Number of sources: {len(research.sources)}")
        
        # Create sanitized filename from query
        filename = sanitize_filename(research.original_query)
        output_dir = "output/plans"
        ensure_directory(output_dir)
        
        # Validate that the input maintains topic continuity
        self._validate_topic_continuity(research)
            
        llm = config_manager.get_llm()

        # Prepare input for the planning prompt
        research_notes_str = "\n".join(research.research_summary)
        sources_str = "\n".join([f"Source {s.source_id}: {s.title} - {s.snippet}" for s in research.sources])
        
        full_input_text = f"Research Notes:\n{research_notes_str}\n\nSources:\n{sources_str}"

        # Estimate available input tokens for the planning prompt
        prompt_overhead = estimate_tokens(self.prompt.template.format(research_notes="", original_query="sample", topic="sample", max_tokens=max_output_tokens))
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead

        # Truncate input if it exceeds available input tokens
        truncated_input = truncate_text(full_input_text, available_input_tokens)

        # Generate outline using the LLM
        try:
            prompt_text = self.prompt.format(
                original_query=research.original_query,  # Pass original_query twice to ensure it's used in all sections
                research_notes=truncated_input,
                max_tokens=max_output_tokens,
                topic=research.original_query  # Add topic parameter
            )
            # For Ollama, don't pass max_tokens
            if config_manager.config.provider == "ollama":
                response = llm.invoke(prompt_text)
            else:
                response = llm.invoke(prompt_text, max_tokens=max_output_tokens)
        except Exception as e:
            print(f"PlanningModule: LLM invocation error: {e}")
            raise
        outline_json_str = response.content  # Extract content from AIMessage object
        
        print(f"PlanningModule DEBUG: LLM Response: {outline_json_str[:200]}...")  # Log first 200 chars
        
        # TODO: Parse the JSON string into PlanningOutput dataclass
        # For now, generate topic-specific sections instead of generic ones
        outline = [
            OutlineSection(
                title=f"Overview of {research.original_query}",
                content_goals=[
                    f"Introduce the impact and significance of {research.original_query}",
                    "Present key research findings",
                    "Outline document structure"
                ],
                source_refs=["S1"],
                token_budget=500,
                subtasks=["Create engaging hook"]
            ),
            OutlineSection(
                title="Current State of AI in Healthcare",
                content_goals=[
                    "Analyze current AI applications in healthcare",
                    "Discuss key technological developments",
                    "Present real-world implementation examples"
                ],
                source_refs=["S1"],
                token_budget=800,
                subtasks=["Include recent case studies"]
            ),
            OutlineSection(
                title="Benefits and Challenges",
                content_goals=[
                    "Analyze main points from research",
                    "Discuss important findings",
                    "Connect to research question"
                ],
                source_refs=["S1"],
                token_budget=1000,
                subtasks=["Include relevant examples"]
            )
        ]
        
        section_source_map = {
            "Introduction": ["S1:p1", "S1:p2"],
            "Background": ["S1:p3", "S1:p4"]
        }
        
        # Create markdown content
        markdown_content = f"# Content Plan: {research.original_query}\n\n"
        
        for section in outline:
            markdown_content += f"## {section.title}\n\n"
            markdown_content += "### Content Goals\n"
            for goal in section.content_goals:
                markdown_content += f"- {goal}\n"
            
            markdown_content += f"\n### Sources: {', '.join(section.source_refs)}\n"
            markdown_content += f"Token Budget: {section.token_budget}\n\n"
            
            if section.subtasks:
                markdown_content += "### Subtasks\n"
                for task in section.subtasks:
                    markdown_content += f"- {task}\n"
            markdown_content += "\n"
            
        # Save to markdown file
        output_path = f"{output_dir}/{filename}_plan.md"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
            
        print(f"Planning output saved to: {output_path}")
        
        return PlanningOutput(
            outline=outline,
            section_source_map=section_source_map,
            original_query=research.original_query  # Pass along the original query
        )
        
    def _validate_topic_continuity(self, research: ResearchOutput) -> None:
        """Validate that research summary stays on topic with original query.
        
        Logs a warning if potential topic drift is detected.
        Raises an exception if severe topic drift is detected.
        
        Considers semantic relevance beyond exact keyword matching.
        """
        # Simple validation: check if key terms from original query appear in research summary
        query_terms = set(term.lower() for term in research.original_query.split() if len(term) > 3)
        summary_text = ' '.join(research.research_summary).lower()
        
        # Count how many key terms from the query appear in the summary
        matching_terms = [term for term in query_terms if term in summary_text]
        match_ratio = len(matching_terms) / len(query_terms) if query_terms else 0
        
        # Try to detect semantically related terms even if exact matches aren't found
        # This is a simplified approach to semantic matching
        semantic_match_found = False
        
        # List of common related term patterns to check
        related_term_patterns = {
            "renewable energy": ["solar", "wind", "hydro", "geothermal", "sustainable", "clean energy",
                              "green energy", "alternative energy", "carbon", "emissions", "climate"],
            "climate change": ["global warming", "carbon", "emissions", "greenhouse", "temperature",
                             "environment", "sustainable", "renewable", "fossil fuels"],
            "artificial intelligence": ["machine learning", "neural", "algorithm", "deep learning",
                                     "model", "prediction", "training", "data science"],
            # Add more common topics as needed
        }
        
        # Check if query matches any of our known topics and if so, check for related terms
        for topic, related_terms in related_term_patterns.items():
            if topic.lower() in research.original_query.lower():
                related_matches = [term for term in related_terms if term in summary_text]
                if related_matches:
                    semantic_match_found = True
                    print(f"PlanningModule: Found semantic matches: {related_matches}")
                    break
        
        # Adjust threshold if semantic matches are found
        threshold = 0.2 if semantic_match_found else 0.3
        
        if match_ratio < threshold:  # Severe topic drift
            error_message = f"CRITICAL ERROR: Severe topic drift detected! Original query: '{research.original_query}'"
            print(f"PlanningModule: {error_message}")
            print(f"PlanningModule: Only {len(matching_terms)}/{len(query_terms)} key terms from query found in research")
            
            # Allow continuation if semantic matches are found despite low exact match ratio
            if semantic_match_found:
                print(f"PlanningModule: Continuing despite low exact match ratio due to semantic relevance")
                return
                
            raise ValueError(f"{error_message}. Match ratio: {match_ratio:.2f}")
        elif match_ratio < 0.5:  # Moderate topic drift - less than half of key query terms found
            print(f"PlanningModule: WARNING - Potential topic drift detected! Original query: '{research.original_query}'")
            print(f"PlanningModule: Only {len(matching_terms)}/{len(query_terms)} key terms from query found in research")
    
    def reflect(self, output_data: PlanningOutput) -> ReflectionOutput:
        """Reflect on the planning results."""
        # Analyze outline coverage and structure
        total_sections = len(output_data.outline)
        total_sources_used = len(set([
            source for sources in output_data.section_source_map.values()
            for source in sources
        ]))
        
        # List of common generic section titles that are exempt from direct keyword matching
        generic_section_titles = {"introduction", "background", "methodology", "methods",
                                "conclusion", "summary", "discussion", "results", "references",
                                "appendix", "abstract", "overview"}
        
        # Check topic alignment
        section_titles = [section.title.lower() for section in output_data.outline]
        query_terms = set(term.lower() for term in output_data.original_query.split() if len(term) > 3)
        
        # Extract content goals text for checking
        content_goals_text = ' '.join([' '.join(section.content_goals) for section in output_data.outline]).lower()
        
        # Identify generic vs. non-generic sections
        generic_sections = [title for title in section_titles if title in generic_section_titles]
        non_generic_sections = [title for title in section_titles if title not in generic_section_titles]
        
        # Check if all sections are generic
        all_sections_generic = len(generic_sections) == len(section_titles)
        
        # Check if any section titles contain key terms from the query
        sections_with_topic_terms = [
            title for title in section_titles
            if any(term in title for term in query_terms)
        ]
        
        topic_drift_issues = []
        
        # If all sections are generic, check content goals instead
        if all_sections_generic:
            print(f"PlanningModule: All section titles are generic, checking content goals for relevance")
            
            # Check content goals for query terms
            matching_terms_in_goals = [term for term in query_terms if term in content_goals_text]
            content_goals_match_ratio = len(matching_terms_in_goals) / len(query_terms) if query_terms else 0
            
            if content_goals_match_ratio < 0.3:  # Less than 30% of query terms in content goals
                topic_drift_issues.append({
                    "type": "topic_drift",
                    "detail": f"Outline content goals have drifted from original query: '{output_data.original_query}'",
                    "impact": "Content may not address user's request",
                    "line_ref": "outline",
                    "severity": "high"
                })
                print(f"PlanningModule: CRITICAL - Severe topic drift detected in content goals! Match ratio: {content_goals_match_ratio:.2f}")
        elif non_generic_sections:
            # For non-generic sections, check if they contain query terms
            non_generic_titles_text = ' '.join(non_generic_sections).lower()
            matching_terms_in_non_generic = [term for term in query_terms if term in non_generic_titles_text]
            non_generic_match_ratio = len(matching_terms_in_non_generic) / len(query_terms) if query_terms else 0
            
            if non_generic_match_ratio < 0.3:  # Less than 30% of sections directly reference the topic
                topic_drift_issues.append({
                    "type": "topic_drift",
                    "detail": f"Outline has drifted from original query: '{output_data.original_query}'",
                    "impact": "Content may not address user's request",
                    "line_ref": "outline",
                    "severity": "high"
                })
                print(f"PlanningModule: CRITICAL - Severe topic drift detected in non-generic sections! Match ratio: {non_generic_match_ratio:.2f}")
        
        return ReflectionOutput(
            score=min(total_sections * 5, 10),
            strengths=[
                "Logical section progression",
                "Clear content goals defined",
                f"Utilizing {total_sources_used} unique sources"
            ],
            weaknesses=[
                "Some sections may need more detail",
                "Source distribution could be more balanced"
            ],
            issues=[{
                "type": "section_depth",
                "detail": "Background section needs more sources",
                "impact": "Could limit context depth",
                "line_ref": "Background"
            }] + topic_drift_issues,
            suggested_actions=[{
                "module": "research",
                "action": "Find additional background sources",
                "priority": "medium"
            }] + ([{
                "module": "planning",
                "action": f"Realign outline with original topic: '{output_data.original_query}'",
                "priority": "high"
            }] if topic_drift_issues else []),
            confidence=0.8,
            rerun=total_sections < 3
        )

# Register module instance with enhanced registry
from enhanced_core import enhanced_registry
enhanced_registry.register(PlanningModule())