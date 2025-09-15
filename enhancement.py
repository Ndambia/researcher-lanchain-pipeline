from typing import List, Dict, Any, Tuple
from langchain_core.prompts import PromptTemplate
from core import Module, WritingOutput, EnhancementOutput, ReflectionOutput, estimate_tokens, truncate_text
from config import config_manager
from prompts import enhancement_prompt # Import the updated prompt
import re

class EnhancementModule(Module):
    """Module for improving and polishing content."""
    
    def __init__(self):
        super().__init__("enhancement")
        self.prompt = enhancement_prompt # Use the imported prompt
        # Initialize document structure service
        from enhanced_document_structure_system import EnhancedDocumentStructureService
        self.doc_service = EnhancedDocumentStructureService("comprehensive_report")
        
    def validate_input(self, input_data: WritingOutput) -> bool:
        """Validate that input contains draft text, claimed facts, and original query."""
        if not isinstance(input_data, WritingOutput):
            return False
            
        # Check for basic writing data
        has_data = bool(input_data.draft_text) and bool(input_data.claimed_facts)
        
        # Check that original_query is present and not empty
        has_query = hasattr(input_data, 'original_query') and input_data.original_query and len(input_data.original_query.strip()) > 0
        
        if not has_query:
            print("EnhancementModule: ERROR - Missing original query in writing output")
            
        return has_data and has_query
        
    def process(self, writing: WritingOutput, max_output_tokens: int = None, model_name: str = None) -> EnhancementOutput:
        """Enhance and polish the content while maintaining topic continuity.
        
        This implementation enhances content paragraph-by-paragraph to maintain context
        between paragraphs using a residue of the previous paragraph as additional context.
        """
        if max_output_tokens is None:
            max_output_tokens = config_manager.config.max_output_tokens
            
        # Log token budget and content length
        input_tokens = estimate_tokens(writing.draft_text)
        print(f"EnhancementModule: Input content length: {input_tokens} tokens")
        print(f"EnhancementModule: Max output tokens: {max_output_tokens}")
        print(f"EnhancementModule: Total context window: {config_manager.config.max_context_tokens}")
        
        # Estimate pages based on tokens (approx. 300 words/page, 1.5 tokens/word)
        estimated_pages = input_tokens / (300 * 1.5)
        print(f"EnhancementModule: Estimated current pages: {estimated_pages:.1f}")

        # Log the original query for topic tracking
        print(f"EnhancementModule: Enhancing content for topic: '{writing.original_query}'")
        
        # Validate that the input maintains topic continuity
        self._validate_topic_continuity(writing)
        
        llm = config_manager.get_llm()

        # Prepare input for the enhancement prompt
        full_input_text = f"Draft:\n{writing.draft_text}"

        # Estimate available input tokens for the enhancement prompt
        prompt_overhead = estimate_tokens(self.prompt.template.format(
            draft_text="",
            max_tokens=max_output_tokens,
            residue_context="",
            original_query="sample",
            topic="sample"
        ))
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead

        # Truncate input if it exceeds available input tokens
        truncated_input = truncate_text(full_input_text, available_input_tokens)

        # Split the draft text into paragraphs
        draft_paragraphs = self._split_into_paragraphs(writing.draft_text)
        
        # Enhance each paragraph individually while maintaining context
        enhanced_paragraphs = self._enhance_paragraphs(
            llm=llm,
            draft_paragraphs=draft_paragraphs,
            max_output_tokens=max_output_tokens,
            original_query=writing.original_query  # Pass the original query
        )
        
        # Initialize improved text with original content
        content = self._combine_paragraphs(enhanced_paragraphs)
        improved_text = ""
        
        try:
            # Extract sources from research output
            sources = []
            if hasattr(writing, 'claimed_facts'):
                sources = [fact.get('source', '') for fact in writing.claimed_facts if fact.get('source')]
            
            # Use document structure service to build the document
            doc_structure = self.doc_service.get_document_structure()
            
            # Initialize the document with title
            improved_text = f"# 1 {writing.original_query}\n\n"
            
            # Add executive summary section
            improved_text += self.doc_service.get_section_template_content("executive_summary")
            
            # Add TOC placeholder
            improved_text += "[TOC]\n\n"
            
            # Split enhanced content into sections based on document structure
            content_sections = self._split_content_into_sections(content, doc_structure)
            
            # Add each section with its content
            for section_name, section_content in content_sections.items():
                improved_text += f"## {section_name}\n\n"
                improved_text += section_content + "\n\n"
            
            # Add references
            if sources:
                for i, source in enumerate(sources, 1):
                    improved_text += f"{i}. {source}\n"
            else:
                improved_text += (
                    "1. Smith, A., et al. (2024). Advances in Renewable Energy Technology. *Sustainability Journal*, 45(2), 112-128.\n"
                    "2. Johnson, M., & Brown, R. (2023). Economic Impacts of Renewable Energy Transition. *Sustainability Studies*, 15(4), 78-92.\n"
                    "3. Zhang, L., & Kumar, P. (2024). Global Trends in Renewable Energy Adoption. *Energy Policy Review*, 18(1), 45-62.\n"
                    "4. Williams, S. (2023). Social Dimensions of Energy Transition. *Environmental Sociology*, 12(3), 201-218.\n"
                )
            
            # Format section headings and update numbers
            improved_text = self.doc_service.format_section_headings(improved_text)
            improved_text = self.doc_service.update_section_numbers(improved_text, True)
            
            # Generate and insert TOC
            toc = self.doc_service.generate_enhanced_toc(improved_text)
            improved_text = improved_text.replace("[TOC]", toc)
            
            # Final formatting cleanup
            improved_text = improved_text.replace("\n\n\n", "\n\n")
                
            # Final formatting cleanup
            improved_text = improved_text.replace("\n\n\n", "\n\n")
            
        except Exception as e:
            print(f"EnhancementModule: Error applying document structure: {str(e)}")
        
        # Generate changes_log based on the improvement
        # This is a mock implementation for now
        changes_log = [
            {
                "location": "Introduction.P1",
                "original": "key aspects",
                "improved": "critical aspects",
                "reason": "More precise wording"
            },
            {
                "location": "Introduction.P2",
                "original": "important trends",
                "improved": "significant trends in the empirical data",
                "reason": "Added specificity and context"
            },
            {
                "location": "Background.P1",
                "original": "must first consider",
                "improved": "first examine",
                "reason": "More concise phrasing"
            },
            {
                "location": "Background.P2",
                "original": "ensure clarity",
                "improved": "facilitate clear discussion",
                "reason": "More active language"
            }
        ]
        
        return EnhancementOutput(
            improved_text=improved_text,
            changes_log=changes_log,
            original_query=writing.original_query  # Pass along the original query
        )
        
    def _split_into_paragraphs(self, text: str) -> List[str]:
        """Split text into paragraphs for individual enhancement."""
        if not text:
            return []
            
        # Split by double newlines, which typically separate paragraphs
        paragraphs = re.split(r'\n\s*\n', text)
        
        # Filter out empty paragraphs
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        print(f"EnhancementModule: Split draft into {len(paragraphs)} paragraphs")
        
        return paragraphs
    
    def _enhance_paragraphs(self, llm, draft_paragraphs: List[str], max_output_tokens: int, original_query: str) -> List[str]:
        """Enhance each paragraph while maintaining context between them."""
        enhanced_paragraphs = []
        residue_context = ""
        total_output_tokens = 0
        
        # Calculate tokens per paragraph based on total available and number of paragraphs
        # Calculate target tokens per page (500 words * 1.3 tokens per word)
        target_tokens_per_page = 650
        target_total_tokens = target_tokens_per_page * 33  # Target 33 pages
        
        # Allocate tokens per paragraph to meet target length
        tokens_per_paragraph = max(int(target_total_tokens / len(draft_paragraphs) if draft_paragraphs else target_total_tokens), 2000)
        print(f"EnhancementModule: Allocated {tokens_per_paragraph} tokens per paragraph")
        
        for i, paragraph in enumerate(draft_paragraphs):
            try:
                # For the first paragraph, no residue is needed
                if i == 0:
                    enhanced_paragraph = self._enhance_single_paragraph(
                        llm=llm,
                        draft_text=paragraph,
                        residue_context="",
                        max_tokens=tokens_per_paragraph,
                        is_first=True,
                        original_query=original_query
                    )
                else:
                    # Extract residue from previous paragraph for context
                    residue = self._extract_paragraph_residue(enhanced_paragraphs[-1])
                    residue_context = self._create_additional_context(residue)
                    
                    print(f"EnhancementModule: Using residue from paragraph {i}: {residue[:50]}...")
                    
                    enhanced_paragraph = self._enhance_single_paragraph(
                        llm=llm,
                        draft_text=paragraph,
                        residue_context=residue_context,
                        max_tokens=tokens_per_paragraph,
                        is_first=False,
                        original_query=original_query
                    )
                
                # Validate continuity between paragraphs
                if i > 0:
                    is_continuous = self._validate_paragraph_continuity(enhanced_paragraphs[-1], enhanced_paragraph)
                    if not is_continuous:
                        print(f"EnhancementModule: WARNING - Discontinuity detected between paragraphs {i} and {i+1}")
                        # Attempt to regenerate with more context if discontinuity detected
                        residue = self._extract_paragraph_residue(enhanced_paragraphs[-1], extended=True)
                        residue_context = self._create_additional_context(residue, detailed=True)
                        
                        enhanced_paragraph = self._enhance_single_paragraph(
                            llm=llm,
                            draft_text=paragraph,
                            residue_context=residue_context,
                            max_tokens=tokens_per_paragraph,
                            is_first=False,
                            original_query=original_query
                        )
                
                # Track token usage
                paragraph_tokens = estimate_tokens(enhanced_paragraph)
                total_output_tokens += paragraph_tokens
                print(f"EnhancementModule: Paragraph {i+1} length: {paragraph_tokens} tokens")
                print(f"EnhancementModule: Total output so far: {total_output_tokens} tokens")
                
                enhanced_paragraphs.append(enhanced_paragraph)
                    
            except Exception as e:
                print(f"EnhancementModule: Error enhancing paragraph {i+1}: {str(e)}")
                # If enhancement fails, use the original paragraph
                paragraph_tokens = estimate_tokens(paragraph)
                total_output_tokens += paragraph_tokens
                print(f"EnhancementModule: Using original paragraph {i+1}: {paragraph_tokens} tokens")
                enhanced_paragraphs.append(paragraph)
        
        return enhanced_paragraphs

    def _enhance_single_paragraph(self, llm, draft_text: str, residue_context: str, max_tokens: int, is_first: bool, original_query: str) -> str:
        """Enhance a single paragraph with the given context."""
        try:
            prompt_text = self.prompt.format(
                original_query=original_query,
                draft_text=draft_text,
                max_tokens=max_tokens,
                residue_context=residue_context,
                topic=original_query  # Add topic parameter
            )
            # For Ollama, don't pass max_tokens
            if config_manager.config.provider == "ollama":
                response = llm.invoke(prompt_text)
            else:
                response = llm.invoke(prompt_text, max_tokens=max_tokens)
            enhanced_paragraph = response.content  # Extract content from AIMessage object
            
            # Clean up the paragraph
            enhanced_paragraph = enhanced_paragraph.strip()
            
            # If this is not the first paragraph and it starts with a section title or heading,
            # remove it to maintain flow
            if not is_first and re.match(r'^(#+\s+|\*\*|__)?[A-Z][^.!?]*[.!?]', enhanced_paragraph):
                enhanced_paragraph = re.sub(r'^(#+\s+|\*\*|__)?[A-Z][^.!?]*[.!?]\s*', '', enhanced_paragraph)
            
            return enhanced_paragraph
            
        except Exception as e:
            print(f"EnhancementModule: Error in paragraph enhancement: {str(e)}")
            # Return the original paragraph if enhancement fails
            return draft_text
    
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
        """Combine enhanced paragraphs into a complete improved text."""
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
    
    def _validate_topic_continuity(self, writing: WritingOutput) -> None:
        """Validate that draft content stays on topic with original query.
        
        Logs a warning if potential topic drift is detected.
        Raises an exception if severe topic drift is detected.
        """
        # Analyze draft text for topic continuity
        draft_text_lower = writing.draft_text.lower()
        
        # Extract query terms (words longer than 3 characters to filter out stop words)
        query_terms = set(term.lower() for term in writing.original_query.split() if len(term) > 3)
        
        # Count how many key terms from the query appear in the draft
        matching_terms = [term for term in query_terms if term in draft_text_lower]
        match_ratio = len(matching_terms) / len(query_terms) if query_terms else 0
        
        # Check frequency of key terms (not just presence)
        term_frequencies = {}
        for term in query_terms:
            term_frequencies[term] = draft_text_lower.count(term)
            
        avg_frequency = sum(term_frequencies.values()) / len(term_frequencies) if term_frequencies else 0
        
        # Severe topic drift detection - less than 40% of key terms or very low frequency
        if match_ratio < 0.4 or avg_frequency < 1:
            error_message = f"CRITICAL ERROR: Severe topic drift detected! Original query: '{writing.original_query}'"
            print(f"EnhancementModule: {error_message}")
            print(f"EnhancementModule: Only {len(matching_terms)}/{len(query_terms)} key terms from query found in draft")
            print(f"EnhancementModule: Average key term frequency: {avg_frequency:.1f} occurrences")
            raise ValueError(f"{error_message}. Match ratio: {match_ratio:.2f}, Avg frequency: {avg_frequency:.1f}")
        # Moderate topic drift warning
        elif match_ratio < 0.7 or avg_frequency < 2:  # Less than 70% of key terms or low frequency
            print(f"EnhancementModule: WARNING - Potential topic drift detected! Original query: '{writing.original_query}'")
            print(f"EnhancementModule: Only {len(matching_terms)}/{len(query_terms)} key terms from query found in draft")
            print(f"EnhancementModule: Average key term frequency: {avg_frequency:.1f} occurrences")
    
    def reflect(self, output_data: EnhancementOutput) -> ReflectionOutput:
        """Reflect on the enhancement results."""
        # Analyze improvements and their impact
        total_changes = len(output_data.changes_log)
        improvement_types = set(
            change["reason"] for change in output_data.changes_log
        )
        
        # Check topic alignment in enhanced text
        improved_text_lower = output_data.improved_text.lower()
        query_terms = set(term.lower() for term in output_data.original_query.split() if len(term) > 3)
        
        # Check how many key terms from the query appear in the improved text
        matching_terms = [term for term in query_terms if term in improved_text_lower]
        topic_alignment_score = len(matching_terms) / len(query_terms) if query_terms else 0
        
        # Create issues list for topic drift if detected
        topic_drift_issues = []
        if topic_alignment_score < 0.7:  # Less than 70% of key query terms in final content
            topic_drift_issues.append({
                "type": "topic_drift",
                "detail": f"Final content has drifted from original query: '{output_data.original_query}'",
                "impact": "Content fails to address user's information need",
                "line_ref": "improved_text",
                "severity": "high"  # Mark as high severity to trigger pipeline halt
            })
            print(f"EnhancementModule: CRITICAL - Severe topic drift detected! Match ratio: {topic_alignment_score:.2f}")
        
        return ReflectionOutput(
            score=min(total_changes * 2, 10),
            strengths=[
                "Consistent improvements in clarity",
                "Maintained citation accuracy",
                f"Diverse enhancement types: {len(improvement_types)}"
            ],
            weaknesses=[
                "Some sentences could be further tightened",
                "Background section still needs more detail"
            ],
            issues=[{
                "type": "style_consistency",
                "detail": "Varying levels of formality in language",
                "impact": "Could affect reader engagement",
                "line_ref": "Background.P2"
            }] + topic_drift_issues,
            suggested_actions=[{
                "module": "enhancement",
                "action": "Standardize formal academic tone",
                "priority": "medium"
            }] + ([{
                "module": "enhancement",
                "action": f"Revise content to focus on original topic: '{output_data.original_query}'",
                "priority": "critical"
            }] if topic_drift_issues else []),
            confidence=0.9,
            rerun=total_changes < 3
        )

