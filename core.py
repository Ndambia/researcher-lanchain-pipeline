from dataclasses import dataclass, field
from typing import List, Dict, Optional, Union, Any
from datetime import datetime
import json
import tiktoken # For more accurate token counting

# --- Utility Functions for Token Management ---
def estimate_tokens(text: str) -> int:
    """Estimate token count using tiktoken (for OpenAI models)."""
    try:
        encoding = tiktoken.encoding_for_model("gpt-3.5-turbo") # Use a common encoding
        return len(encoding.encode(text))
    except Exception:
        # Fallback to word count if tiktoken fails or for non-OpenAI models
        return len(text.split())

def truncate_text(text: str, max_tokens: int) -> str:
    """Truncate text to fit within max_tokens using tiktoken."""
    try:
        encoding = tiktoken.encoding_for_model("gpt-3.5-turbo")
        encoded_text = encoding.encode(text)
        if len(encoded_text) > max_tokens:
            return encoding.decode(encoded_text[:max_tokens])
        return text
    except Exception:
        # Fallback to word count truncation
        words = text.split()
        if len(words) > max_tokens:
            return " ".join(words[:max_tokens])
        return text

@dataclass
class Source:
    source_id: str
    title: str
    url: Optional[str]
    snippet: str
    extraction_notes: str
    date: datetime
    confidence_score: float

@dataclass
class ResearchOutput:
    sources: List[Source]
    research_summary: List[str]

@dataclass
class OutlineSection:
    title: str
    content_goals: List[str]
    source_refs: List[str]
    token_budget: int
    subtasks: List[str]

@dataclass
class PlanningOutput:
    outline: List[OutlineSection]
    section_source_map: Dict[str, List[str]]

@dataclass
class WritingOutput:
    draft_text: str
    claimed_facts: List[Dict[str, Any]]
    citation_map: Dict[str, List[str]]

@dataclass
class EnhancementOutput:
    improved_text: str
    changes_log: List[Dict[str, str]]

@dataclass
class ReflectionOutput:
    score: int
    strengths: List[str]
    weaknesses: List[str]
    issues: List[Dict[str, Any]]
    suggested_actions: List[Dict[str, Any]]
    confidence: float
    rerun: bool

class Module:
    """Base class for all modules in the system."""
    
    def __init__(self, name: str):
        self.name = name
        
    def validate_input(self, input_data: Any) -> bool:
        """Validate input data before processing."""
        raise NotImplementedError
        
    def process(self, input_data: Any, **kwargs) -> Any:
        """Process input data and return output.
        kwargs can include dynamic parameters like 'max_output_tokens'.
        """
        raise NotImplementedError
        
    def reflect(self, output_data: Any) -> ReflectionOutput:
        """Perform self-reflection on the output."""
        raise NotImplementedError

class ModuleRegistry:
    """Registry to manage and coordinate all modules."""
    
    def __init__(self):
        self._modules: Dict[str, Module] = {}
        
    def register(self, module: Module) -> None:
        """Register a new module."""
        self._modules[module.name] = module
        
    def get_module(self, name: str) -> Module:
        """Get a module by name."""
        if name not in self._modules:
            raise KeyError(f"Module '{name}' not registered.")
        return self._modules[name]
        
    def execute_pipeline(self, initial_input: Any, module_budgets: Dict[str, int]) -> Dict[str, Any]:
        """Execute the full pipeline of modules in sequence."""
        results = {}
        current_input = initial_input
        
        # Execute modules in sequence
        for module_name in ["research", "planning", "writing", "enhancement"]:
            module = self.get_module(module_name)
            
            # Get max_output_tokens for the current module from budgets
            max_output_tokens = module_budgets.get(module_name, config_manager.config.max_output_tokens)
            
            # Validate input
            if not module.validate_input(current_input):
                raise ValueError(f"Invalid input for module {module_name}")
            
            # Process input with dynamic max_output_tokens
            output = module.process(current_input, max_output_tokens=max_output_tokens)
            
            # Perform reflection
            reflection = module.reflect(output)
            
            # Store results
            results[module_name] = {
                "output": output,
                "reflection": reflection
            }
            
            # Pass output to next module
            current_input = output
            
        return results

# Global registry instance
registry = ModuleRegistry()

# Import config_manager here to avoid circular dependency if needed by modules
from config import config_manager