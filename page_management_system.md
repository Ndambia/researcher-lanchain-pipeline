# Page Length Management and Enforcement System

## Overview

The Page Length Management System provides precise control over document length throughout the content generation process. It ensures that generated content meets exact page count requirements while maintaining quality and coverage of the topic. This system dynamically allocates tokens across document sections, tracks content growth, and enforces length constraints during all phases of content generation.

## System Architecture

```mermaid
graph TD
    PMS[Page Management Service]
    
    subgraph Core Components
        LE[Length Estimator]
        BA[Budget Allocator]
        LC[Length Constraint Enforcer]
        CA[Content Adjuster]
    end
    
    subgraph Services
        TS[Token Service]
        WC[Word Counter]
        FD[Format Detector]
    end
    
    PMS --> LE
    PMS --> BA
    PMS --> LC
    PMS --> CA
    
    LE <--> TS
    LE <--> WC
    LE <--> FD
    
    BA <--> TS
    LC <--> WC
    CA <--> TS
```

## Page Management Service API

```python
class PageManagementService:
    """Main service for managing document length throughout the content generation pipeline."""
    
    def __init__(self, words_per_page=400, format_settings=None):
        """
        Initialize page management service with specified settings.
        
        Args:
            words_per_page (int): Average number of words per page
            format_settings (dict, optional): Document format settings 
                (margins, font size, spacing, etc.)
        """
        self.words_per_page = words_per_page
        self.format_settings = format_settings or default_format_settings
        self.length_estimator = LengthEstimator(words_per_page, format_settings)
        self.budget_allocator = BudgetAllocator()
        self.length_constraint_enforcer = LengthConstraintEnforcer()
        self.content_adjuster = ContentAdjuster()
        
    def estimate_length(self, content, format_type="markdown"):
        """
        Estimate the length of content in pages.
        
        Args:
            content (str): The content to estimate
            format_type (str): Format of the content (markdown, plaintext, etc.)
            
        Returns:
            float: Estimated length in pages
        """
        return self.length_estimator.estimate_pages(content, format_type)
        
    def allocate_budgets(self, outline, total_pages, importance_weights=None):
        """
        Allocate page budgets to document sections.
        
        Args:
            outline (list): Document outline with sections
            total_pages (float): Total target page count
            importance_weights (dict, optional): Relative importance of each section
            
        Returns:
            dict: Page budgets for each section
        """
        return self.budget_allocator.allocate(outline, total_pages, importance_weights)
        
    def generate_constraints(self, section_name, allocated_pages):
        """
        Generate length constraints for a section to include in LLM prompts.
        
        Args:
            section_name (str): Section name
            allocated_pages (float): Allocated page budget for section
            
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
        
    def enforce_constraints(self, content, allocated_pages, tolerance=0.1):
        """
        Check if content meets length constraints and provide feedback.
        
        Args:
            content (str): Content to check
            allocated_pages (float): Page budget for this content
            tolerance (float): Acceptable deviation from target (as percentage)
            
        Returns:
            dict: Constraint enforcement results and feedback
        """
        return self.length_constraint_enforcer.enforce(
            content, 
            allocated_pages, 
            self.words_per_page, 
            tolerance
        )
        
    def adjust_content(self, content, target_pages, adjustment_type="auto"):
        """
        Adjust content length to meet target page count.
        
        Args:
            content (str): Content to adjust
            target_pages (float): Target page count
            adjustment_type (str): Type of adjustment ("expand", "reduce", "auto")
            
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
        
    def track_document_growth(self, document_parts):
        """
        Track and analyze document growth across sections.
        
        Args:
            document_parts (dict): Document sections and their content
            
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
            "words": sum(m["words"] for m in metrics.values() if isinstance(m, dict)),
            "tokens": sum(m["tokens"] for m in metrics.values() if isinstance(m, dict))
        }
        
        return metrics
```

## Core Components

### Length Estimator

```python
class LengthEstimator:
    """Estimates document length in pages based on various metrics."""
    
    def __init__(self, words_per_page=400, format_settings=None):
        """Initialize with page format settings."""
        self.words_per_page = words_per_page
        self.format_settings = format_settings or {}
        self.token_service = TokenService()
        
    def estimate_pages(self, content, format_type="markdown"):
        """Estimate page count from content."""
        if format_type == "markdown":
            # Apply markdown-specific adjustments
            content = self._preprocess_markdown(content)
            
        word_count = self.count_words(content)
        return word_count / self.words_per_page
        
    def count_words(self, text):
        """Count words in text with special handling for code, tables, etc."""
        # Basic implementation
        return len(text.split())
        
    def count_tokens(self, text, model_name=None):
        """Count tokens using the token service."""
        return self.token_service.count_tokens(text, model_name)
        
    def words_to_tokens(self, word_count, model_name=None):
        """Convert word count to estimated token count."""
        # Typical ratio is 0.75 tokens per word for English
        ratio = self.token_service.get_word_token_ratio(model_name)
        return int(word_count * ratio)
        
    def tokens_to_words(self, token_count, model_name=None):
        """Convert token count to estimated word count."""
        ratio = self.token_service.get_word_token_ratio(model_name)
        return int(token_count / ratio)
        
    def _preprocess_markdown(self, markdown_text):
        """Preprocess markdown for more accurate estimation."""
        # Remove code blocks, adjust for headings, lists, etc.
        # This is a placeholder for more complex implementation
        return markdown_text
```