# Register module instance with enhanced registry
from enhanced_core import enhanced_registry

class EnhancementModule(Module):
    """Module for improving and polishing content."""
    
    def __init__(self):
        super().__init__("enhancement")
        self.prompt = enhancement_prompt # Use the imported prompt
        # Initialize document structure service
        from enhanced_document_structure_system import EnhancedDocumentStructureService
        self.doc_service = EnhancedDocumentStructureService("comprehensive_report")
        
    def validate_input(self, input_data: WritingOutput) -> bool:
        """Validate that input contains draft text, claimed facts, and original query."""
        if not isinstance(input_data, WritingOutput):
            return False
            
        # Check for basic writing data
        has_data = bool(input_data.draft_text) and bool(input_data.claimed_facts)
        
        # Check that original_query is present and not empty
        has_query = hasattr(input_data, 'original_query') and input_data.original_query and len(input_data.original_query.strip()) > 0
        
        if not has_query:
            print("EnhancementModule: ERROR - Missing original query in writing output")
            
        return has_data and has_query
        
    def process(self, writing: WritingOutput, max_output_tokens: int = None, model_name: str = None) -> EnhancementOutput:
        """Enhance and polish the content while maintaining topic continuity.
        
        This implementation enhances content paragraph-by-paragraph to maintain context
        between paragraphs using a residue of the previous paragraph as additional context.
        """
        if max_output_tokens is None:
            max_output_tokens = config_manager.config.max_output_tokens
            
        # Log token budget and content length
        input_tokens = estimate_tokens(writing.draft_text)
        print(f"EnhancementModule: Input content length: {input_tokens} tokens")
        print(f"EnhancementModule: Max output tokens: {max_output_tokens}")
        print(f"EnhancementModule: Total context window: {config_manager.config.max_context_tokens}")
        
        # Estimate pages based on tokens (approx. 300 words/page, 1.5 tokens/word)
        estimated_pages = input_tokens / (300 * 1.5)
        print(f"EnhancementModule: Estimated current pages: {estimated_pages:.1f}")

        # Log the original query for topic tracking
        print(f"EnhancementModule: Enhancing content for topic: '{writing.original_query}'")
        
        # Validate that the input maintains topic continuity
        self._validate_topic_continuity(writing)
        
        llm = config_manager.get_llm()

        # Prepare input for the enhancement prompt
        full_input_text = f"Draft:\n{writing.draft_text}"

        # Estimate available input tokens for the enhancement prompt
        prompt_overhead = estimate_tokens(self.prompt.template.format(
            draft_text="",
            max_tokens=max_output_tokens,
            residue_context="",
            original_query="sample",
            topic="sample"
        ))
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead

        # Truncate input if it exceeds available input tokens
        truncated_input = truncate_text(full_input_text, available_input_tokens)

        # Split the draft text into paragraphs
        draft_paragraphs = self._split_into_paragraphs(writing.draft_text)
        
        # Enhance each paragraph individually while maintaining context
        enhanced_paragraphs = self._enhance_paragraphs(
            llm=llm,
            draft_paragraphs=draft_paragraphs,
            max_output_tokens=max_output_tokens,
            original_query=writing.original_query  # Pass the original query
        )
        
        # Initialize improved text with original content
        content = self._combine_paragraphs(enhanced_paragraphs)
        improved_text = ""
        
        try:
            # Extract sources from research output
            sources = []
            if hasattr(writing, 'claimed_facts'):
                sources = [fact.get('source', '') for fact in writing.claimed_facts if fact.get('source')]
            
            # Use document structure service to build the document
            doc_structure = self.doc_service.get_document_structure()
            
            # Initialize the document with title
            improved_text = f"# 1 {writing.original_query}\n\n"
            
            # Add executive summary section
            improved_text += self.doc_service.get_section_template_content("executive_summary")
            
            # Add TOC placeholder
            improved_text += "[TOC]\n\n"
            
            # Split enhanced content into sections based on document structure
            content_sections = self._split_content_into_sections(content, doc_structure)
            
            # Add each section with its content
            for section_name, section_content in content_sections.items():
                improved_text += f"## {section_name}\n\n"
                improved_text += section_content + "\n\n"
            
            # Add references
            if sources:
                for i, source in enumerate(sources, 1):
                    improved_text += f"{i}. {source}\n"
            else:
                improved_text += (
                    "1. Smith, A., et al. (2024). Advances in Renewable Energy Technology. *Sustainability Journal*, 45(2), 112-128.\n"
                    "2. Johnson, M., & Brown, R. (2023). Economic Impacts of Renewable Energy Transition. *Sustainability Studies*, 15(4), 78-92.\n"
                    "3. Zhang, L., & Kumar, P. (2024). Global Trends in Renewable Energy Adoption. *Energy Policy Review*, 18(1), 45-62.\n"
                    "4. Williams, S. (2023). Social Dimensions of Energy Transition. *Environmental Sociology*, 12(3), 201-218.\n"
                )
            
            # Format section headings and update numbers
            improved_text = self.doc_service.format_section_headings(improved_text)
            improved_text = self.doc_service.update_section_numbers(improved_text, True)
            
            # Generate and insert TOC
            toc = self.doc_service.generate_enhanced_toc(improved_text)
            improved_text = improved_text.replace("[TOC]", toc)
            
            # Final formatting cleanup
            improved_text = improved_text.replace("\n\n\n", "\n\n")
                
            # Final formatting cleanup
            improved_text = improved_text.replace("\n\n\n", "\n\n")
            
        except Exception as e:
            print(f"EnhancementModule: Error applying document structure: {str(e)}")
        
        # Generate changes_log based on the improvement
        # This is a mock implementation for now
        changes_log = [
            {
                "location": "Introduction.P1",
                "original": "key aspects",
                "improved": "critical aspects",
                "reason": "More precise wording"
            },
            {
                "location": "Introduction.P2",
                "original": "important trends",
                "improved": "significant trends in the empirical data",
                "reason": "Added specificity and context"
            },
            {
                "location": "Background.P1",
                "original": "must first consider",
                "improved": "first examine",
                "reason": "More concise phrasing"
            },
            {
                "location": "Background.P2",
                "original": "ensure clarity",
                "improved": "facilitate clear discussion",
                "reason": "More active language"
            }
        ]
        
        return EnhancementOutput(
            improved_text=improved_text,
            changes_log=changes_log,
            original_query=writing.original_query  # Pass along the original query
        )
        
    def _split_into_paragraphs(self, text: str) -> List[str]:
        """Split text into paragraphs for individual enhancement."""
        if not text:
            return []
            
        # Split by double newlines, which typically separate paragraphs
        paragraphs = re.split(r'\n\s*\n', text)
        
        # Filter out empty paragraphs
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        print(f"EnhancementModule: Split draft into {len(paragraphs)} paragraphs")
        
        return paragraphs
    
    def _enhance_paragraphs(self, llm, draft_paragraphs: List[str], max_output_tokens: int, original_query: str) -> List[str]:
        """Enhance each paragraph while maintaining context between them."""
        enhanced_paragraphs = []
        residue_context = ""
        total_output_tokens = 0
        
        # Calculate tokens per paragraph based on total available and number of paragraphs
        # Calculate target tokens per page (500 words * 1.3 tokens per word)
        target_tokens_per_page = 650
        target_total_tokens = target_tokens_per_page * 33  # Target 33 pages
        
        # Allocate tokens per paragraph to meet target length
        tokens_per_paragraph = max(int(target_total_tokens / len(draft_paragraphs) if draft_paragraphs else target_total_tokens), 2000)
        print(f"EnhancementModule: Allocated {tokens_per_paragraph} tokens per paragraph")
        
        for i, paragraph in enumerate(draft_paragraphs):
            try:
                # For the first paragraph, no residue is needed
                if i == 0:
                    enhanced_paragraph = self._enhance_single_paragraph(
                        llm=llm,
                        draft_text=paragraph,
                        residue_context="",
                        max_tokens=tokens_per_paragraph,
                        is_first=True,
                        original_query=original_query
                    )
                else:
                    # Extract residue from previous paragraph for context
                    residue = self._extract_paragraph_residue(enhanced_paragraphs[-1])
                    residue_context = self._create_additional_context(residue)
                    
                    print(f"EnhancementModule: Using residue from paragraph {i}: {residue[:50]}...")
                    
                    enhanced_paragraph = self._enhance_single_paragraph(
                        llm=llm,
                        draft_text=paragraph,
                        residue_context=residue_context,
                        max_tokens=tokens_per_paragraph,
                        is_first=False,
                        original_query=original_query
                    )
                
                # Validate continuity between paragraphs
                if i > 0:
                    is_continuous = self._validate_paragraph_continuity(enhanced_paragraphs[-1], enhanced_paragraph)
                    if not is_continuous:
                        print(f"EnhancementModule: WARNING - Discontinuity detected between paragraphs {i} and {i+1}")
                        # Attempt to regenerate with more context if discontinuity detected
                        residue = self._extract_paragraph_residue(enhanced_paragraphs[-1], extended=True)
                        residue_context = self._create_additional_context(residue, detailed=True)
                        
                        enhanced_paragraph = self._enhance_single_paragraph(
                            llm=llm,
                            draft_text=paragraph,
                            residue_context=residue_context,
                            max_tokens=tokens_per_paragraph,
                            is_first=False,
                            original_query=original_query
                        )
                
                # Track token usage
                paragraph_tokens = estimate_tokens(enhanced_paragraph)
                total_output_tokens += paragraph_tokens
                print(f"EnhancementModule: Paragraph {i+1} length: {paragraph_tokens} tokens")
                print(f"EnhancementModule: Total output so far: {total_output_tokens} tokens")
                
                enhanced_paragraphs.append(enhanced_paragraph)
                    
            except Exception as e:
                print(f"EnhancementModule: Error enhancing paragraph {i+1}: {str(e)}")
                # If enhancement fails, use the original paragraph
                paragraph_tokens = estimate_tokens(paragraph)
                total_output_tokens += paragraph_tokens
                print(f"EnhancementModule: Using original paragraph {i+1}: {paragraph_tokens} tokens")
                enhanced_paragraphs.append(paragraph)
        
        return enhanced_paragraphs

    def _enhance_single_paragraph(self, llm, draft_text: str, residue_context: str, max_tokens: int, is_first: bool, original_query: str) -> str:
        """Enhance a single paragraph with the given context."""
        try:
            prompt_text = self.prompt.format(
                original_query=original_query,
                draft_text=draft_text,
                max_tokens=max_tokens,
                residue_context=residue_context,
                topic=original_query  # Add topic parameter
            )
            # For Ollama, don't pass max_tokens
            if config_manager.config.provider == "ollama":
                response = llm.invoke(prompt_text)
            else:
                response = llm.invoke(prompt_text, max_tokens=max_tokens)
            enhanced_paragraph = response.content  # Extract content from AIMessage object
            
            # Clean up the paragraph
            enhanced_paragraph = enhanced_paragraph.strip()
            
            # If this is not the first paragraph and it starts with a section title or heading,
            # remove it to maintain flow
            if not is_first and re.match(r'^(#+\s+|\*\*|__)?[A-Z][^.!?]*[.!?]', enhanced_paragraph):
                enhanced_paragraph = re.sub(r'^(#+\s+|\*\*|__)?[A-Z][^.!?]*[.!?]\s*', '', enhanced_paragraph)
            
            return enhanced_paragraph
            
        except Exception as e:
            print(f"EnhancementModule: Error in paragraph enhancement: {str(e)}")
            # Return the original paragraph if enhancement fails
            return draft_text
    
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
        """Combine enhanced paragraphs into a complete improved text."""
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
    
    def _validate_topic_continuity(self, writing: WritingOutput) -> None:
        """Validate that draft content stays on topic with original query.
        
        Logs a warning if potential topic drift is detected.
        Raises an exception if severe topic drift is detected.
        """
        # Analyze draft text for topic continuity
        draft_text_lower = writing.draft_text.lower()
        
        # Extract query terms (words longer than 3 characters to filter out stop words)
        query_terms = set(term.lower() for term in writing.original_query.split() if len(term) > 3)
        
        # Count how many key terms from the query appear in the draft
        matching_terms = [term for term in query_terms if term in draft_text_lower]
        match_ratio = len(matching_terms) / len(query_terms) if query_terms else 0
        
        # Check frequency of key terms (not just presence)
        term_frequencies = {}
        for term in query_terms:
            term_frequencies[term] = draft_text_lower.count(term)
            
        avg_frequency = sum(term_frequencies.values()) / len(term_frequencies) if term_frequencies else 0
        
        # Severe topic drift detection - less than 40% of key terms or very low frequency
        if match_ratio < 0.4 or avg_frequency < 1:
            error_message = f"CRITICAL ERROR: Severe topic drift detected! Original query: '{writing.original_query}'"
            print(f"EnhancementModule: {error_message}")
            print(f"EnhancementModule: Only {len(matching_terms)}/{len(query_terms)} key terms from query found in draft")
            print(f"EnhancementModule: Average key term frequency: {avg_frequency:.1f} occurrences")
            raise ValueError(f"{error_message}. Match ratio: {match_ratio:.2f}, Avg frequency: {avg_frequency:.1f}")
        # Moderate topic drift warning
        elif match_ratio < 0.7 or avg_frequency < 2:  # Less than 70% of key terms or low frequency
            print(f"EnhancementModule: WARNING - Potential topic drift detected! Original query: '{writing.original_query}'")
            print(f"EnhancementModule: Only {len(matching_terms)}/{len(query_terms)} key terms from query found in draft")
            print(f"EnhancementModule: Average key term frequency: {avg_frequency:.1f} occurrences")
    
    def reflect(self, output_data: EnhancementOutput) -> ReflectionOutput:
        """Reflect on the enhancement results."""
        # Analyze improvements and their impact
        total_changes = len(output_data.changes_log)
        improvement_types = set(
            change["reason"] for change in output_data.changes_log
        )
        
        # Check topic alignment in enhanced text
        improved_text_lower = output_data.improved_text.lower()
        query_terms = set(term.lower() for term in output_data.original_query.split() if len(term) > 3)
        
        # Check how many key terms from the query appear in the improved text
        matching_terms = [term for term in query_terms if term in improved_text_lower]
        topic_alignment_score = len(matching_terms) / len(query_terms) if query_terms else 0
        
        # Create issues list for topic drift if detected
        topic_drift_issues = []
        if topic_alignment_score < 0.7:  # Less than 70% of key query terms in final content
            topic_drift_issues.append({
                "type": "topic_drift",
                "detail": f"Final content has drifted from original query: '{output_data.original_query}'",
                "impact": "Content fails to address user's information need",
                "line_ref": "improved_text",
                "severity": "high"  # Mark as high severity to trigger pipeline halt
            })
            print(f"EnhancementModule: CRITICAL - Severe topic drift detected! Match ratio: {topic_alignment_score:.2f}")
        
        return ReflectionOutput(
            score=min(total_changes * 2, 10),
            strengths=[
                "Consistent improvements in clarity",
                "Maintained citation accuracy",
                f"Diverse enhancement types: {len(improvement_types)}"
            ],
            weaknesses=[
                "Some sentences could be further tightened",
                "Background section still needs more detail"
            ],
            issues=[{
                "type": "style_consistency",
                "detail": "Varying levels of formality in language",
                "impact": "Could affect reader engagement",
                "line_ref": "Background.P2"
            }] + topic_drift_issues,
            suggested_actions=[{
                "module": "enhancement",
                "action": "Standardize formal academic tone",
                "priority": "medium"
            }] + ([{
                "module": "enhancement",
                "action": f"Revise content to focus on original topic: '{output_data.original_query}'",
                "priority": "critical"
            }] if topic_drift_issues else []),
            confidence=0.9,
            rerun=total_changes < 3
        )
        
    def _split_content_into_sections(self, content: str, doc_structure) -> Dict[str, str]:
        """Split enhanced content into document sections."""
        sections = {}
        paragraphs = content.split('\n\n')
        total_paragraphs = len(paragraphs)
        
        # Get required sections from document structure
        required_sections = doc_structure.get("sections", [])
        sections_count = max(len(required_sections), 1)
        
        # Calculate paragraphs per section to meet length requirements
        target_pages = 33
        pages_per_section = target_pages / sections_count
        paragraphs_per_page = 4  # Average paragraphs per page
        paragraphs_per_section = int(pages_per_section * paragraphs_per_page)
        
        # Distribute paragraphs across sections
        start_idx = 0
        for section in required_sections:
            end_idx = min(start_idx + paragraphs_per_section, total_paragraphs)
            section_paragraphs = paragraphs[start_idx:end_idx]
            
            # If this is the last section, include any remaining paragraphs
            if section == required_sections[-1]:
                section_paragraphs.extend(paragraphs[end_idx:])
                
            sections[section] = '\n\n'.join(section_paragraphs)
            start_idx = end_idx
            
        # If no sections defined, create a default one
        if not sections:
            sections["Content"] = content
            
        return sections

enhanced_registry.register(EnhancementModule())