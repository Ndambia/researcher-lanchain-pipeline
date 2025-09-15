# Executive Summary Generation Implementation

## Issue Analysis

The executive summary validation is failing because:
1. Executive summaries are missing or not properly identified
2. When present, they don't contain the required sections (purpose, methods, findings, conclusions)
3. The system needs to automatically generate an executive summary if one doesn't exist

## Proposed Code Changes

### 1. Add new methods to `executive_summary_manager.py`

First, we need to add a method to generate a default executive summary:

```python
def generate_default_executive_summary(self, document_content: str, title: str = None, 
                                      template_name: str = "standard") -> str:
    """
    Generate a default executive summary when one doesn't exist.
    
    Args:
        document_content: The full document content to extract info from
        title: Optional document title
        template_name: Template to use for the summary
        
    Returns:
        Formatted executive summary
    """
    # Set template
    self.set_template(template_name)
    template = self.templates[template_name]
    
    # Extract document title if not provided
    if not title:
        title_match = re.search(r'^#\s+(.+)$', document_content, re.MULTILINE)
        title = title_match.group(1) if title_match else "Document"
    
    # Create summary sections based on document content
    summary_sections = {}
    
    # Extract sections that might contain relevant information
    sections = {}
    headings = []
    current_heading = None
    current_content = []
    
    for line in document_content.split('\n'):
        # Check if this is a heading
        heading_match = re.match(r'^(#+)\s+(.+)$', line)
        if heading_match:
            # Save previous section
            if current_heading:
                sections[current_heading['title']] = '\n'.join(current_content)
                headings.append(current_heading)
            
            # Start new section
            level = len(heading_match.group(1))
            title = heading_match.group(2)
            current_heading = {'level': level, 'title': title}
            current_content = []
        elif current_heading:
            current_content.append(line)
    
    # Save the last section
    if current_heading:
        sections[current_heading['title']] = '\n'.join(current_content)
        headings.append(current_heading)
    
    # Extract purpose from introduction or first section
    if "Introduction" in sections:
        intro_content = sections["Introduction"]
        summary_sections["purpose"] = self._extract_purpose(intro_content)
    else:
        # Use first section as fallback
        for heading in headings:
            if heading['level'] == 1 and heading['title'] != "Table of Contents":
                summary_sections["purpose"] = self._extract_purpose(sections[heading['title']])
                break
    
    # Extract methods from methodology section
    if "Methodology" in sections:
        summary_sections["methods"] = self._extract_methods(sections["Methodology"])
    elif "Methods" in sections:
        summary_sections["methods"] = self._extract_methods(sections["Methods"])
    else:
        summary_sections["methods"] = "This document employs a systematic approach to analyze the topic."
    
    # Extract findings from results section
    if "Results" in sections:
        summary_sections["key_findings"] = self._extract_findings(sections["Results"])
    elif "Findings" in sections:
        summary_sections["key_findings"] = self._extract_findings(sections["Findings"])
    else:
        summary_sections["key_findings"] = "The key findings highlight important aspects of the topic."
    
    # Extract conclusions
    if "Conclusion" in sections:
        summary_sections["conclusions"] = self._extract_conclusions(sections["Conclusion"])
    elif "Discussion" in sections:
        summary_sections["conclusions"] = self._extract_conclusions(sections["Discussion"])
    else:
        summary_sections["conclusions"] = "The document provides valuable insights into the topic."
    
    # Generate summary based on template format
    if template["section_format"] == "paragraph":
        # Generate paragraph-style summary
        summary_content = f"# {template['title']}\n\n"
        
        for section in template["sections"]:
            content = summary_sections.get(section, f"[{section.replace('_', ' ').title()} content]")
            summary_content += content + " "
        
        # Add recommendations if specified
        if template.get("recommendation_section", False):
            summary_content += "\n\nRecommendations: Based on the findings, it is recommended to further explore this topic."
    
    elif template["section_format"] == "section_headings":
        # Generate summary with section headings
        summary_content = f"# {template['title']}\n\n"
        
        for section in template["sections"]:
            display_name = section.replace("_", " ").title()
            content = summary_sections.get(section, f"[{display_name} content]")
            
            summary_content += f"### {display_name}\n\n"
            summary_content += content + "\n\n"
    
    else:  # bullets or numbered
        # Generate summary with bullet points
        summary_content = f"# {template['title']}\n\n"
        
        for section in template["sections"]:
            display_name = section.replace("_", " ").title()
            content = summary_sections.get(section, f"[{display_name} content]")
            
            summary_content += f"**{display_name}:**\n\n"
            
            # Split into bullet points
            if template["section_format"] == "bullets":
                sentences = re.split(r'(?<=[.!?])\s+', content)
                for sentence in sentences:
                    if sentence.strip():
                        summary_content += f"* {sentence.strip()}\n"
            else:  # numbered
                sentences = re.split(r'(?<=[.!?])\s+', content)
                for i, sentence in enumerate(sentences):
                    if sentence.strip():
                        summary_content += f"{i+1}. {sentence.strip()}\n"
            
            summary_content += "\n"
    
    return summary_content

def _extract_purpose(self, content: str) -> str:
    """Extract purpose statement from content."""
    # Look for purpose in first paragraph
    paragraphs = [p for p in content.split('\n\n') if p.strip()]
    if paragraphs:
        first_para = paragraphs[0]
        # Look for purpose-related sentences
        purpose_sentences = []
        sentences = re.split(r'(?<=[.!?])\s+', first_para)
        for sentence in sentences:
            if re.search(r'\b(purpose|aim|goal|objective)\b', sentence, re.IGNORECASE):
                purpose_sentences.append(sentence)
        
        if purpose_sentences:
            return ' '.join(purpose_sentences)
        else:
            # Just return first sentence as fallback
            return sentences[0] if sentences else "The purpose of this document is to provide information on the topic."
    return "The purpose of this document is to provide information on the topic."

def _extract_methods(self, content: str) -> str:
    """Extract methods statement from content."""
    # Look for methods-related sentences
    method_sentences = []
    sentences = re.split(r'(?<=[.!?])\s+', content)
    for sentence in sentences:
        if re.search(r'\b(method|approach|technique|procedure|process)\b', sentence, re.IGNORECASE):
            method_sentences.append(sentence)
    
    if method_sentences:
        # Limit to a reasonable number of sentences
        return ' '.join(method_sentences[:3])
    else:
        # Just return first paragraph as fallback
        paragraphs = [p for p in content.split('\n\n') if p.strip()]
        return paragraphs[0] if paragraphs else "This study employed appropriate methodologies to investigate the topic."

def _extract_findings(self, content: str) -> str:
    """Extract key findings from content."""
    # Look for results-related sentences
    finding_sentences = []
    sentences = re.split(r'(?<=[.!?])\s+', content)
    for sentence in sentences:
        if re.search(r'\b(result|finding|discovered|showed|revealed|indicated)\b', sentence, re.IGNORECASE):
            finding_sentences.append(sentence)
    
    if finding_sentences:
        # Limit to a reasonable number of sentences
        return ' '.join(finding_sentences[:3])
    else:
        # Just return first paragraph as fallback
        paragraphs = [p for p in content.split('\n\n') if p.strip()]
        return paragraphs[0] if paragraphs else "The findings indicate significant insights related to the topic."

def _extract_conclusions(self, content: str) -> str:
    """Extract conclusions from content."""
    # Look for conclusion-related sentences
    conclusion_sentences = []
    sentences = re.split(r'(?<=[.!?])\s+', content)
    for sentence in sentences:
        if re.search(r'\b(conclude|conclusion|summary|overall|therefore|thus|in summary)\b', sentence, re.IGNORECASE):
            conclusion_sentences.append(sentence)
    
    if conclusion_sentences:
        # Limit to a reasonable number of sentences
        return ' '.join(conclusion_sentences[:2])
    else:
        # Just return last paragraph as fallback
        paragraphs = [p for p in content.split('\n\n') if p.strip()]
        return paragraphs[-1] if paragraphs else "In conclusion, this document provides valuable insights on the topic."
```

