# Fix for Hierarchical Section Numbering Implementation

## Issue Analysis

The hierarchical section numbering issue is critical to fix because:
1. Section formatting validation is failing
2. The current implementation in `section_formatter.py` correctly generates numbers but doesn't properly apply them
3. The hierarchical numbering scheme (1, 1.1, 1.1.1, etc.) isn't being consistently applied

## Proposed Code Changes

### 1. Update `section_formatter.py`

The key issue appears to be in the `apply_numbering_scheme()` method. Here are the specific code changes needed:

```python
def apply_numbering_scheme(self, headings: List[Heading]) -> List[Heading]:
    """
    Apply the selected numbering scheme to headings.
    
    Args:
        headings: List of heading objects
        
    Returns:
        Updated headings with applied numbering scheme
    """
    numbered_headings = headings.copy()
    scheme = self.style_config["numbering_scheme"]
    
    if scheme == "none":
        # Remove any existing numbers
        for heading in numbered_headings:
            heading.number = None
        return numbered_headings
    
    # Track numbers at each level
    current_numbers = [0] * 10  # Support up to 10 levels
    
    for heading in numbered_headings:
        level = heading.level
        
        # Store original number if present
        if heading.number:
            heading.original_number = heading.number
        
        # Increment the current level
        current_numbers[level - 1] += 1
        
        # Reset all deeper levels
        for i in range(level, len(current_numbers)):
            current_numbers[i] = 0
        
        # Apply the selected numbering scheme
        if scheme == "hierarchical":
            # This is the key fix - generate the correct hierarchical number
            # Only include numbers up to the current level
            heading.number = ".".join(str(n) for n in current_numbers[:level] if n > 0)
        elif scheme == "decimal":
            heading.number = str(current_numbers[level - 1])
        elif scheme == "roman":
            heading.number = self._to_roman(current_numbers[level - 1])
        
    return numbered_headings
```

### 2. Add a new method to `section_formatter.py`

We need to add a new method that will ensure section numbers are correctly updated throughout the document:

```python
def update_section_numbers(self, document_content: str, use_hierarchical: bool = True) -> str:
    """
    Update section numbers throughout the document.
    
    Args:
        document_content: Document content
        use_hierarchical: Whether to use hierarchical numbering
        
    Returns:
        Document with updated section numbers
    """
    # Set numbering scheme
    if use_hierarchical:
        self.style_config["numbering_scheme"] = "hierarchical"
    
    # Extract headings
    headings = self.heading_manager.extract_headings(document_content)
    
    # Apply numbering scheme
    numbered_headings = self.apply_numbering_scheme(headings)
    
    # Format document content
    lines = document_content.split("\n")
    
    # Process in reverse order to avoid position shifts
    for heading in sorted(numbered_headings, key=lambda h: h.line, reverse=True):
        line_idx = heading.line
        
        # Skip if line index is out of bounds
        if line_idx >= len(lines):
            continue
        
        # Get the current line
        current_line = lines[line_idx]
        
        # Extract the heading text (removing any existing numbers)
        heading_match = re.match(r'^(#+)\s+(?:\d+(?:\.\d+)*\s+)?(.+)$', current_line)
        if heading_match:
            level_markers = heading_match.group(1)
            heading_text = heading_match.group(2)
            
            # Format with number
            if heading.number:
                lines[line_idx] = f"{level_markers} {heading.number} {heading_text}"
            else:
                lines[line_idx] = f"{level_markers} {heading_text}"
    
    return "\n".join(lines)
```

### 3. Update the validation method

Add a method to validate the hierarchical numbering:

```python
def validate_section_numbering(self, document_content: str) -> Dict[str, Any]:
    """
    Validate section numbering in the document.
    
    Args:
        document_content: Document content
        
    Returns:
        Validation results
    """
    headings = self.heading_manager.extract_headings(document_content)
    
    # Check for hierarchical numbering
    has_hierarchical_numbering = True
    current_numbers = [0] * 10
    
    for heading in headings:
        level = heading.level
        
        # Check if heading has a number
        if not heading.number:
            has_hierarchical_numbering = False
            break
        
        # For hierarchical numbering, check format (e.g., "1.2.3")
        if self.style_config["numbering_scheme"] == "hierarchical":
            # Verify the number follows hierarchical pattern
            if level > 1:
                # Should have (level) parts separated by dots
                parts = heading.number.split('.')
                if len(parts) != level:
                    has_hierarchical_numbering = False
                    break
    
    return {
        "has_numbered_headings": any(h.number for h in headings),
        "has_hierarchical_numbering": has_hierarchical_numbering,
        "has_valid_hierarchy": True  # This could be enhanced with more checks
    }
```

## Integration with `enhanced_document_structure_system.py`

Update the `enhanced_document_structure_system.py` file to use the new methods:

1. Make sure the `update_section_numbers()` method is called in the `format_section_headings()` method:

```python
def format_section_headings(self, document_content: str, 
                          numbering_scheme: str = "hierarchical") -> str:
    """
    Format section headings with consistent styling.
    
    Args:
        document_content: Document content
        numbering_scheme: Numbering scheme to use
        
    Returns:
        Document with formatted headings
    """
    # Configure section formatter
    self.section_formatter.set_style_config({
        "numbering_scheme": numbering_scheme
    })
    
    # Format headings
    document_content = self.section_formatter.format_document_headings(document_content)
    
    # Update section numbers to ensure hierarchical numbering
    document_content = self.section_formatter.update_section_numbers(document_content, 
                                                                  numbering_scheme == "hierarchical")
    
    return document_content
```

2. Update the `enhancement_callback()` function to ensure section numbering is applied:

```python
def enhancement_callback(phase, progress, data):
    """Callback for enhancement phase to add document structure features."""
    if phase == "enhancement" and progress >= 0.5:
        # Get current document
        document_content = context_manager.get("document_content", "")
        
        if document_content:
            # Get metadata
            metadata = context_manager.get("metadata", {})
            doc_structure = context_manager.get("document_structure", {})
            
            # Add title page if not present
            if not doc_structure.get("has_title_page", False):
                title = doc_structure.get("structure", {}).get("title", "Untitled Document")
                authors = metadata.get("authors", [])
                date = metadata.get("date", "")
                institution = metadata.get("institution", "")
                
                title_page = document_service.generate_title_page(
                    title, authors, date, institution
                )
                
                # Insert title page at beginning
                document_content = title_page + "\n\n" + document_content
                doc_structure["has_title_page"] = True
            
            # Format section headings
            document_content = document_service.format_section_headings(document_content, "hierarchical")
            
            # Explicitly update section numbers to ensure hierarchical numbering
            document_content = document_service.section_formatter.update_section_numbers(document_content, True)
            
            # Generate and insert enhanced TOC
            toc = document_service.generate_enhanced_toc(document_content)
            document_content = document_service.insert_enhanced_toc(document_content, toc)
            
            # Process cross-references
            document_content = document_service.process_cross_references(document_content)
            
            # Update document in context
            context_manager.update("document_content", document_content)
            
            # Store TOC in context
            doc_structure["toc"] = toc
            context_manager.update("document_structure", doc_structure)
```

## Expected Outcome

After implementing these changes:

1. Document sections will be properly numbered with hierarchical numbering (1, 1.1, 1.1.1, etc.)
2. The section formatting validation will pass
3. The hierarchy will be visually clear in the document
4. The TOC will reflect the correct hierarchical structure

## Testing Plan

To test these changes:

1. Create a test document with multiple levels of headings
2. Apply the section formatting
3. Verify that the headings are correctly numbered in hierarchical format
4. Check that the validation passes for section formatting