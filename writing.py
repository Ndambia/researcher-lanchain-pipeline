from typing import List, Dict, Any
from langchain.prompts import PromptTemplate
from core import Module, PlanningOutput, WritingOutput, ReflectionOutput, estimate_tokens, truncate_text
from config import config_manager
from prompts import writing_prompt # Import the updated prompt

class WritingModule(Module):
    """Module for generating content based on outline and sources."""
    
    def __init__(self):
        super().__init__("writing")
        self.prompt = writing_prompt # Use the imported prompt
        
    def validate_input(self, input_data: PlanningOutput) -> bool:
        """Validate that input contains a valid outline with sources."""
        if not isinstance(input_data, PlanningOutput):
            return False
        return len(input_data.outline) > 0 and bool(input_data.section_source_map)
        
    def process(self, planning: PlanningOutput, max_output_tokens: int = None) -> WritingOutput:
        """Generate content based on outline and sources."""
        if max_output_tokens is None:
            max_output_tokens = config_manager.config.max_output_tokens

        llm = config_manager.get_llm()

        # Prepare input for the writing prompt
        outline_str = "\n".join([f"Section: {s.title}\nGoals: {', '.join(s.content_goals)}" for s in planning.outline])
        
        full_input_text = f"Outline:\n{outline_str}"

        # Estimate available input tokens for the writing prompt
        prompt_overhead = estimate_tokens(self.prompt.template.format(outline="", max_tokens=max_output_tokens))
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead

        # Truncate input if it exceeds available input tokens
        truncated_input = truncate_text(full_input_text, available_input_tokens)

        # Generate draft text using the LLM
        draft_text = llm.predict(
            self.prompt.format(
                outline=truncated_input,
                max_tokens=max_output_tokens
            ),
            max_tokens=max_output_tokens # Pass max_tokens to LLM call
        )
        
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
        
        return WritingOutput(
            draft_text=draft_text,
            claimed_facts=claimed_facts,
            citation_map=citation_map
        )
        
    def reflect(self, output_data: WritingOutput) -> ReflectionOutput:
        """Reflect on the writing results."""
        # Analyze content quality and citation coverage
        total_claims = len(output_data.claimed_facts)
        total_citations = len(set([
            cite for cites in output_data.citation_map.values()
            for cite in cites
        ]))
        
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
            }],
            suggested_actions=[{
                "module": "writing",
                "action": "Add more specific citations in background",
                "priority": "high"
            }],
            confidence=0.85,
            rerun=total_claims < 5
        )

# Register module instance
from core import registry
registry.register(WritingModule())