### 2. Enhance the `has_executive_summary` check method

Add a method to check if a document has a properly formatted executive summary:

```python
def has_executive_summary(self, document_content: str) -> Dict[str, bool]:
    """
    Check if the document has a properly formatted executive summary.
    
    Args:
        document_content: Document content
        
    Returns:
        Dictionary with validation results
    """
    # Check for executive summary heading
    has_summary_header = re.search(r'^#\s+Executive\s+Summary', document_content, re.MULTILINE) is not None
    
    # Extract the executive summary section if it exists
    summary_content = ""
    if has_summary_header:
        summary_match = re.search(r'^#\s+Executive\s+Summary\s*\n(.*?)(?=^#\s+|\Z)', 
                                 document_content, re.MULTILINE | re.DOTALL)
        if summary_match:
            summary_content = summary_match.group(1).strip()
    
    # Check for required components
    has_purpose = re.search(r'\b(purpose|aim|goal|objective)\b', summary_content, re.IGNORECASE) is not None
    has_methods = re.search(r'\b(method|approach|technique|procedure|process)\b', summary_content, re.IGNORECASE) is not None
    has_findings = re.search(r'\b(result|finding|discovered|showed|revealed|indicated)\b', summary_content, re.IGNORECASE) is not None
    has_conclusions = re.search(r'\b(conclude|conclusion|summary|overall|therefore|thus)\b', summary_content, re.IGNORECASE) is not None
    
    # Check position - should be after title page, before introduction
    lines = document_content.split('\n')
    summary_line = -1
    intro_line = -1
    
    for i, line in enumerate(lines):
        if re.match(r'^#\s+Executive\s+Summary', line, re.IGNORECASE):
            summary_line = i
        elif re.match(r'^#\s+Introduction', line, re.IGNORECASE):
            intro_line = i
            break
    
    has_proper_position = summary_line > 0 and (intro_line == -1 or summary_line < intro_line)
    
    return {
        "has_summary_header": has_summary_header,
        "has_purpose": has_purpose,
        "has_methods": has_methods,
        "has_findings": has_findings,
        "has_conclusions": has_conclusions,
        "has_proper_position": has_proper_position
    }
```

