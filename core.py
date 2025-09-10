from dataclasses import dataclass, field
from typing import List, Dict, Optional, Union, Any
from datetime import datetime
import json
import tiktoken # For more accurate token counting

# --- Utility Functions for Token Management ---
def estimate_tokens(text: str, model_name: str = "gpt-3.5-turbo") -> int:
    """Estimate token count using tiktoken (for OpenAI models)."""
    try:
        # Try to get encoding for specific model, or use default cl100k_base for newer models
        try:
            encoding = tiktoken.encoding_for_model(model_name)
        except KeyError:
            # For newer models not yet in tiktoken's registry, use cl100k_base encoding
            encoding = tiktoken.get_encoding("cl100k_base")
        
        return len(encoding.encode(text))
    except Exception as e:
        print(f"Token estimation error: {e}")
        # Fallback to word count if tiktoken fails or for non-OpenAI models
        return len(text.split())

def truncate_text(text: str, max_tokens: int, model_name: str = "gpt-3.5-turbo") -> str:
    """Truncate text to fit within max_tokens using tiktoken."""
    try:
        # Try to get encoding for specific model, or use default cl100k_base for newer models
        try:
            encoding = tiktoken.encoding_for_model(model_name)
        except KeyError:
            # For newer models not yet in tiktoken's registry, use cl100k_base encoding
            encoding = tiktoken.get_encoding("cl100k_base")
            
        encoded_text = encoding.encode(text)
        if len(encoded_text) > max_tokens:
            return encoding.decode(encoded_text[:max_tokens])
        return text
    except Exception as e:
        print(f"Text truncation error: {e}")
        # Fallback to word count truncation
        words = text.split()
        if len(words) > max_tokens:
            return " ".join(words[:max_tokens])
        return text

import os
import re
from pathlib import Path

def ensure_directory(directory: str) -> None:
    """Create directory if it doesn't exist."""
    Path(directory).mkdir(parents=True, exist_ok=True)

def sanitize_filename(filename: str) -> str:
    """Convert a string into a valid filename."""
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)
    # Replace spaces and other characters with underscores
    filename = re.sub(r'[\s\-]+', '_', filename)
    # Remove any non-ASCII characters
    filename = ''.join(char for char in filename if ord(char) < 128)
    # Ensure it's not empty and trim to reasonable length
    if not filename:
        filename = 'unnamed'
    return filename[:100].lower().strip('_')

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
    original_query: str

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
    original_query: str

@dataclass
class WritingOutput:
    draft_text: str
    claimed_facts: List[Dict[str, Any]]
    citation_map: Dict[str, List[str]]
    original_query: str

@dataclass
class EnhancementOutput:
    improved_text: str
    changes_log: List[Dict[str, str]]
    original_query: str

@dataclass
class StyleOutput:
    final_text: str
    style_log: List[Dict[str, str]]
    paragraph_structure: Dict[str, Any]
    grammar_fixes: List[Dict[str, str]]
    original_query: str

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
        """Execute the full pipeline of modules in sequence, enforcing strict topic continuity."""
        results = {}
        current_input = initial_input
        original_query = None
        
        # If initial_input is a string, assume it's the original query
        if isinstance(initial_input, str):
            original_query = initial_input
            print(f"ModuleRegistry: Starting pipeline with original query: '{original_query}'")
        
        # Get current model name for token estimation
        model_name = config_manager.get_current_model_name()
        
        # Execute modules in sequence
        for module_name in ["research", "planning", "writing", "enhancement"]:
            module = self.get_module(module_name)
            
            # Get max_output_tokens for the current module from budgets
            max_output_tokens = module_budgets.get(module_name, config_manager.config.max_output_tokens)
            
            # Validate input
            if not module.validate_input(current_input):
                raise ValueError(f"Invalid input for module {module_name}")
            
            # Process input with dynamic max_output_tokens and model_name
            output = module.process(
                current_input,
                max_output_tokens=max_output_tokens,
                model_name=model_name
            )
            
            # Verify and maintain topic continuity
            if module_name == "research" and hasattr(output, "original_query"):
                # Store the original query from the first module
                original_query = output.original_query
                print(f"ModuleRegistry: Captured original query from research: '{original_query}'")
            elif original_query and hasattr(output, "original_query"):
                # Ensure original_query is consistent across modules
                if not output.original_query:
                    print(f"ModuleRegistry: WARNING - Missing original query in {module_name} output, restoring it")
                    output.original_query = original_query
                elif output.original_query != original_query:
                    print(f"ModuleRegistry: WARNING - Query changed from '{original_query}' to '{output.original_query}' in {module_name}, restoring it")
                    output.original_query = original_query
            
            # Perform reflection
            reflection = module.reflect(output)
            
            # Check if reflection indicates topic drift
            topic_drift_detected = False
            topic_drift_severity = "low"
            drift_detail = ""
            
            for issue in reflection.issues:
                if issue.get("type") == "topic_drift":
                    topic_drift_detected = True
                    topic_drift_severity = issue.get("severity", "medium")
                    drift_detail = issue.get("detail", "Topic drift detected")
                    print(f"ModuleRegistry: ALERT - Topic drift detected in {module_name}: {drift_detail}")
                    print(f"ModuleRegistry: Severity: {topic_drift_severity}")
            
            # Store results
            results[module_name] = {
                "output": output,
                "reflection": reflection,
                "topic_drift_detected": topic_drift_detected,
                "topic_drift_severity": topic_drift_severity if topic_drift_detected else "none"
            }
            
            # ENFORCE TOPIC CONTINUITY - Stop pipeline if severe topic drift detected
            if topic_drift_detected and topic_drift_severity == "high":
                error_message = f"CRITICAL ERROR: Severe topic drift detected in {module_name} module: {drift_detail}"
                print(f"ModuleRegistry: {error_message}")
                
                # Return partial results with error
                results["error"] = {
                    "module": module_name,
                    "message": error_message,
                    "detail": f"Pipeline halted due to severe topic drift from original query: '{original_query}'",
                    "action_required": "Refine query or improve source relevance"
                }
                
                # Stop pipeline processing
                return results
            
            # Pass output to next module
            current_input = output
            
        return results

# Global registry instance
registry = ModuleRegistry()

# Import config_manager here to avoid circular dependency if needed by modules
from config import config_manager