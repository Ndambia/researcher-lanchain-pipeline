from typing import List, Dict, Any, Union
from langchain_core.prompts import PromptTemplate
from core import (
    Module, ResearchOutput, PlanningOutput, 
    WritingOutput, EnhancementOutput, ReflectionOutput,
    estimate_tokens, truncate_text
)
from config import config_manager
from prompts import reflection_prompt # Import the updated prompt

class ReflectionModule(Module):
    """Module for assessing quality and suggesting improvements."""
    
    def __init__(self):
        super().__init__("reflection")
        self.prompt = reflection_prompt # Use the imported prompt
        
    def validate_input(self, input_data: Union[ResearchOutput, PlanningOutput, WritingOutput, EnhancementOutput]) -> bool:
        """Validate that input is a valid module output."""
        valid_types = (ResearchOutput, PlanningOutput, WritingOutput, EnhancementOutput)
        return isinstance(input_data, valid_types)
        
    def process(self, module_output: Union[ResearchOutput, PlanningOutput, WritingOutput, EnhancementOutput], max_output_tokens: int = None) -> ReflectionOutput:
        """Assess output quality and suggest improvements."""
        if max_output_tokens is None:
            max_output_tokens = config_manager.config.max_output_tokens

        llm = config_manager.get_llm()

        # Convert module_output to a string representation for the prompt
        # This needs to be robust for different output types
        if isinstance(module_output, ResearchOutput):
            input_text = f"Research Output:\nSummary: {module_output.research_summary}\nSources: {[s.title for s in module_output.sources]}"
        elif isinstance(module_output, PlanningOutput):
            input_text = f"Planning Output:\nOutline: {[s.title for s in module_output.outline]}"
        elif isinstance(module_output, WritingOutput):
            input_text = f"Writing Output:\nDraft: {module_output.draft_text[:200]}..." # Truncate for reflection input
        elif isinstance(module_output, EnhancementOutput):
            input_text = f"Enhancement Output:\nImproved Text: {module_output.improved_text[:200]}...\nChanges: {module_output.changes_log}"
        else:
            input_text = str(module_output) # Fallback

        # Estimate available input tokens for the reflection prompt
        prompt_overhead = estimate_tokens(self.prompt.template.format(module_output="", max_tokens=max_output_tokens))
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead

        # Truncate input if it exceeds available input tokens
        truncated_input = truncate_text(input_text, available_input_tokens)

        # Generate reflection using the LLM
        prompt_text = self.prompt.format(
            module_output=truncated_input,
            max_tokens=max_output_tokens
        )
        
        # For Ollama, don't pass max_tokens parameter
        if config_manager.config.provider == "ollama":
            response = llm.invoke(prompt_text)
        else:
            response = llm.invoke(prompt_text, max_tokens=max_output_tokens)
            
        reflection_json_str = response.content  # Extract content from AIMessage object
        
        # TODO: Parse the JSON string into ReflectionOutput dataclass
        # This is a mock implementation that adapts to different input types
        
        if isinstance(module_output, ResearchOutput):
            return self._reflect_on_research(module_output)
        elif isinstance(module_output, PlanningOutput):
            return self._reflect_on_planning(module_output)
        elif isinstance(module_output, WritingOutput):
            return self._reflect_on_writing(module_output)
        else:  # EnhancementOutput
            return self._reflect_on_enhancement(module_output)
            
    def _reflect_on_research(self, research: ResearchOutput) -> ReflectionOutput:
        """Reflect on research output quality."""
        return ReflectionOutput(
            score=8,
            strengths=[
                "Diverse source selection",
                "Clear research summary",
                "High confidence sources"
            ],
            weaknesses=[
                "Limited number of sources",
                "Some gaps in coverage"
            ],
            issues=[{
                "type": "coverage",
                "detail": "Missing recent sources",
                "impact": "Could miss latest developments",
                "line_ref": "sources[0]"
            }],
            suggested_actions=[{
                "module": "research",
                "action": "Find sources from past year",
                "priority": "high"
            }],
            confidence=0.85,
            rerun=True
        )
        
    def _reflect_on_planning(self, planning: PlanningOutput) -> ReflectionOutput:
        """Reflect on planning output quality."""
        return ReflectionOutput(
            score=7,
            strengths=[
                "Logical section organization",
                "Clear content goals",
                "Good source mapping"
            ],
            weaknesses=[
                "Some sections light on detail",
                "Uneven source distribution"
            ],
            issues=[{
                "type": "structure",
                "detail": "Background section needs expansion",
                "impact": "May lack context",
                "line_ref": "outline[1]"
            }],
            suggested_actions=[{
                "module": "planning",
                "action": "Expand background section",
                "priority": "medium"
            }],
            confidence=0.8,
            rerun=False
        )
        
    def _reflect_on_writing(self, writing: WritingOutput) -> ReflectionOutput:
        """Reflect on writing output quality."""
        return ReflectionOutput(
            score=9,
            strengths=[
                "Well-supported claims",
                "Clear writing style",
                "Good citation usage"
            ],
            weaknesses=[
                "Some paragraphs need expansion",
                "Citation density could improve"
            ],
            issues=[{
                "type": "content",
                "detail": "Third paragraph lacks depth",
                "impact": "Key point underdeveloped",
                "line_ref": "P3"
            }],
            suggested_actions=[{
                "module": "writing",
                "action": "Expand third paragraph",
                "priority": "high"
            }],
            confidence=0.9,
            rerun=False
        )
        
    def _reflect_on_enhancement(self, enhancement: EnhancementOutput) -> ReflectionOutput:
        """Reflect on enhancement output quality."""
        return ReflectionOutput(
            score=8,
            strengths=[
                "Improved clarity",
                "Better word choice",
                "Maintained accuracy"
            ],
            weaknesses=[
                "Some awkward transitions",
                "Inconsistent tone"
            ],
            issues=[{
                "type": "style",
                "detail": "Tone shifts between formal/informal",
                "impact": "Affects readability",
                "line_ref": "P2"
            }],
            suggested_actions=[{
                "module": "enhancement",
                "action": "Standardize tone",
                "priority": "medium"
            }],
            confidence=0.85,
            rerun=True
        )
        
    def reflect(self, output_data: ReflectionOutput) -> ReflectionOutput:
        """Meta-reflection on reflection results."""
        # Analyze reflection quality
        has_actionable_feedback = any(
            action["priority"] == "high"
            for action in output_data.suggested_actions
        )
        
        return ReflectionOutput(
            score=9 if has_actionable_feedback else 7,
            strengths=[
                "Comprehensive analysis",
                "Clear action items",
                "Evidence-based feedback"
            ],
            weaknesses=[
                "Could provide more specific examples",
                "Some suggestions need more detail"
            ],
            issues=[{
                "type": "detail",
                "detail": "Action items could be more specific",
                "impact": "May be unclear how to implement",
                "line_ref": "suggested_actions"
            }],
            suggested_actions=[{
                "module": "reflection",
                "action": "Add specific examples to suggestions",
                "priority": "medium"
            }],
            confidence=0.9,
            rerun=False
        )

# Register module instance with enhanced registry
from enhanced_core import enhanced_registry
enhanced_registry.register(ReflectionModule())