### Budget Allocator

```python
class BudgetAllocator:
    """Allocates page budgets across document sections."""
    
    def allocate(self, outline, total_pages, importance_weights=None):
        """
        Allocate page budgets to sections based on importance.
        
        Args:
            outline (list): Document outline with sections
            total_pages (float): Total page budget
            importance_weights (dict, optional): Section importance weights
            
        Returns:
            dict: Page allocations for each section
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
        
    def adjust_allocations(self, allocations, actual_lengths, remaining_pages):
        """
        Adjust remaining page allocations based on actual content lengths.
        
        Args:
            allocations (dict): Original page allocations
            actual_lengths (dict): Actual content lengths so far
            remaining_pages (float): Remaining page budget
            
        Returns:
            dict: Adjusted page allocations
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
```

### Length Constraint Enforcer

```python
class LengthConstraintEnforcer:
    """Enforces length constraints on generated content."""
    
    def enforce(self, content, allocated_pages, words_per_page, tolerance=0.1):
        """
        Check if content meets length constraints.
        
        Args:
            content (str): Content to check
            allocated_pages (float): Page budget
            words_per_page (int): Words per page
            tolerance (float): Acceptable deviation
            
        Returns:
            dict: Enforcement results and feedback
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
        deviation = (word_count - target_words) / target_words
        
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
```

### Content Adjuster

```python
class ContentAdjuster:
    """Adjusts content length to meet page requirements."""
    
    def adjust(self, content, current_pages, target_pages, adjustment_type="auto"):
        """
        Adjust content to meet target length.
        
        Args:
            content (str): Content to adjust
            current_pages (float): Current page count
            target_pages (float): Target page count
            adjustment_type (str): Adjustment approach
            
        Returns:
            dict: Adjusted content and metrics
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
        
    def _expand_content(self, content, factor):
        """Expand content by the given factor."""
        # This would be implemented with LLM assistance
        # For now, this is a placeholder
        return content
        
    def _reduce_content(self, content, factor):
        """Reduce content by the given factor."""
        # This would be implemented with LLM assistance
        # For now, this is a placeholder
        return content
        
    def generate_expansion_prompt(self, content, target_length):
        """Generate a prompt for expanding content with an LLM."""
        return f"""
        Please expand the following content to approximately {target_length} pages 
        (about {int(target_length * 400)} words). Add more detail, examples, 
        and supporting information while maintaining the original message.
        
        Original content:
        {content}
        """
        
    def generate_reduction_prompt(self, content, target_length):
        """Generate a prompt for reducing content with an LLM."""
        return f"""
        Please condense the following content to approximately {target_length} pages 
        (about {int(target_length * 400)} words). Preserve the key points and main 
        arguments while removing redundancies and less important details.
        
        Original content:
        {content}
        """
```

## Integration with Content Generation Pipeline

The Page Management Service integrates with the content generation pipeline at several key points:

1. **Initial Setup**:
   - Calculate total token budget based on page requirements
   - Allocate budgets to each pipeline phase

2. **Planning Phase**:
   - Allocate page budgets to document sections
   - Generate section-specific length constraints

3. **Writing Phase**:
   - Include length constraints in generation prompts
   - Validate section lengths after generation

4. **Enhancement Phase**:
   - Adjust content length if needed
   - Rebalance remaining page budget

5. **Final Validation**:
   - Verify overall document length
   - Generate length compliance report

## Page Length Enforcement Strategies

The system uses several strategies to enforce page length requirements:

1. **Proactive Constraints**: Include explicit length constraints in LLM prompts
2. **Length Validation**: Check content against allocated length after generation
3. **Dynamic Adjustment**: Expand or condense content that doesn't meet targets
4. **Budget Reallocation**: Adjust remaining page budgets based on actual usage
5. **Visual Feedback**: Provide clear feedback about length compliance

## Handling Different Document Formats

The system supports accurate page estimation for various formats:

1. **Markdown**: Special handling for headings, lists, code blocks, etc.
2. **LaTeX/PDF**: Consideration of document class, margins, font size
3. **Word/DOCX**: Standard page settings with customizable parameters
4. **HTML/Web**: Responsive estimates based on viewport dimensions

## Visualization and Reporting

The system provides visualization tools for monitoring document length:

1. **Section Distribution**: Pie charts showing page allocation by section
2. **Growth Tracking**: Line graphs showing document growth over time
3. **Compliance Indicators**: Visual indicators of length compliance
4. **Budget Meters**: Real-time display of remaining page budget

## Future Extensions

1. **Multi-format Support**: Enhanced support for specialized document formats
2. **Smart Content Scaling**: ML-based content expansion and reduction
3. **Semantic Density Analysis**: Adjust length based on information density
4. **Layout Optimization**: Adjust layout to optimize page usage
5. **Length Prediction**: Predict final length based on partial content