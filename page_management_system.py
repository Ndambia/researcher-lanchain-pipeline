"""
Page Management System

This module implements a comprehensive page management system that integrates
with the enhanced content generation pipeline. It provides capabilities for:
1. Measuring document length in various units (characters, words, pages)
2. Estimating page counts with different formatting parameters
3. Monitoring content length during generation
4. Automatic adjustment of oversized or undersized content
5. Section length balancing for optimal document structure
6. Token budget allocation based on page requirements

The system integrates with the Pipeline and ContextManager to ensure documents
meet exact page count requirements while maintaining quality and coverage.
"""

import re
import uuid
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Set, Tuple, Union
from dataclasses import dataclass, field
import tiktoken  # For accurate token counting
import math

# -----------------------------------------------------------------------------
# Base Classes
# -----------------------------------------------------------------------------

class ContextManager:
    """Simplified ContextManager for page management system."""
    
    def __init__(self):
        self.context = {}
    
    def update(self, key: str, value: Any) -> None:
        """Update specific context data."""
        self.context[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve specific context data."""
        return self.context.get(key, default)


class Service(ABC):
    """Base interface for all services."""
    
    def __init__(self, service_id: str = None, name: str = None, description: str = None):
        self.service_id = service_id or str(uuid.uuid4())
        self.name = name or self.__class__.__name__
        self.description = description or f"{self.name} service"
        self.initialized = False
    
    def initialize(self, context_manager: 'ContextManager') -> bool:
        """Initialize the service with the context manager."""
        self.initialized = True
        return True


# -----------------------------------------------------------------------------
# Token Service
# -----------------------------------------------------------------------------

class TokenService:
    """Service for token management and estimation."""
    
    def __init__(self, model_name: str = "gpt-3.5-turbo"):
        """
        Initialize token service with specified model.
        
        Args:
            model_name: The LLM model name for token calculations
        """
        self.model_name = model_name
        self.encoding = self._get_encoding(model_name)
        self.word_token_ratios = {
            "gpt-3.5-turbo": 0.75,  # 4 tokens ≈ 3 words for English
            "gpt-4": 0.75,
            "claude-3-opus": 0.75,
            "claude-3-sonnet": 0.75,
            "default": 0.75
        }
    
    def _get_encoding(self, model_name: str) -> Any:
        """
        Get the appropriate tokenizer encoding for a model.
        
        Args:
            model_name: Model name to get encoding for
            
        Returns:
            Tokenizer encoding
        """
        try:
            # Try to get encoding for specific model
            try:
                return tiktoken.encoding_for_model(model_name)
            except KeyError:
                # For newer models not yet in tiktoken's registry, use cl100k_base encoding
                return tiktoken.get_encoding("cl100k_base")
        except Exception as e:
            print(f"Warning: Using fallback token counting due to {e}")
            return None
    
    def count_tokens(self, text: str, model_name: str = None) -> int:
        """
        Count tokens in text for specified model.
        
        Args:
            text: Text to count tokens in
            model_name: Optional different model to use for counting
            
        Returns:
            Token count
        """
        if model_name and model_name != self.model_name:
            encoding = self._get_encoding(model_name)
        else:
            encoding = self.encoding
            
        if encoding:
            # Use tiktoken for accurate counting
            return len(encoding.encode(text))
        else:
            # Fallback to word count approximation
            return int(len(text.split()) / self.get_word_token_ratio(model_name))
    
    def get_word_token_ratio(self, model_name: str = None) -> float:
        """
        Get the typical ratio of words to tokens for a model.
        
        Args:
            model_name: Model name
            
        Returns:
            Words per token ratio
        """
        model = model_name or self.model_name
        return self.word_token_ratios.get(model, self.word_token_ratios["default"])


# -----------------------------------------------------------------------------
# Core Components
# -----------------------------------------------------------------------------

class LengthEstimator:
    """Estimates document length in pages based on various metrics."""
    
    def __init__(self, words_per_page: int = 400, format_settings: Dict[str, Any] = None):
        """
        Initialize with page format settings.
        
        Args:
            words_per_page: Average number of words per page
            format_settings: Document format settings (margins, font size, spacing, etc.)
        """
        self.words_per_page = words_per_page
        self.format_settings = format_settings or {}
        self.token_service = TokenService()
        
        # Default format settings if none provided
        if not format_settings:
            self.format_settings = {
                "font_size": 12,
                "line_spacing": 2.0,  # Double spacing
                "margins": {
                    "top": 1.0,     # 1 inch
                    "bottom": 1.0,  # 1 inch
                    "left": 1.0,    # 1 inch
                    "right": 1.0    # 1 inch
                },
                "page_size": "letter",  # 8.5 x 11 inches
                "font_family": "Times New Roman",
                "chars_per_line": 80,
                "lines_per_page": 25
            }
    
    def estimate_pages(self, content: str, format_type: str = "markdown") -> float:
        """
        Estimate page count from content.
        
        Args:
            content: The content to estimate
            format_type: Format of the content (markdown, plaintext, etc.)
            
        Returns:
            Estimated length in pages
        """
        if format_type == "markdown":
            # Apply markdown-specific adjustments
            content = self._preprocess_markdown(content)
            
        word_count = self.count_words(content)
        return word_count / self.words_per_page
    
    def count_words(self, text: str) -> int:
        """
        Count words in text with special handling for code, tables, etc.
        
        Args:
            text: Text to count words in
            
        Returns:
            Word count
        """
        if not text:
            return 0
            
        # Remove code blocks for more accurate word counting
        cleaned_text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
        
        # Remove inline code
        cleaned_text = re.sub(r'`.*?`', '', cleaned_text)
        
        # Count words in tables differently (count only alphanumeric content)
        table_sections = re.findall(r'\|.*?\|', cleaned_text, re.MULTILINE)
        for table_section in table_sections:
            # Replace table section with just the text content
            table_text = re.sub(r'[|\\-:]', ' ', table_section)
            cleaned_text = cleaned_text.replace(table_section, table_text)
        
        # Split and count remaining words
        words = re.findall(r'\b\w+\b', cleaned_text)
        return len(words)
    
    def count_tokens(self, text: str, model_name: str = None) -> int:
        """
        Count tokens using the token service.
        
        Args:
            text: Text to count tokens in
            model_name: Optional model name for token counting
            
        Returns:
            Token count
        """
        return self.token_service.count_tokens(text, model_name)
    
    def words_to_tokens(self, word_count: int, model_name: str = None) -> int:
        """
        Convert word count to estimated token count.
        
        Args:
            word_count: Number of words
            model_name: Optional model name for conversion
            
        Returns:
            Estimated token count
        """
        ratio = self.token_service.get_word_token_ratio(model_name)
        return int(word_count / ratio)
    
    def tokens_to_words(self, token_count: int, model_name: str = None) -> int:
        """
        Convert token count to estimated word count.
        
        Args:
            token_count: Number of tokens
            model_name: Optional model name for conversion
            
        Returns:
            Estimated word count
        """
        ratio = self.token_service.get_word_token_ratio(model_name)
        return int(token_count * (1 / ratio))
    
    def _preprocess_markdown(self, markdown_text: str) -> str:
        """
        Preprocess markdown for more accurate estimation.
        
        Args:
            markdown_text: Markdown content
            
        Returns:
            Preprocessed text for word counting
        """
        if not markdown_text:
            return ""
            
        # Remove code blocks
        text = re.sub(r'```.*?```', '', markdown_text, flags=re.DOTALL)
        
        # Remove images
        text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
        
        # Remove links but keep the text
        text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
        
        # Remove HTML tags
        text = re.sub(r'<.*?>', '', text)
        
        # Handle headers (add extra weight for headers as they take more space)
        # This is a simplified approach; could be more sophisticated
        for i in range(6, 0, -1):
            pattern = r'^#{' + str(i) + r'}\s+(.*)$'
            text = re.sub(pattern, r'\1', text, flags=re.MULTILINE)
        
        return text


class BudgetAllocator:
    """Allocates page budgets across document sections."""
    
    def allocate(self, outline: List[Any], total_pages: float, importance_weights: Dict[str, float] = None) -> Dict[str, float]:
        """
        Allocate page budgets to sections based on importance.
        
        Args:
            outline: Document outline with sections
            total_pages: Total page budget
            importance_weights: Section importance weights
            
        Returns:
            Page allocations for each section
        """
        # Default allocation based on section type
        default_weights = {
            "introduction": 0.1,
            "background": 0.15,
            "methodology": 0.2,
            "results": 0.25,
            "discussion": 0.2,
            "conclusion": 0.1
        }
        
        # Use provided weights or defaults
        weights = importance_weights or {}
        
        # Extract section names from outline
        sections = []
        for item in outline:
            if isinstance(item, dict) and "title" in item:
                sections.append(item["title"].lower())
            elif isinstance(item, str):
                sections.append(item.lower())
                
        # Match sections to known types or use uniform weights
        section_weights = {}
        for section in sections:
            # Find best matching section type
            matched = False
            for section_type, weight in default_weights.items():
                if section_type in section:
                    section_weights[section] = weights.get(section, weight)
                    matched = True
                    break
                    
            if not matched:
                # Use uniform weight for unknown section types
                section_weights[section] = weights.get(section, 1.0 / len(sections))
                
        # Normalize weights to sum to 1
        weight_sum = sum(section_weights.values())
        normalized_weights = {
            section: weight / weight_sum 
            for section, weight in section_weights.items()
        }
        
        # Calculate page allocations
        allocations = {
            section: normalized_weights[section] * total_pages
            for section in sections
        }
        
        return allocations
    
    def adjust_allocations(self, allocations: Dict[str, float], actual_lengths: Dict[str, float], 
                           remaining_pages: float) -> Dict[str, float]:
        """
        Adjust remaining page allocations based on actual content lengths.
        
        Args:
            allocations: Original page allocations
            actual_lengths: Actual content lengths so far
            remaining_pages: Remaining page budget
            
        Returns:
            Adjusted page allocations
        """
        # Calculate pages used and remaining sections
        used_pages = sum(actual_lengths.values())
        remaining_sections = [
            section for section in allocations 
            if section not in actual_lengths
        ]
        
        if not remaining_sections:
            return {}
            
        # Calculate original allocation for remaining sections
        original_remaining = sum(
            allocations[section] for section in remaining_sections
        )
        
        # Proportionally adjust remaining allocations
        adjustment_factor = remaining_pages / original_remaining
        
        adjusted_allocations = {
            section: allocations[section] * adjustment_factor
            for section in remaining_sections
        }
        
        return adjusted_allocations


class LengthConstraintEnforcer:
    """Enforces length constraints on generated content."""
    
    def enforce(self, content: str, allocated_pages: float, words_per_page: int, tolerance: float = 0.1) -> Dict[str, Any]:
        """
        Check if content meets length constraints.
        
        Args:
            content: Content to check
            allocated_pages: Page budget
            words_per_page: Words per page
            tolerance: Acceptable deviation
            
        Returns:
            Enforcement results and feedback
        """
        # Count words
        word_count = len(content.split())
        
        # Calculate target and bounds
        target_words = allocated_pages * words_per_page
        min_words = target_words * (1 - tolerance)
        max_words = target_words * (1 + tolerance)
        
        # Check if within bounds
        within_bounds = min_words <= word_count <= max_words
        
        # Calculate metrics
        actual_pages = word_count / words_per_page
        deviation = (word_count - target_words) / target_words if target_words > 0 else 0
        
        # Generate feedback
        if word_count < min_words:
            feedback = f"Content is too short by {min_words - word_count} words ({abs(deviation)*100:.1f}%)."
            action = "expand"
        elif word_count > max_words:
            feedback = f"Content is too long by {word_count - max_words} words ({deviation*100:.1f}%)."
            action = "reduce"
        else:
            feedback = f"Content length is within acceptable bounds ({deviation*100:.1f}% from target)."
            action = "none"
            
        return {
            "within_bounds": within_bounds,
            "allocated_pages": allocated_pages,
            "actual_pages": actual_pages,
            "target_words": int(target_words),
            "actual_words": word_count,
            "deviation": deviation,
            "feedback": feedback,
            "recommended_action": action
        }


class ContentAdjuster:
    """Adjusts content length to meet page requirements."""
    
    def adjust(self, content: str, current_pages: float, target_pages: float, adjustment_type: str = "auto") -> Dict[str, Any]:
        """
        Adjust content to meet target length.
        
        Args:
            content: Content to adjust
            current_pages: Current page count
            target_pages: Target page count
            adjustment_type: Adjustment approach ("expand", "reduce", "auto")
            
        Returns:
            Adjusted content and metrics
        """
        if adjustment_type == "auto":
            if current_pages < target_pages:
                adjustment_type = "expand"
            elif current_pages > target_pages:
                adjustment_type = "reduce"
            else:
                return {"adjusted_content": content, "change": 0, "action": "none"}
                
        # Calculate adjustment factor
        adjustment_factor = target_pages / current_pages if current_pages > 0 else 1
        
        if adjustment_type == "expand":
            adjusted_content = self._expand_content(content, adjustment_factor)
            action = "expand"
        elif adjustment_type == "reduce":
            adjusted_content = self._reduce_content(content, adjustment_factor)
            action = "reduce"
        else:
            adjusted_content = content
            action = "none"
            
        return {
            "adjusted_content": adjusted_content,
            "original_length": current_pages,
            "target_length": target_pages,
            "adjustment_factor": adjustment_factor,
            "action": action
        }
    
    def _expand_content(self, content: str, factor: float) -> str:
        """
        Expand content by the given factor (placeholder for LLM implementation).
        
        Args:
            content: Original content
            factor: Expansion factor
            
        Returns:
            Expanded content
        """
        # This would be implemented with LLM assistance in production
        # For now, return unmodified content
        return content
    
    def _reduce_content(self, content: str, factor: float) -> str:
        """
        Reduce content by the given factor (placeholder for LLM implementation).
        
        Args:
            content: Original content
            factor: Reduction factor
            
        Returns:
            Reduced content
        """
        # This would be implemented with LLM assistance in production
        # For now, return unmodified content
        return content
    
    def generate_expansion_prompt(self, content: str, target_length: float) -> str:
        """
        Generate a prompt for expanding content with an LLM.
        
        Args:
            content: Original content
            target_length: Target length in pages
            
        Returns:
            Prompt for LLM expansion
        """
        return f"""
        Please expand the following content to approximately {target_length} pages 
        (about {int(target_length * 400)} words). Add more detail, examples, 
        and supporting information while maintaining the original message.
        
        Original content:
        {content}
        """
    
    def generate_reduction_prompt(self, content: str, target_length: float) -> str:
        """
        Generate a prompt for reducing content with an LLM.
        
        Args:
            content: Original content
            target_length: Target length in pages
            
        Returns:
            Prompt for LLM reduction
        """
        return f"""
        Please condense the following content to approximately {target_length} pages 
        (about {int(target_length * 400)} words). Preserve the key points and main 
        arguments while removing redundancies and less important details.
        
        Original content:
        {content}
        """


# -----------------------------------------------------------------------------
# Main Page Management Service
# -----------------------------------------------------------------------------

class PageManagementService(Service):
    """Main service for managing document length throughout the content generation pipeline."""
    
    def __init__(self, words_per_page: int = 400, format_settings: Dict[str, Any] = None, 
                service_id: str = None, name: str = None, description: str = None):
        """
        Initialize page management service with specified settings.
        
        Args:
            words_per_page: Average number of words per page
            format_settings: Document format settings (margins, font size, spacing, etc.)
            service_id: Optional service ID
            name: Optional service name
            description: Optional service description
        """
        super().__init__(service_id, name, description)
        self.words_per_page = words_per_page
        self.format_settings = format_settings or {}
        self.length_estimator = LengthEstimator(words_per_page, format_settings)
        self.budget_allocator = BudgetAllocator()
        self.length_constraint_enforcer = LengthConstraintEnforcer()
        self.content_adjuster = ContentAdjuster()
        
    def initialize(self, context_manager: 'ContextManager') -> bool:
        """
        Initialize the service with the context manager.
        
        Args:
            context_manager: ContextManager instance
            
        Returns:
            True if initialization successful
        """
        # Get configuration from context if available
        config = context_manager.get("config", {})
        doc_config = config.get("document", {})
        
        # Set words per page from config if available
        if "words_per_page" in doc_config:
            self.words_per_page = doc_config["words_per_page"]
            self.length_estimator = LengthEstimator(self.words_per_page, self.format_settings)
        
        # Initialize page management storage in context
        if "page_management" not in context_manager.context:
            context_manager.update("page_management", {
                "words_per_page": self.words_per_page,
                "format_settings": self.format_settings,
                "section_allocations": {},
                "current_lengths": {},
                "target_pages": doc_config.get("target_pages", 5.0)
            })
        
        return super().initialize(context_manager)
    
    def estimate_length(self, content: str, format_type: str = "markdown") -> float:
        """
        Estimate the length of content in pages.
        
        Args:
            content: The content to estimate
            format_type: Format of the content (markdown, plaintext, etc.)
            
        Returns:
            float: Estimated length in pages
        """
        return self.length_estimator.estimate_pages(content, format_type)
    
    def allocate_budgets(self, outline: List[Any], total_pages: float, importance_weights: Dict[str, float] = None) -> Dict[str, float]:
        """
        Allocate page budgets to document sections.
        
        Args:
            outline: Document outline with sections
            total_pages: Total target page count
            importance_weights: Relative importance of each section
            
        Returns:
            dict: Page budgets for each section
        """
        return self.budget_allocator.allocate(outline, total_pages, importance_weights)
    
    def generate_constraints(self, section_name: str, allocated_pages: float) -> Dict[str, Any]:
        """
        Generate length constraints for a section to include in LLM prompts.
        
        Args:
            section_name: Section name
            allocated_pages: Allocated page budget for section
            
        Returns:
            dict: Constraint parameters for LLM prompt
        """
        word_count = int(allocated_pages * self.words_per_page)
        token_count = self.length_estimator.words_to_tokens(word_count)
        
        return {
            "target_length": f"{allocated_pages:.1f} pages",
            "word_count": word_count,
            "token_count": token_count,
            "constraint_text": f"This section should be approximately {word_count} words ({allocated_pages:.1f} pages)."
        }
    
    def enforce_constraints(self, content: str, allocated_pages: float, tolerance: float = 0.1) -> Dict[str, Any]:
        """
        Check if content meets length constraints and provide feedback.
        
        Args:
            content: Content to check
            allocated_pages: Page budget for this content
            tolerance: Acceptable deviation from target (as percentage)
            
        Returns:
            dict: Constraint enforcement results and feedback
        """
        return self.length_constraint_enforcer.enforce(
            content, 
            allocated_pages, 
            self.words_per_page, 
            tolerance
        )
    
    def adjust_content(self, content: str, target_pages: float, adjustment_type: str = "auto") -> Dict[str, Any]:
        """
        Adjust content length to meet target page count.
        
        Args:
            content: Content to adjust
            target_pages: Target page count
            adjustment_type: Type of adjustment ("expand", "reduce", "auto")
            
        Returns:
            dict: Adjusted content and adjustment metrics
        """
        current_pages = self.estimate_length(content)
        return self.content_adjuster.adjust(
            content, 
            current_pages, 
            target_pages, 
            adjustment_type
        )
    
    def track_document_growth(self, document_parts: Dict[str, str]) -> Dict[str, Any]:
        """
        Track and analyze document growth across sections.
        
        Args:
            document_parts: Document sections and their content
            
        Returns:
            dict: Growth metrics and visualizations
        """
        metrics = {}
        total_pages = 0
        
        for section, content in document_parts.items():
            pages = self.estimate_length(content)
            metrics[section] = {
                "pages": pages,
                "words": self.length_estimator.count_words(content),
                "tokens": self.length_estimator.count_tokens(content)
            }
            total_pages += pages
            
        metrics["total"] = {
            "pages": total_pages,
            "words": sum(m["words"] for m in metrics.values() if isinstance(m, dict) and "words" in m),
            "tokens": sum(m["tokens"] for m in metrics.values() if isinstance(m, dict) and "tokens" in m)
        }
        
        return metrics
    
    def rebalance_sections(self, current_sections: Dict[str, str], remaining_sections: List[str], 
                         original_allocations: Dict[str, float], target_pages: float) -> Dict[str, float]:
        """
        Rebalance page allocations for remaining sections based on used budget.
        
        Args:
            current_sections: Current completed sections
            remaining_sections: Sections still to be written
            original_allocations: Original page allocations
            target_pages: Total target page count
            
        Returns:
            dict: Updated allocations for remaining sections
        """
        # Calculate current length
        current_length = 0
        current_lengths = {}
        
        for section, content in current_sections.items():
            section_length = self.estimate_length(content)
            current_lengths[section] = section_length
            current_length += section_length
        
        # Calculate remaining page budget
        remaining_pages = target_pages - current_length
        
        # Adjust allocations for remaining sections
        return self.budget_allocator.adjust_allocations(
            original_allocations,
            current_lengths,
            remaining_pages
        )
    
    def get_page_metrics(self, content: str) -> Dict[str, Any]:
        """
        Get detailed page metrics for content.
        
        Args:
            content: Content to analyze
            
        Returns:
            dict: Detailed metrics including page count, word count, etc.
        """
        pages = self.estimate_length(content)
        words = self.length_estimator.count_words(content)
        tokens = self.length_estimator.count_tokens(content)
        
        # Calculate average word length
        if words > 0:
            char_count = len(re.sub(r'\s', '', content))
            avg_word_length = char_count / words
        else:
            avg_word_length = 0
        
        return {
            "pages": pages,
            "words": words,
            "tokens": tokens,
            "characters": len(content),
            "avg_word_length": avg_word_length,
            "words_per_page": self.words_per_page,
            "tokens_per_page": tokens / pages if pages > 0 else 0
        }
    
    def generate_length_report(self, document_parts: Dict[str, str], target_pages: float) -> Dict[str, Any]:
        """
        Generate a detailed length report for the document.
        
        Args:
            document_parts: Document sections and their content
            target_pages: Target page count
            
        Returns:
            dict: Length report with metrics and recommendations
        """
        metrics = self.track_document_growth(document_parts)
        total_pages = metrics["total"]["pages"]
        
        # Calculate deviation from target
        deviation = (total_pages - target_pages) / target_pages if target_pages > 0 else 0
        
        # Generate recommendations
        recommendations = []
        if abs(deviation) > 0.1:  # More than 10% off target
            if deviation > 0:
                recommendations.append(f"Document is {deviation*100:.1f}% too long. Consider reducing content.")
                # Identify longest sections
                section_lengths = [(s, m["pages"]) for s, m in metrics.items() if s != "total" and isinstance(m, dict)]
                section_lengths.sort(key=lambda x: x[1], reverse=True)
                for section, length in section_lengths[:2]:
                    recommendations.append(f"Consider trimming section '{section}' ({length:.1f} pages).")
            else:
                recommendations.append(f"Document is {abs(deviation)*100:.1f}% too short. Consider expanding content.")
                # Identify shortest sections
                section_lengths = [(s, m["pages"]) for s, m in metrics.items() if s != "total" and isinstance(m, dict)]
                section_lengths.sort(key=lambda x: x[1])
                for section, length in section_lengths[:2]:
                    recommendations.append(f"Consider expanding section '{section}' ({length:.1f} pages).")
        else:
            recommendations.append("Document length is within 10% of target length.")
        
        # Check section balance
        section_metrics = {s: m for s, m in metrics.items() if s != "total" and isinstance(m, dict)}
        if section_metrics:
            avg_length = sum(m["pages"] for m in section_metrics.values()) / len(section_metrics)
            imbalanced = []
            for section, m in section_metrics.items():
                if m["pages"] > avg_length * 1.5:
                    imbalanced.append((section, "longer", m["pages"]))
                elif m["pages"] < avg_length * 0.5:
                    imbalanced.append((section, "shorter", m["pages"]))
            
            for section, issue, length in imbalanced:
                recommendations.append(f"Section '{section}' is much {issue} than average ({length:.1f} pages vs {avg_length:.1f} average).")
        
        return {
            "metrics": metrics,
            "target_pages": target_pages,
            "actual_pages": total_pages,
            "deviation": deviation,
            "deviation_percent": deviation * 100,
            "within_target": abs(deviation) <= 0.1,
            "recommendations": recommendations
        }


# -----------------------------------------------------------------------------
# Pipeline Integration
# -----------------------------------------------------------------------------

def integrate_with_pipeline(pipeline, context_manager: ContextManager) -> None:
    """
    Integrate page management with the content generation pipeline.
    
    Args:
        pipeline: Pipeline instance
        context_manager: ContextManager instance
    """
    # Create page management service
    page_service = PageManagementService()
    
    # Initialize with context
    page_service.initialize(context_manager)
    
    # Register callbacks for relevant pipeline phases
    
    def planning_callback(phase, progress, data):
        """Callback for planning phase to allocate page budgets."""
        if phase == "planning" and progress >= 0.5:
            # Get outline from context
            outline = context_manager.get("outline", [])
            
            # Get target page count from config
            config = context_manager.get("config", {})
            target_pages = config.get("document", {}).get("target_pages", 5.0)
            
            # Allocate budgets
            allocations = page_service.allocate_budgets(outline, target_pages)
            
            # Store in context
            page_mgmt = context_manager.get("page_management", {})
            page_mgmt["section_allocations"] = allocations
            page_mgmt["target_pages"] = target_pages
            context_manager.update("page_management", page_mgmt)
    
    def writing_callback(phase, progress, data):
        """Callback for writing phase to enforce length constraints."""
        if phase == "writing" and progress >= 0.1:
            # Get current section
            current_section = data.get("current_section", "")
            
            # Get section allocation
            page_mgmt = context_manager.get("page_management", {})
            allocations = page_mgmt.get("section_allocations", {})
            
            if current_section in allocations:
                # Generate constraints for LLM prompt
                constraints = page_service.generate_constraints(
                    current_section, 
                    allocations[current_section]
                )
                
                # Update data with constraints
                if "llm_params" in data:
                    data["llm_params"]["constraints"] = constraints
    
    def enhancement_callback(phase, progress, data):
        """Callback for enhancement phase to adjust content length."""
        if phase == "enhancement" and progress >= 0.2:
            # Get current document
            document_parts = context_manager.get("document_parts", {})
            
            # Track document growth
            metrics = page_service.track_document_growth(document_parts)
            
            # Get target pages
            page_mgmt = context_manager.get("page_management", {})
            target_pages = page_mgmt.get("target_pages", 5.0)
            
            # Check if document length needs adjustment
            total_pages = metrics["total"]["pages"]
            if abs(total_pages - target_pages) / target_pages > 0.15:  # >15% off target
                # Get main content section
                main_content = document_parts.get("main", "")
                if not main_content and document_parts:
                    # Use longest section if no main section
                    main_content = max(document_parts.values(), key=len)
                
                # Adjust content
                if main_content:
                    adjustment = page_service.adjust_content(
                        main_content,
                        target_pages,
                        "auto"
                    )
                    
                    # Update document with adjusted content
                    if "main" in document_parts:
                        document_parts["main"] = adjustment["adjusted_content"]
                    context_manager.update("document_parts", document_parts)
    
    def validation_callback(phase, progress, data):
        """Callback for validation phase to generate length report."""
        if phase == "validation" and progress >= 0.5:
            # Get current document
            document_parts = context_manager.get("document_parts", {})
            
            # Get target pages
            page_mgmt = context_manager.get("page_management", {})
            target_pages = page_mgmt.get("target_pages", 5.0)
            
            # Generate length report
            report = page_service.generate_length_report(
                document_parts,
                target_pages
            )
            
            # Store report in context
            page_mgmt["length_report"] = report
            context_manager.update("page_management", page_mgmt)
            
            # Update data with length compliance status
            data["length_compliance"] = report["within_target"]
            data["length_recommendations"] = report["recommendations"]
    
    # Register callbacks with pipeline
    pipeline.add_callback("planning", planning_callback)
    pipeline.add_callback("writing", writing_callback) 
    pipeline.add_callback("enhancement", enhancement_callback)
    pipeline.add_callback("validation", validation_callback)