from typing import List, Dict, Any
from langchain.prompts import PromptTemplate
from core import Module, ResearchOutput, OutlineSection, PlanningOutput, ReflectionOutput, estimate_tokens, truncate_text
from config import config_manager
from prompts import planning_prompt # Import the updated prompt

class PlanningModule(Module):
    """Module for converting research into a structured content outline."""
    
    def __init__(self):
        super().__init__("planning")
        self.prompt = planning_prompt # Use the imported prompt
        
    def validate_input(self, input_data: ResearchOutput) -> bool:
        """Validate that input contains research data."""
        if not isinstance(input_data, ResearchOutput):
            return False
        return len(input_data.sources) > 0 and len(input_data.research_summary) > 0
        
    def process(self, research: ResearchOutput, max_output_tokens: int = None) -> PlanningOutput:
        """Process research data into a structured outline."""
        if max_output_tokens is None:
            max_output_tokens = config_manager.config.max_output_tokens

        llm = config_manager.get_llm()

        # Prepare input for the planning prompt
        research_notes_str = "\n".join(research.research_summary)
        sources_str = "\n".join([f"Source {s.source_id}: {s.title} - {s.snippet}" for s in research.sources])
        
        full_input_text = f"Research Notes:\n{research_notes_str}\n\nSources:\n{sources_str}"

        # Estimate available input tokens for the planning prompt
        prompt_overhead = estimate_tokens(self.prompt.template.format(research_notes="", deliverable_type="article", max_tokens=max_output_tokens))
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead

        # Truncate input if it exceeds available input tokens
        truncated_input = truncate_text(full_input_text, available_input_tokens)

        # Generate outline using the LLM
        outline_json_str = llm.predict(
            self.prompt.format(
                research_notes=truncated_input,
                deliverable_type="article", # Assuming 'article' for now, can be dynamic
                max_tokens=max_output_tokens
            ),
            max_tokens=max_output_tokens # Pass max_tokens to LLM call
        )
        
        # TODO: Parse the JSON string into PlanningOutput dataclass
        # This is a mock implementation for now
        outline = [
            OutlineSection(
                title="Introduction",
                content_goals=[
                    "Present key research question",
                    "Summarize main findings",
                    "Outline document structure"
                ],
                source_refs=["S1"],
                token_budget=500,
                subtasks=["Create engaging hook"]
            ),
            OutlineSection(
                title="Background",
                content_goals=[
                    "Provide context from sources",
                    "Define key terms",
                    "Explain significance"
                ],
                source_refs=["S1"],
                token_budget=800,
                subtasks=["Add historical timeline"]
            )
        ]
        
        section_source_map = {
            "Introduction": ["S1:p1", "S1:p2"],
            "Background": ["S1:p3", "S1:p4"]
        }
        
        return PlanningOutput(
            outline=outline,
            section_source_map=section_source_map
        )
        
    def reflect(self, output_data: PlanningOutput) -> ReflectionOutput:
        """Reflect on the planning results."""
        # Analyze outline coverage and structure
        total_sections = len(output_data.outline)
        total_sources_used = len(set([
            source for sources in output_data.section_source_map.values()
            for source in sources
        ]))
        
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
            }],
            suggested_actions=[{
                "module": "research",
                "action": "Find additional background sources",
                "priority": "medium"
            }],
            confidence=0.8,
            rerun=total_sections < 3
        )

# Register module instance
from core import registry
registry.register(PlanningModule())