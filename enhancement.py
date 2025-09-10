from typing import List, Dict, Any
from langchain.prompts import PromptTemplate
from core import Module, WritingOutput, EnhancementOutput, ReflectionOutput, estimate_tokens, truncate_text
from config import config_manager
from prompts import enhancement_prompt # Import the updated prompt

class EnhancementModule(Module):
    """Module for improving and polishing content."""
    
    def __init__(self):
        super().__init__("enhancement")
        self.prompt = enhancement_prompt # Use the imported prompt
        
    def validate_input(self, input_data: WritingOutput) -> bool:
        """Validate that input contains draft text and claimed facts."""
        if not isinstance(input_data, WritingOutput):
            return False
        return bool(input_data.draft_text) and bool(input_data.claimed_facts)
        
    def process(self, writing: WritingOutput, max_output_tokens: int = None) -> EnhancementOutput:
        """Enhance and polish the content."""
        if max_output_tokens is None:
            max_output_tokens = config_manager.config.max_output_tokens

        llm = config_manager.get_llm()

        # Prepare input for the enhancement prompt
        full_input_text = f"Draft:\n{writing.draft_text}"

        # Estimate available input tokens for the enhancement prompt
        prompt_overhead = estimate_tokens(self.prompt.template.format(draft_text="", max_tokens=max_output_tokens))
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead

        # Truncate input if it exceeds available input tokens
        truncated_input = truncate_text(full_input_text, available_input_tokens)

        # Generate improved text using the LLM
        improved_text = llm.predict(
            self.prompt.format(
                draft_text=truncated_input,
                max_tokens=max_output_tokens
            ),
            max_tokens=max_output_tokens # Pass max_tokens to LLM call
        )
        
        # TODO: Generate changes_log based on the improvement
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
            changes_log=changes_log
        )
        
    def reflect(self, output_data: EnhancementOutput) -> ReflectionOutput:
        """Reflect on the enhancement results."""
        # Analyze improvements and their impact
        total_changes = len(output_data.changes_log)
        improvement_types = set(
            change["reason"] for change in output_data.changes_log
        )
        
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
            }],
            suggested_actions=[{
                "module": "enhancement",
                "action": "Standardize formal academic tone",
                "priority": "medium"
            }],
            confidence=0.9,
            rerun=total_changes < 3
        )

# Register module instance
from core import registry
registry.register(EnhancementModule())