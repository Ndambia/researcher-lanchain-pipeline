# Comprehensive Report Template Implementation

## Issue Analysis

The validation shows that the comprehensive report template is not being properly applied during document generation, causing:
1. Missing required sections
2. Inconsistent document structure
3. Failure to adhere to the expected template format

## Proposed Code Changes

### 1. Enhance the `enhanced_structure_template_manager.py` Template Application

First, we need to update the `generate_document_skeleton()` method to ensure it properly applies the template:

```python
def generate_document_skeleton(self, template_name: str, title: str, metadata: Dict[str, Any]) -> str:
    """
    Generate a complete document skeleton based on the template.
    
    Args:
        template_name: Template name
        title: Document title
        metadata: Document metadata
        
    Returns:
        Document skeleton with all sections and proper structure
    """
    # Ensure we're using a valid template, defaulting to comprehensive_report if not specified
    if template_name not in self.templates:
        template_name = "comprehensive_report"
        
    template = self.load_template(template_name)
    structure = self.create_base_structure(template, title)
    
    # Start building the document
    doc_lines = []
    
    # Add title page placeholder
    doc_lines.extend([
        "<!-- TITLE PAGE -->",
        f"# {title}",
        "",
        "**Authors:** " + (", ".join(metadata.get("authors", [])) if isinstance(metadata.get("authors", []), list) else metadata.get("authors", "Author Name")),
        "",
        "**Date:** " + metadata.get("date", "Current Date"),
        "",
        "**Institution:** " + metadata.get("institution", "Institution Name"),
        "",
        "<!-- END TITLE PAGE -->",
        "",
        ""
    ])
    
    # Add table of contents placeholder
    doc_lines.extend([
        "# Table of Contents",
        "",
        "[TOC]",
        "",
        ""
    ])
    
    # Add executive summary if in template
    if any(s["title"] == "Executive Summary" for s in template.get("sections", [])):
        doc_lines.extend([
            "# Executive Summary",
            "",
            "[Executive summary content goes here. This should provide a brief overview of the entire document, "
            "including purpose, methodology, key findings, and recommendations.]",
            "",
            ""
        ])
    
    # Add abstract if in template
    if any(s["title"] == "Abstract" for s in template.get("sections", [])):
        doc_lines.extend([
            "# Abstract",
            "",
            "[Abstract content goes here. This should provide a concise summary of the research, "
            "including objectives, methods, results, and conclusions.]",
            "",
            ""
        ])
    
    # Add all required sections in the correct order
    required_sections = template.get("required_sections", [])
    
    # Add each section from the template structure in order
    for section in structure.sections:
        # Skip sections already added
        if section.title in ["Executive Summary", "Abstract", "Table of Contents"]:
            continue
            
        # Add section header
        doc_lines.append(f"# {section.title}")
        doc_lines.append("")
        
        # Add section description based on section type
        if section.title == "Introduction":
            doc_lines.append("This section introduces the topic, provides background information, states the purpose and scope of the document, and outlines the research questions or objectives.")
        elif section.title == "Methodology":
            doc_lines.append("This section describes the methods and approaches used in the research or analysis, including data collection techniques, analytical frameworks, and tools utilized.")
        elif section.title == "Results":
            doc_lines.append("This section presents the findings and outcomes of the research or analysis in a clear and organized manner.")
        elif section.title == "Discussion":
            doc_lines.append("This section interprets the results, discusses their implications, addresses limitations, and relates the findings to previous research or the broader context.")
        elif section.title == "Conclusion":
            doc_lines.append("This section summarizes the key findings, draws conclusions based on the evidence presented, and may offer recommendations for future actions or research.")
        elif section.title == "References":
            doc_lines.append("This section lists all sources cited in the document, formatted according to the appropriate citation style.")
        else:
            doc_lines.append(f"[{section.title} content goes here.]")
        
        doc_lines.append("")
        
        # Add subsections
        for subsection in section.subsections:
            doc_lines.append(f"## {subsection.title}")
            doc_lines.append("")
            doc_lines.append(f"[{subsection.title} content goes here.]")
            doc_lines.append("")
    
    return "\n".join(doc_lines)
```