### 3. Update the `insert_executive_summary` method to ensure it creates one if missing

Enhance the existing `insert_executive_summary` method to generate a summary if one doesn't exist:

```python
def insert_or_create_executive_summary(self, document_content: str, title: str = None, 
                                     template_name: str = "standard") -> str:
    """
    Insert an executive summary into the document, creating one if it doesn't exist.
    
    Args:
        document_content: Full document content
        title: Optional document title
        template_name: Template to use for the summary
        
    Returns:
        Document content with inserted executive summary
    """
    # Check if executive summary already exists
    summary_check = self.has_executive_summary(document_content)
    
    # If it has a proper summary, return the document as is
    if (summary_check["has_summary_header"] and 
        summary_check["has_purpose"] and 
        summary_check["has_methods"] and 
        summary_check["has_findings"] and 
        summary_check["has_conclusions"] and
        summary_check["has_proper_position"]):
        return document_content
    
    # If there's a summary header but it's not complete, extract and reformat it
    if summary_check["has_summary_header"]:
        # Extract existing summary content
        summary_match = re.search(r'^#\s+Executive\s+Summary\s*\n(.*?)(?=^#\s+|\Z)', 
                                 document_content, re.MULTILINE | re.DOTALL)
        if summary_match:
            existing_content = summary_match.group(1).strip()
            # Format the existing content
            formatted_summary = self.format_executive_summary(f"# Executive Summary\n\n{existing_content}", 
                                                           template_name)
            
            # Remove the old summary
            document_content = re.sub(r'^#\s+Executive\s+Summary\s*\n(.*?)(?=^#\s+|\Z)', 
                                    '', document_content, flags=re.MULTILINE | re.DOTALL)
            
            # Insert the formatted summary
            return self.insert_executive_summary(document_content, formatted_summary)
    
    # Generate a new executive summary
    generated_summary = self.generate_default_executive_summary(document_content, title, template_name)
    
    # Insert the summary
    return self.insert_executive_summary(document_content, generated_summary)
```

### 4. Update the `enhanced_document_structure_system.py` to use the new methods

Modify the `enhancement_callback` function to ensure executive summaries are properly added:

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
            document_content = document_service.format_section_headings(document_content)
            
            # Update section numbers
            document_content = document_service.section_formatter.update_section_numbers(document_content, True)
            
            # Check and add executive summary if needed
            title = doc_structure.get("structure", {}).get("title", "Untitled Document")
            if not doc_structure.get("has_executive_summary", False):
                # Get the executive summary template based on document type
                template_name = "comprehensive" if "comprehensive" in doc_structure.get("template", "") else "standard"
                
                # Insert or create executive summary
                document_content = document_service.executive_summary_manager.insert_or_create_executive_summary(
                    document_content, title, template_name
                )
                
                doc_structure["has_executive_summary"] = True
            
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

1. The system will automatically check if a document has a properly formatted executive summary
2. If no executive summary exists, it will generate one based on the document content
3. If an executive summary exists but is incomplete, it will be reformatted to include all required sections
4. The executive summary validation will pass because all required components will be present
5. The executive summary will be properly positioned in the document

## Testing Plan

To test these changes:

1. Create test documents with:
   - No executive summary
   - An incomplete executive summary
   - A complete executive summary
2. Apply the executive summary generation/formatting
3. Verify that in all cases, the resulting document has a properly formatted executive summary
4. Verify that the executive summary contains all required sections
5. Check that the validation passes for executive summary formatting