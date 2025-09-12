from typing import List, Dict, Any, Tuple
from langchain_core.prompts import PromptTemplate
from core import (
    Module, PlanningOutput, WritingOutput, ReflectionOutput,
    estimate_tokens, truncate_text, sanitize_filename, ensure_directory
)
from config import config_manager
from prompts import writing_prompt # Import the updated prompt
import re

class WritingModule(Module):
    """Module for generating content based on outline and sources."""
    
    def __init__(self):
        super().__init__("writing")
        self.prompt = writing_prompt # Use the imported prompt
        
    def validate_input(self, input_data: PlanningOutput) -> bool:
        """Validate that input contains a valid outline with sources and original query."""
        if not isinstance(input_data, PlanningOutput):
            return False
            
        # Check for basic planning data
        has_data = len(input_data.outline) > 0 and bool(input_data.section_source_map)
        
        # Check that original_query is present and not empty
        has_query = hasattr(input_data, 'original_query') and input_data.original_query and len(input_data.original_query.strip()) > 0
        
        if not has_query:
            print("WritingModule: ERROR - Missing original query in planning output")
            
        return has_data and has_query
        
    def process(self, planning: PlanningOutput, max_output_tokens: int = None, model_name: str = None) -> WritingOutput:
        """Generate content based on outline and sources while maintaining topic continuity.
        
        This implementation generates content paragraph-by-paragraph to maintain context
        between paragraphs using a residue of the previous paragraph as additional context.
        """
        if max_output_tokens is None:
            max_output_tokens = config_manager.config.max_output_tokens

        # Log the original query for topic tracking
        print(f"WritingModule: Writing content for topic: '{planning.original_query}'")
        
        # Create sanitized filename from query
        filename = sanitize_filename(planning.original_query)
        output_dir = "output/drafts"
        ensure_directory(output_dir)
        
        # Validate that the input maintains topic continuity
        self._validate_topic_continuity(planning)
        
        llm = config_manager.get_llm()

        # Prepare input for the writing prompt
        outline_str = "\n".join([f"Section: {s.title}\nGoals: {', '.join(s.content_goals)}" for s in planning.outline])
        
        full_input_text = f"Outline:\n{outline_str}"

        # Estimate available input tokens for the writing prompt
        prompt_overhead = estimate_tokens(self.prompt.template.format(
            outline="",
            max_tokens=max_output_tokens,
            residue_context="",
            original_query="sample",
            topic="sample"
        ))
        
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead

        # Truncate input if it exceeds available input tokens
        truncated_input = truncate_text(full_input_text, available_input_tokens)

        # Generate content paragraph-by-paragraph
        draft_paragraphs = self._generate_paragraphs(
            llm=llm,
            outline=truncated_input,
            max_output_tokens=max_output_tokens,
            original_query=planning.original_query  # Pass the original query
        )
        
        # Combine paragraphs into complete draft
        draft_text = self._combine_paragraphs(draft_paragraphs)
        
        # TODO: Extract claimed_facts and citation_map from the generated draft_text
        # This is a mock implementation for now
        claimed_facts = [
            {
                "fact": "Research question focuses on key aspects",
                "supporting_sources": ["S1:p1"]
            },
            {
                "fact": "Data shows important trends",
                "supporting_sources": ["S1:p2"]
            },
            {
                "fact": "Historical development provides context",
                "supporting_sources": ["S1:p3"]
            }
        ]
        
        citation_map = {
            "introduction_claims": ["S1:p1", "S1:p2"],
            "background_context": ["S1:p3", "S1:p4"]
        }
        
        # Create draft content
        draft_content = f"# Draft: {planning.original_query}\n\n"
        draft_content += draft_text + "\n\n"
        
        draft_content += "## Claimed Facts\n\n"
        for fact in claimed_facts:
            draft_content += f"- {fact['fact']}\n"
            draft_content += f"  - Sources: {', '.join(fact['supporting_sources'])}\n\n"
        
        draft_content += "## Citation Map\n\n"
        for section, citations in citation_map.items():
            draft_content += f"### {section}\n"
            draft_content += f"Sources: {', '.join(citations)}\n\n"
        
        # Save draft to drafts directory
        draft_path = f"{output_dir}/{filename}_draft.md"
        with open(draft_path, 'w', encoding='utf-8') as f:
            f.write(draft_content)
        print(f"Draft saved to: {draft_path}")
        
        # Create and save final report
        final_content = f"# {planning.original_query}\n\n"
        final_content += draft_text + "\n\n"
        
        final_content += "## References\n\n"
        for fact in claimed_facts:
            final_content += f"- {fact['fact']}\n"
            final_content += f"  - Sources: {', '.join(fact['supporting_sources'])}\n\n"
        
        final_dir = "Final Report"
        ensure_directory(final_dir)
        final_path = f"{final_dir}/{filename}.md"
        with open(final_path, 'w', encoding='utf-8') as f:
            f.write(final_content)
        print(f"Final report saved to: {final_path}")
        
        return WritingOutput(
            draft_text=draft_text,
            claimed_facts=claimed_facts,
            citation_map=citation_map,
            original_query=planning.original_query  # Pass along the original query
        )
        
    def _generate_paragraphs(self, llm, outline: str, max_output_tokens: int, original_query: str) -> List[str]:
        """Generate content paragraph-by-paragraph while maintaining context between paragraphs."""
        paragraphs = []
        residue_context = ""
        
        # Determine how many paragraphs to generate based on typical length
        # This is an estimate and can be adjusted based on requirements
        estimated_paragraphs = 5
        tokens_per_paragraph = max(int(max_output_tokens / estimated_paragraphs), 200)
        
        print(f"WritingModule: Generating approximately {estimated_paragraphs} paragraphs")
        
        for i in range(estimated_paragraphs):
            try:
                # For the first paragraph, no residue is needed
                if i == 0:
                    current_paragraph = self._generate_single_paragraph(
                        llm=llm,
                        outline=outline,
                        residue_context="",
                        max_tokens=tokens_per_paragraph,
                        is_first=True,
                        original_query=original_query
                    )
                else:
                    # Extract residue from previous paragraph for context
                    residue = self._extract_paragraph_residue(paragraphs[-1])
                    residue_context = self._create_additional_context(residue)
                    
                    print(f"WritingModule: Using residue from paragraph {i}: {residue[:50]}...")
                    
                    current_paragraph = self._generate_single_paragraph(
                        llm=llm,
                        outline=outline,
                        residue_context=residue_context,
                        max_tokens=tokens_per_paragraph,
                        is_first=False,
                        original_query=original_query
                    )
                
                # Validate continuity between paragraphs
                if i > 0:
                    is_continuous = self._validate_paragraph_continuity(paragraphs[-1], current_paragraph)
                    if not is_continuous:
                        print(f"WritingModule: WARNING - Discontinuity detected between paragraphs {i} and {i+1}")
                        # Attempt to regenerate with more context if discontinuity detected
                        residue = self._extract_paragraph_residue(paragraphs[-1], extended=True)
                        residue_context = self._create_additional_context(residue, detailed=True)
                        
                        current_paragraph = self._generate_single_paragraph(
                            llm=llm,
                            outline=outline,
                            residue_context=residue_context,
                            max_tokens=tokens_per_paragraph,
                            is_first=False,
                            original_query=original_query
                        )
                
                paragraphs.append(current_paragraph)
                
                # Check if this appears to be the end of the content
                if self._is_content_complete(current_paragraph):
                    print(f"WritingModule: Content appears complete after {i+1} paragraphs")
                    break
                    
            except Exception as e:
                print(f"WritingModule: Error generating paragraph {i+1}: {str(e)}")
                # If we have at least one paragraph, return what we have
                if paragraphs:
                    break
                else:
                    raise
        
        return paragraphs

    def _generate_single_paragraph(self, llm, outline: str, residue_context: str, max_tokens: int, is_first: bool, original_query: str) -> str:
        """Generate a single paragraph with the given context."""
        try:
            prompt_text = self.prompt.format(
                original_query=original_query,
                outline=outline,
                max_tokens=max_tokens,
                residue_context=residue_context,
                topic=original_query  # Add topic parameter
            )
            # For Ollama, don't pass max_tokens
            if config_manager.config.provider == "ollama":
                response = llm.invoke(prompt_text)
            else:
                response = llm.invoke(prompt_text, max_tokens=max_tokens)
            paragraph = response.content  # Extract content from AIMessage object
            
            # Clean up the paragraph
            paragraph = paragraph.strip()
            
            # If this is not the first paragraph and it starts with a section title or heading,
            # remove it to maintain flow
            if not is_first and re.match(r'^(#+\s+|\*\*|__)?[A-Z][^.!?]*[.!?]', paragraph):
                paragraph = re.sub(r'^(#+\s+|\*\*|__)?[A-Z][^.!?]*[.!?]\s*', '', paragraph)
            
            return paragraph
            
        except Exception as e:
            print(f"WritingModule: Error in paragraph generation: {str(e)}")
            # Return a minimal valid paragraph if generation fails
            return "Content generation encountered an issue at this point."
    
    def _extract_paragraph_residue(self, paragraph: str, extended: bool = False) -> str:
        """Extract the last portion of a paragraph to use as context for the next paragraph."""
        # Default is to use the last sentence or two
        if not extended:
            # Split by sentences and take the last 1-2 sentences
            sentences = re.split(r'(?<=[.!?])\s+', paragraph.strip())
            if len(sentences) <= 2:
                return paragraph
            return " ".join(sentences[-2:])
        else:
            # For extended context, use up to half of the paragraph
            sentences = re.split(r'(?<=[.!?])\s+', paragraph.strip())
            half_point = max(len(sentences) // 2, 1)
            return " ".join(sentences[-half_point:])
    
    def _create_additional_context(self, residue: str, detailed: bool = False) -> str:
        """Create additional context from the extracted residue."""
        if not residue:
            return ""
            
        if detailed:
            return f"Previous paragraph ended with: {residue}\n\nContinue the flow of ideas directly from this point, maintaining cohesion and addressing the same topic."
        else:
            return f"Previous paragraph ended with: {residue}"
    
    def _combine_paragraphs(self, paragraphs: List[str]) -> str:
        """Combine generated paragraphs into a complete draft."""
        if not paragraphs:
            return ""
            
        # Join paragraphs with double newlines for clear separation
        return "\n\n".join(paragraphs)
    
    def _validate_paragraph_continuity(self, prev_paragraph: str, next_paragraph: str) -> bool:
        """Check if two paragraphs flow smoothly together."""
        if not prev_paragraph or not next_paragraph:
            return True
            
        # Extract key terms from the last sentence of previous paragraph
        last_sentence = re.split(r'(?<=[.!?])\s+', prev_paragraph.strip())[-1]
        key_terms = set(term.lower() for term in last_sentence.split() if len(term) > 4)
        
        # Extract first sentence of next paragraph
        first_sentence = re.split(r'(?<=[.!?])\s+', next_paragraph.strip())[0]
        
        # Check for term overlap
        matches = [term for term in key_terms if term in first_sentence.lower()]
        continuity_score = len(matches) / len(key_terms) if key_terms else 0
        
        # Consider paragraphs continuous if at least 20% of key terms match
        return continuity_score >= 0.2
    
    def _is_content_complete(self, paragraph: str) -> bool:
        """Check if the current paragraph appears to conclude the content."""
        conclusion_markers = [
            "in conclusion", "to summarize", "in summary", "to conclude",
            "finally,", "in closing", "ultimately", "to wrap up"
        ]
        
        paragraph_lower = paragraph.lower()
        
        # Check for conclusion markers
        for marker in conclusion_markers:
            if marker in paragraph_lower:
                return True
                
        # Check for the paragraph ending with a period and not a question or ellipsis
        if paragraph.strip().endswith('.') and not paragraph.strip().endswith('...') and not paragraph.strip().endswith('?'):
            return True
            
        return False
        
    def _validate_topic_continuity(self, planning: PlanningOutput) -> None:
        """Validate that outline stays on topic with original query.
        
        Logs a warning if potential topic drift is detected.
        Raises an exception if severe topic drift is detected.
        
        Allows for common generic section titles (Introduction, Background, etc.)
        and checks content goals for topical relevance when titles are generic.
        """
        # List of common generic section titles that are exempt from direct keyword matching
        generic_section_titles = {"introduction", "background", "methodology", "methods",
                                 "conclusion", "summary", "discussion", "results", "references",
                                 "appendix", "abstract", "overview"}
        
        # Extract section titles and content goals
        section_titles = [section.title for section in planning.outline]
        section_titles_text = ' '.join(section_titles).lower()
        
        # Extract content goals text for checking
        content_goals_text = ' '.join([' '.join(section.content_goals) for section in planning.outline]).lower()
        
        # Extract query terms
        query_terms = set(term.lower() for term in planning.original_query.split() if len(term) > 3)
        
        # Count how many key terms from the query appear in section titles
        matching_terms_in_titles = [term for term in query_terms if term in section_titles_text]
        
        # Count how many key terms from the query appear in content goals
        matching_terms_in_goals = [term for term in query_terms if term in content_goals_text]
        
        # Check if all sections are generic
        all_sections_generic = all(section.title.lower() in generic_section_titles for section in planning.outline)
        
        # If all sections are generic, use content goals for matching instead
        if all_sections_generic:
            match_ratio = len(matching_terms_in_goals) / len(query_terms) if query_terms else 0
            print(f"WritingModule: All section titles are generic, checking content goals for topic relevance")
            print(f"WritingModule: Content goals match ratio: {match_ratio:.2f}")
            
            if match_ratio < 0.2:  # Severe topic drift in content goals
                error_message = f"CRITICAL ERROR: Severe topic drift detected in outline content goals! Original query: '{planning.original_query}'"
                print(f"WritingModule: {error_message}")
                print(f"WritingModule: Only {len(matching_terms_in_goals)}/{len(query_terms)} key terms from query found in content goals")
                raise ValueError(f"{error_message}. Match ratio: {match_ratio:.2f}")
            return  # Exit early if all sections are generic but content goals are on topic
        
        # For non-generic sections, check if the titles contain query terms
        non_generic_sections = [section for section in planning.outline
                              if section.title.lower() not in generic_section_titles]
        
        if non_generic_sections:
            non_generic_titles_text = ' '.join([section.title for section in non_generic_sections]).lower()
            matching_terms_in_non_generic = [term for term in query_terms if term in non_generic_titles_text]
            non_generic_match_ratio = len(matching_terms_in_non_generic) / len(query_terms) if query_terms else 0
            
            if non_generic_match_ratio < 0.2:  # Severe topic drift in non-generic sections
                error_message = f"CRITICAL ERROR: Severe topic drift detected in outline! Original query: '{planning.original_query}'"
                print(f"WritingModule: {error_message}")
                print(f"WritingModule: Only {len(matching_terms_in_non_generic)}/{len(query_terms)} key terms from query found in non-generic section titles")
                print(f"WritingModule: Section titles: {', '.join(section_titles)}")
                raise ValueError(f"{error_message}. Match ratio: {non_generic_match_ratio:.2f}")
            elif non_generic_match_ratio < 0.3:  # Moderate topic drift in non-generic sections
                print(f"WritingModule: WARNING - Potential topic drift detected in outline! Original query: '{planning.original_query}'")
                print(f"WritingModule: Only {len(matching_terms_in_non_generic)}/{len(query_terms)} key terms from query found in non-generic section titles")
                print(f"WritingModule: Section titles: {', '.join(section_titles)}")
    
    def reflect(self, output_data: WritingOutput) -> ReflectionOutput:
        """Reflect on the writing results."""
        # Analyze content quality and citation coverage
        total_claims = len(output_data.claimed_facts)
        total_citations = len(set([
            cite for cites in output_data.citation_map.values()
            for cite in cites
        ]))
        
        # Check topic alignment in draft text
        draft_text_lower = output_data.draft_text.lower()
        query_terms = set(term.lower() for term in output_data.original_query.split() if len(term) > 3)
        
        # Check how many key terms from the query appear in the draft text
        matching_terms = [term for term in query_terms if term in draft_text_lower]
        topic_alignment_score = len(matching_terms) / len(query_terms) if query_terms else 0
        
        # Create issues list for topic drift if detected
        topic_drift_issues = []
        if topic_alignment_score < 0.5:  # Less than 50% of key query terms in draft
            topic_drift_issues.append({
                "type": "topic_drift",
                "detail": f"Draft has drifted from original query: '{output_data.original_query}'",
                "impact": "Content doesn't address user's request",
                "line_ref": "draft_text",
                "severity": "high"  # Mark as high severity to trigger pipeline halt
            })
            print(f"WritingModule: CRITICAL - Severe topic drift detected! Match ratio: {topic_alignment_score:.2f}")
        
        return ReflectionOutput(
            score=min((total_claims + total_citations) * 2, 10),
            strengths=[
                "All claims supported by citations",
                "Clear section structure maintained",
                "Key points effectively communicated"
            ],
            weaknesses=[
                "Some sections could be more detailed",
                "Citation density could be improved"
            ],
            issues=[{
                "type": "citation_depth",
                "detail": "Background section needs more specific citations",
                "impact": "Reduces verifiability of claims",
                "line_ref": "Background"
            }] + topic_drift_issues,
            suggested_actions=[{
                "module": "writing",
                "action": "Add more specific citations in background",
                "priority": "high"
            }] + ([{
                "module": "writing",
                "action": f"Rewrite content to focus on original topic: '{output_data.original_query}'",
                "priority": "critical"
            }] if topic_drift_issues else []),
            confidence=0.85,
            rerun=total_claims < 5
        )

# Register module instance with enhanced registry
from enhanced_core import enhanced_registry
enhanced_registry.register(WritingModule())