### 2. Add Template Validation Method

Add a method to validate that a document conforms to the template structure:

```python
def validate_template_application(self, document_content: str, template_name: str = "comprehensive_report") -> Dict[str, Any]:
    """
    Validate that a document conforms to the template structure.
    
    Args:
        document_content: Document content
        template_name: Template name to validate against
        
    Returns:
        Dictionary with validation results
    """
    template = self.load_template(template_name)
    
    # Extract section titles from document
    section_pattern = r'^#\s+(.+)$'
    subsection_pattern = r'^##\s+(.+)$'
    
    document_sections = []
    document_subsections = {}
    current_section = None
    
    for line in document_content.split('\n'):
        section_match = re.match(section_pattern, line)
        subsection_match = re.match(subsection_pattern, line)
        
        if section_match:
            section_title = section_match.group(1).strip()
            document_sections.append(section_title)
            current_section = section_title
            document_subsections[current_section] = []
        elif subsection_match and current_section:
            subsection_title = subsection_match.group(1).strip()
            document_subsections[current_section].append(subsection_title)
    
    # Check for required sections
    required_sections = template.get("required_sections", [])
    found_sections = [s for s in document_sections if s in required_sections]
    missing_sections = [s for s in required_sections if s not in document_sections]
    
    # Check section order
    template_section_order = [s["title"] for s in template.get("sections", [])]
    
    # Filter out sections that aren't in the document
    expected_order = [s for s in template_section_order if s in document_sections]
    actual_order = [s for s in document_sections if s in template_section_order]
    
    # Compare actual vs. expected section order
    correct_order = expected_order == actual_order
    
    # Check subsections for each section
    subsection_validation = {}
    for section in template.get("sections", []):
        section_title = section["title"]
        
        if "subsections" in section and section_title in document_sections:
            expected_subsections = [s["title"] for s in section["subsections"]]
            actual_subsections = document_subsections.get(section_title, [])
            
            # Check for required subsections
            required_subsections = [s["title"] for s in section["subsections"] if s.get("required", False)]
            found_subsections = [s for s in actual_subsections if s in required_subsections]
            missing_subsections = [s for s in required_subsections if s not in actual_subsections]
            
            subsection_validation[section_title] = {
                "found": found_subsections,
                "missing": missing_subsections,
                "valid": len(missing_subsections) == 0
            }
    
    return {
        "template_name": template_name,
        "required_sections": required_sections,
        "found_sections": found_sections,
        "missing_sections": missing_sections,
        "correct_order": correct_order,
        "subsection_validation": subsection_validation,
        "valid": len(missing_sections) == 0 and correct_order
    }
```

### 3. Add Method to Enforce Template Structure

Add a method to enforce the template structure by adding missing sections:

```python
def enforce_template_structure(self, document_content: str, template_name: str = "comprehensive_report") -> str:
    """
    Enforce the template structure by adding missing sections.
    
    Args:
        document_content: Document content
        template_name: Template name to enforce
        
    Returns:
        Updated document content with required sections
    """
    # Validate current structure
    validation = self.validate_template_application(document_content, template_name)
    
    # If already valid, return as is
    if validation["valid"]:
        return document_content
    
    # Load template
    template = self.load_template(template_name)
    
    # Get missing sections
    missing_sections = validation["missing_sections"]
    
    # If no missing sections, return as is
    if not missing_sections:
        return document_content
    
    # Extract existing sections
    section_pattern = r'^#\s+(.+)$'
    sections = {}
    current_section = None
    current_content = []
    
    lines = document_content.split('\n')
    for i, line in enumerate(lines):
        section_match = re.match(section_pattern, line)
        
        if section_match:
            # Save previous section
            if current_section:
                sections[current_section] = {
                    "content": current_content,
                    "index": sections[current_section]["index"]
                }
            
            # Start new section
            section_title = section_match.group(1).strip()
            current_section = section_title
            sections[current_section] = {
                "content": [],
                "index": i
            }
            current_content = []
        elif current_section:
            current_content.append(line)
    
    # Save the last section
    if current_section:
        sections[current_section] = {
            "content": current_content,
            "index": sections[current_section]["index"]
        }
    
    # Get template section order
    template_section_order = [s["title"] for s in template.get("sections", [])]
    
    # Determine insertion points for missing sections
    insert_points = {}
    for section_title in missing_sections:
        # Find position in template order
        template_index = template_section_order.index(section_title)
        
        # Find where to insert in document
        insertion_index = len(lines)  # Default to end of document
        
        # Try to find a section that comes after this one in the template
        for next_section in template_section_order[template_index+1:]:
            if next_section in sections:
                insertion_index = sections[next_section]["index"]
                break
        
        insert_points[section_title] = insertion_index
    
    # Generate content for missing sections
    missing_section_content = {}
    for section_title in missing_sections:
        # Find the section in template
        section_config = next((s for s in template.get("sections", []) if s["title"] == section_title), None)
        
        if section_config:
            section_lines = [
                f"# {section_title}",
                "",
                f"[{section_title} content goes here.]",
                ""
            ]
            
            # Add subsections if defined
            if "subsections" in section_config:
                for subsection in section_config["subsections"]:
                    section_lines.extend([
                        f"## {subsection['title']}",
                        "",
                        f"[{subsection['title']} content goes here.]",
                        ""
                    ])
            
            missing_section_content[section_title] = section_lines
    
    # Insert missing sections (in reverse order to avoid position shifts)
    for section_title in sorted(missing_sections, key=lambda s: -insert_points[s]):
        insertion_index = insert_points[section_title]
        content = missing_section_content[section_title]
        
        lines[insertion_index:insertion_index] = content
    
    return "\n".join(lines)
```

### 4. Update `enhanced_document_structure_system.py` to use these methods

Update the `EnhancedDocumentStructureService` class to use the new template validation and enforcement methods:

```python
def validate_structure(self, document_content: str) -> Dict[str, Any]:
    """
    Validate the document structure against the template.
    
    Args:
        document_content: Document content
        
    Returns:
        Validation results
    """
    # Validate title page
    title_page_validation = self.title_page_generator.validate_title_page(document_content)
    
    # Validate TOC
    toc_validation = self.toc_generator.validate_toc(document_content)
    
    # Validate section formatting
    section_validation = self.section_formatter.validate_section_numbering(document_content)
    
    # Validate executive summary
    summary_validation = self.executive_summary_manager.has_executive_summary(document_content)
    
    # Validate template application
    template_validation = self.template_manager.validate_template_application(
        document_content, self.structure_template
    )
    
    # Overall validation
    valid = (
        title_page_validation.get("valid", False) and
        toc_validation.get("valid", False) and
        section_validation.get("has_hierarchical_numbering", False) and
        summary_validation.get("has_summary_header", False) and
        summary_validation.get("has_purpose", False) and
        summary_validation.get("has_methods", False) and
        summary_validation.get("has_findings", False) and
        summary_validation.get("has_conclusions", False) and
        template_validation.get("valid", False)
    )
    
    # Compile validation issues
    issues = []
    
    if not title_page_validation.get("valid", False):
        issues.append("Invalid title page")
    
    if not toc_validation.get("valid", False):
        issues.append("Invalid table of contents")
    
    if not section_validation.get("has_hierarchical_numbering", False):
        issues.append("Section formatting validation failed")
    
    if not (summary_validation.get("has_summary_header", False) and
            summary_validation.get("has_purpose", False) and
            summary_validation.get("has_methods", False) and
            summary_validation.get("has_findings", False) and
            summary_validation.get("has_conclusions", False)):
        issues.append("Executive summary validation failed")
    
    if not template_validation.get("valid", False):
        issues.append(f"Missing required sections: {template_validation.get('missing_sections', [])}")
    
    return {
        "valid": valid,
        "issues": issues,
        "title_page": title_page_validation,
        "toc": toc_validation,
        "section_formatting": section_validation,
        "executive_summary": summary_validation,
        "template": template_validation
    }

def apply_template(self, document_content: str) -> str:
    """
    Apply the template structure to the document, adding missing sections.
    
    Args:
        document_content: Document content
        
    Returns:
        Document with template structure applied
    """
    return self.template_manager.enforce_template_structure(
        document_content, self.structure_template
    )

def generate_complete_document(self, title: str, metadata: Dict[str, Any], 
                            template_name: str = "comprehensive_report") -> str:
    """
    Generate a complete document skeleton with all components.
    
    Args:
        title: Document title
        metadata: Document metadata
        template_name: Template name to use
        
    Returns:
        Complete document with all components
    """
    # Ensure we're using the comprehensive report template by default
    self.structure_template = template_name
    
    # Generate document skeleton
    doc_content = self.template_manager.generate_document_skeleton(
        template_name, title, metadata
    )
    
    # Replace title page placeholder with actual title page
    if "<!-- TITLE PAGE -->" in doc_content and "<!-- END TITLE PAGE -->" in doc_content:
        # Extract title page section
        title_page_start = doc_content.find("<!-- TITLE PAGE -->")
        title_page_end = doc_content.find("<!-- END TITLE PAGE -->") + len("<!-- END TITLE PAGE -->")
        
        # Generate title page
        authors = metadata.get("authors", [])
        if isinstance(authors, str):
            authors = [authors]
            
        title_page = self.generate_title_page(
            title=title,
            authors=authors,
            date=metadata.get("date"),
            institution=metadata.get("institution"),
            additional_info={k: v for k, v in metadata.items() 
                            if k not in ["title", "authors", "date", "institution"]}
        )
        
        # Replace placeholder
        doc_content = (
            doc_content[:title_page_start] + 
            title_page + 
            doc_content[title_page_end:]
        )
    
    # Format headings
    doc_content = self.format_section_headings(doc_content)
    
    # Generate and insert TOC
    toc = self.generate_enhanced_toc(doc_content)
    doc_content = self.insert_enhanced_toc(doc_content, toc)
    
    # Format executive summary if present
    if "# Executive Summary" in doc_content:
        # Extract executive summary section
        exec_start = doc_content.find("# Executive Summary")
        next_heading = doc_content.find("\n# ", exec_start + 1)
        
        if next_heading > 0:
            exec_section = doc_content[exec_start:next_heading]
            formatted_exec = self.executive_summary_manager.format_executive_summary(exec_section)
            
            doc_content = (
                doc_content[:exec_start] + 
                formatted_exec + 
                doc_content[next_heading:]
            )
    else:
        # Generate and insert executive summary
        generated_summary = self.executive_summary_manager.generate_default_executive_summary(
            doc_content, title
        )
        doc_content = self.executive_summary_manager.insert_executive_summary(
            doc_content, generated_summary
        )
    
    # Enforce template structure
    doc_content = self.apply_template(doc_content)
    
    return doc_content
```

### 5. Update the `enhancement_callback` function in the pipeline

Modify the `enhancement_callback` function to enforce the template structure:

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
            
            # Apply template structure to ensure all required sections are present
            document_content = document_service.apply_template(document_content)
            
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

1. The comprehensive report template will be properly applied to all documents
2. All required sections will be included in the correct order
3. Missing sections will be automatically added with appropriate placeholder content
4. The template validation will pass because all required components will be present
5. The document structure will adhere to the expected template format

## Testing Plan

To test these changes:

1. Create test documents with:
   - Missing required sections
   - Sections in the wrong order
   - Missing subsections
2. Apply the template enforcement
3. Verify that the resulting document has all required sections in the correct order
4. Verify that the document structure conforms to the template
5. Check that the validation passes for template application