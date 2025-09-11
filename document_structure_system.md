# Table of Contents and Document Structure Generation System

## Overview

The Document Structure System manages the organization, hierarchy, and navigation elements of generated documents. It ensures proper structuring with consistent heading levels, automatically generates tables of contents, tracks section numbers, and enforces document structure templates appropriate for academic and research papers.

## System Architecture

```mermaid
graph TD
    DSS[Document Structure Service]
    
    subgraph Core Components
        TOC[TOC Generator]
        HM[Heading Manager]
        SN[Section Numberer]
        ST[Structure Templates]
        NL[Navigation Links]
    end
    
    subgraph Services
        FM[Front Matter Generator]
        VM[Validation Module]
        PV[Preview Generator]
    end
    
    DSS --> TOC
    DSS --> HM
    DSS --> SN
    DSS --> ST
    DSS --> NL
    
    TOC <--> FM
    HM <--> VM
    ST <--> VM
    NL <--> PV
    SN <--> HM
```

## Document Structure Service API

```python
class DocumentStructureService:
    """Main service for managing document structure and table of contents."""
    
    def __init__(self, structure_template="academic_paper"):
        """
        Initialize document structure service with specified template.
        
        Args:
            structure_template (str): Template name for document structure
        """
        self.structure_template = structure_template
        self.toc_generator = TOCGenerator()
        self.heading_manager = HeadingManager()
        self.section_numberer = SectionNumberer()
        self.template_manager = StructureTemplateManager()
        self.navigation_manager = NavigationManager()
        self.template = self.template_manager.load_template(structure_template)
        
    def generate_structure(self, title, research_questions=None, sections=None):
        """
        Generate a document structure based on template.
        
        Args:
            title (str): Document title
            research_questions (list, optional): Research questions
            sections (list, optional): Custom sections to include
            
        Returns:
            dict: Complete document structure
        """
        # Start with template structure
        structure = self.template_manager.create_base_structure(
            self.template, title, research_questions
        )
        
        # Merge custom sections if provided
        if sections:
            structure = self.template_manager.merge_custom_sections(
                structure, sections
            )
            
        # Apply section numbering
        structure = self.section_numberer.apply_section_numbers(structure)
        
        return structure
        
    def generate_toc(self, document_content, max_depth=3, include_numbers=True):
        """
        Generate table of contents from document content.
        
        Args:
            document_content (str): Document content with headings
            max_depth (int): Maximum heading depth to include
            include_numbers (bool): Whether to include section numbers
            
        Returns:
            str: Formatted table of contents
        """
        headings = self.heading_manager.extract_headings(document_content)
        return self.toc_generator.generate(
            headings, max_depth, include_numbers
        )
        
    def validate_structure(self, document_content):
        """
        Validate document structure against template requirements.
        
        Args:
            document_content (str): Document content to validate
            
        Returns:
            dict: Validation results with any issues
        """
        headings = self.heading_manager.extract_headings(document_content)
        return self.heading_manager.validate_hierarchy(
            headings, self.template.get("required_sections", [])
        )
        
    def insert_toc(self, document_content, toc=None, placeholder="[TOC]"):
        """
        Insert table of contents into document at placeholder.
        
        Args:
            document_content (str): Document content
            toc (str, optional): Pre-generated TOC, or generate if None
            placeholder (str): Placeholder text to replace with TOC
            
        Returns:
            str: Document with inserted TOC
        """
        if toc is None:
            toc = self.generate_toc(document_content)
            
        if placeholder in document_content:
            return document_content.replace(placeholder, toc)
        else:
            # Find a suitable position after title, before first section
            return self.toc_generator.insert_at_position(document_content, toc)
            
    def update_section_numbers(self, document_content, force_update=False):
        """
        Update section numbers throughout document.
        
        Args:
            document_content (str): Document content
            force_update (bool): Whether to force update existing numbers
            
        Returns:
            str: Document with updated section numbers
        """
        headings = self.heading_manager.extract_headings(document_content)
        numbered_headings = self.section_numberer.apply_section_numbers(headings)
        return self.heading_manager.update_document_headings(
            document_content, numbered_headings, force_update
        )
        
    def generate_front_matter(self, metadata):
        """
        Generate document front matter (title page, abstract, etc.).
        
        Args:
            metadata (dict): Document metadata
            
        Returns:
            str: Formatted front matter
        """
        return self.template_manager.generate_front_matter(
            self.template, metadata
        )
        
    def add_navigation_aids(self, document_content):
        """
        Add navigation links to document (prev/next section, back to top).
        
        Args:
            document_content (str): Document content
            
        Returns:
            str: Document with navigation links
        """
        return self.navigation_manager.add_navigation_links(document_content)
```

## Core Components

### TOC Generator

```python
class TOCGenerator:
    """Generates table of contents from document headings."""
    
    def generate(self, headings, max_depth=3, include_numbers=True):
        """
        Generate table of contents from headings list.
        
        Args:
            headings (list): List of heading dictionaries
            max_depth (int): Maximum heading level to include
            include_numbers (bool): Whether to include section numbers
            
        Returns:
            str: Formatted table of contents
        """
        toc_lines = ["# Table of Contents", ""]
        
        for heading in headings:
            level = heading.get("level", 1)
            
            # Skip headings deeper than max_depth
            if level > max_depth:
                continue
                
            # Create indent based on level
            indent = "    " * (level - 1)
            
            # Format the entry
            title = heading.get("text", "")
            section_number = heading.get("number", "") if include_numbers else ""
            
            if section_number:
                section_number += " "
                
            # Create link target
            link_target = self._create_link_target(title)
            
            toc_lines.append(f"{indent}- [{section_number}{title}](#{link_target})")
            
        return "\n".join(toc_lines)
        
    def insert_at_position(self, document_content, toc):
        """
        Insert TOC at an appropriate position in the document.
        
        Args:
            document_content (str): Document content
            toc (str): Table of contents to insert
            
        Returns:
            str: Document with inserted TOC
        """
        lines = document_content.split("\n")
        
        # Find the document title (first level 1 heading)
        title_index = -1
        for i, line in enumerate(lines):
            if line.startswith("# "):
                title_index = i
                break
                
        if title_index >= 0:
            # Insert after title with a blank line
            return "\n".join(lines[:title_index+1] + ["", "", toc, ""] + lines[title_index+1:])
        else:
            # If no title found, insert at the beginning
            return toc + "\n\n" + document_content
            
    def _create_link_target(self, text):
        """Create a link target from heading text."""
        # Convert to lowercase, replace spaces with hyphens, remove special chars
        return re.sub(r'[^\w\- ]', '', text.lower().replace(' ', '-'))
```

### Heading Manager

```python
class HeadingManager:
    """Manages document headings and hierarchy."""
    
    def extract_headings(self, document_content):
        """
        Extract all headings from document content.
        
        Args:
            document_content (str): Document content
            
        Returns:
            list: List of heading dictionaries with level, text, position
        """
        headings = []
        lines = document_content.split("\n")
        
        for i, line in enumerate(lines):
            # Match markdown headings (# Heading)
            heading_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            
            if heading_match:
                level = len(heading_match.group(1))
                text = heading_match.group(2).strip()
                
                # Extract existing section number if present
                section_match = re.match(r'^(\d+(?:\.\d+)*)\s+(.+)$', text)
                section_number = None
                
                if section_match:
                    section_number = section_match.group(1)
                    text = section_match.group(2).strip()
                
                headings.append({
                    "level": level,
                    "text": text,
                    "line": i,
                    "number": section_number
                })
                
        return headings
        
    def validate_hierarchy(self, headings, required_sections=None):
        """
        Validate heading hierarchy and required sections.
        
        Args:
            headings (list): List of heading dictionaries
            required_sections (list, optional): Required section names
            
        Returns:
            dict: Validation results with any issues
        """
        issues = []
        
        # Check for proper heading level hierarchy
        for i in range(1, len(headings)):
            curr_level = headings[i]["level"]
            prev_level = headings[i-1]["level"]
            
            # Heading levels should not skip (e.g., H1 to H3)
            if curr_level > prev_level + 1:
                issues.append({
                    "type": "hierarchy_skip",
                    "message": f"Heading level skips from {prev_level} to {curr_level}",
                    "heading": headings[i]["text"],
                    "line": headings[i]["line"]
                })
                
        # Check for required sections if specified
        if required_sections:
            found_sections = set(h["text"].lower() for h in headings)
            missing = [s for s in required_sections if s.lower() not in found_sections]
            
            if missing:
                issues.append({
                    "type": "missing_sections",
                    "message": f"Required sections missing: {', '.join(missing)}",
                    "missing": missing
                })
                
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "heading_count": len(headings)
        }
        
    def update_document_headings(self, document_content, updated_headings, force_update=False):
        """
        Update document headings with new text/numbers.
        
        Args:
            document_content (str): Document content
            updated_headings (list): Headings with updated information
            force_update (bool): Whether to force update existing numbers
            
        Returns:
            str: Updated document content
        """
        lines = document_content.split("\n")
        
        # Process in reverse order to avoid position shifts
        for heading in sorted(updated_headings, key=lambda h: h["line"], reverse=True):
            line_idx = heading["line"]
            
            if line_idx >= len(lines):
                continue
                
            level = heading["level"]
            text = heading["text"]
            number = heading.get("number", "")
            
            # Construct the new heading line
            prefix = "#" * level
            
            if number and (force_update or not heading.get("original_number")):
                new_line = f"{prefix} {number} {text}"
            else:
                new_line = f"{prefix} {text}"
                
            lines[line_idx] = new_line
            
        return "\n".join(lines)
```

### Section Numberer

```python
class SectionNumberer:
    """Manages section numbers in document headings."""
    
    def apply_section_numbers(self, headings):
        """
        Apply hierarchical section numbers to headings.
        
        Args:
            headings (list): List of heading dictionaries
            
        Returns:
            list: Updated headings with section numbers
        """
        # Make a copy to avoid modifying the original
        numbered_headings = deepcopy(headings)
        
        # Current number components (for each level)
        current_numbers = [0] * 10  # Support up to 10 levels
        
        for i, heading in enumerate(numbered_headings):
            level = heading["level"]
            
            # Store original number if present
            if heading.get("number"):
                heading["original_number"] = heading["number"]
                
            # Increment the current level
            current_numbers[level - 1] += 1
            
            # Reset all deeper levels
            for j in range(level, len(current_numbers)):
                current_numbers[j] = 0
                
            # Create the section number string
            section_number = ".".join(str(n) for n in current_numbers[:level] if n > 0)
            
            # Update the heading
            heading["number"] = section_number
            
        return numbered_headings
        
    def is_numbered_heading(self, heading_text):
        """Check if heading already has a section number."""
        return bool(re.match(r'^\d+(?:\.\d+)*\s+', heading_text))
        
    def remove_section_numbers(self, document_content):
        """Remove all section numbers from headings."""
        lines = document_content.split("\n")
        
        for i, line in enumerate(lines):
            # Match markdown headings with section numbers
            heading_match = re.match(r'^(#{1,6})\s+(\d+(?:\.\d+)*)\s+(.+)$', line)
            
            if heading_match:
                prefix = heading_match.group(1)
                text = heading_match.group(3)
                lines[i] = f"{prefix} {text}"
                
        return "\n".join(lines)
```

### Structure Template Manager

```python
class StructureTemplateManager:
    """Manages document structure templates."""
    
    def __init__(self):
        """Initialize with built-in templates."""
        self.templates = {
            "academic_paper": {
                "sections": [
                    {"title": "Abstract", "level": 1, "required": True},
                    {"title": "Introduction", "level": 1, "required": True},
                    {"title": "Literature Review", "level": 1, "required": True},
                    {"title": "Methodology", "level": 1, "required": True},
                    {"title": "Results", "level": 1, "required": True},
                    {"title": "Discussion", "level": 1, "required": True},
                    {"title": "Conclusion", "level": 1, "required": True},
                    {"title": "References", "level": 1, "required": True}
                ],
                "front_matter": ["title", "authors", "date", "abstract"],
                "required_sections": ["Introduction", "Methodology", "Results", "Conclusion"]
            },
            "technical_report": {
                "sections": [
                    {"title": "Executive Summary", "level": 1, "required": True},
                    {"title": "Introduction", "level": 1, "required": True},
                    {"title": "Background", "level": 1, "required": True},
                    {"title": "Technical Approach", "level": 1, "required": True},
                    {"title": "Results and Analysis", "level": 1, "required": True},
                    {"title": "Implementation Details", "level": 1, "required": True},
                    {"title": "Conclusion and Recommendations", "level": 1, "required": True},
                    {"title": "References", "level": 1, "required": True},
                    {"title": "Appendices", "level": 1, "required": False}
                ],
                "front_matter": ["title", "authors", "date", "executive_summary"],
                "required_sections": ["Introduction", "Technical Approach", "Results and Analysis"]
            },
            "research_proposal": {
                "sections": [
                    {"title": "Abstract", "level": 1, "required": True},
                    {"title": "Problem Statement", "level": 1, "required": True},
                    {"title": "Research Objectives", "level": 1, "required": True},
                    {"title": "Literature Review", "level": 1, "required": True},
                    {"title": "Methodology", "level": 1, "required": True},
                    {"title": "Timeline", "level": 1, "required": True},
                    {"title": "Expected Outcomes", "level": 1, "required": True},
                    {"title": "References", "level": 1, "required": True}
                ],
                "front_matter": ["title", "authors", "date", "abstract"],
                "required_sections": ["Problem Statement", "Research Objectives", "Methodology"]
            }
        }
        
    def load_template(self, template_name):
        """
        Load a document structure template.
        
        Args:
            template_name (str): Name of template to load
            
        Returns:
            dict: Template configuration
        """
        if template_name in self.templates:
            return deepcopy(self.templates[template_name])
        else:
            # Fallback to academic_paper if template not found
            print(f"Template '{template_name}' not found, using 'academic_paper'")
            return deepcopy(self.templates["academic_paper"])
            
    def create_base_structure(self, template, title, research_questions=None):
        """
        Create a base document structure from template.
        
        Args:
            template (dict): Template configuration
            title (str): Document title
            research_questions (list, optional): Research questions
            
        Returns:
            dict: Document structure
        """
        structure = {
            "title": title,
            "sections": deepcopy(template.get("sections", [])),
            "research_questions": research_questions or []
        }
        
        # Add research questions to introduction if present
        if research_questions and any(s["title"] == "Introduction" for s in structure["sections"]):
            for i, section in enumerate(structure["sections"]):
                if section["title"] == "Introduction":
                    structure["sections"][i]["subsections"] = [
                        {"title": "Research Questions", "level": 2, "required": True}
                    ]
                    break
                    
        return structure
        
    def merge_custom_sections(self, base_structure, custom_sections):
        """
        Merge custom sections into base structure.
        
        Args:
            base_structure (dict): Base document structure
            custom_sections (list): Custom sections to include
            
        Returns:
            dict: Updated document structure
        """
        # Make a copy of the base structure
        merged = deepcopy(base_structure)
        
        # Keep track of section titles for replacement
        section_titles = {s["title"]: i for i, s in enumerate(merged["sections"])}
        
        for custom in custom_sections:
            title = custom.get("title")
            
            if title in section_titles:
                # Replace existing section
                idx = section_titles[title]
                merged["sections"][idx] = custom
            else:
                # Add new section
                merged["sections"].append(custom)
                
        return merged
        
    def generate_front_matter(self, template, metadata):
        """
        Generate document front matter.
        
        Args:
            template (dict): Template configuration
            metadata (dict): Document metadata
            
        Returns:
            str: Formatted front matter
        """
        front_matter = []
        
        # Title
        if "title" in metadata:
            front_matter.append(f"# {metadata['title']}")
            front_matter.append("")
            
        # Authors
        if "authors" in metadata:
            authors = metadata["authors"]
            if isinstance(authors, list):
                authors = ", ".join(authors)
            front_matter.append(f"**Authors:** {authors}")
            front_matter.append("")
            
        # Date
        if "date" in metadata:
            front_matter.append(f"**Date:** {metadata['date']}")
            front_matter.append("")
            
        # Abstract
        if "abstract" in metadata:
            front_matter.append("## Abstract")
            front_matter.append("")
            front_matter.append(metadata["abstract"])
            front_matter.append("")
            
        # Executive Summary
        if "executive_summary" in metadata:
            front_matter.append("## Executive Summary")
            front_matter.append("")
            front_matter.append(metadata["executive_summary"])
            front_matter.append("")
            
        return "\n".join(front_matter)
```

### Navigation Manager

```python
class NavigationManager:
    """Manages document navigation aids."""
    
    def add_navigation_links(self, document_content):
        """
        Add navigation links to document.
        
        Args:
            document_content (str): Document content
            
        Returns:
            str: Document with navigation links
        """
        headings = HeadingManager().extract_headings(document_content)
        lines = document_content.split("\n")
        
        # Process in reverse order to avoid position shifts
        for i in range(len(headings) - 1, -1, -1):
            heading = headings[i]
            line_idx = heading["line"]
            
            # Skip the title
            if i == 0 and heading["level"] == 1:
                continue
                
            # Add navigation after heading
            nav_links = []
            
            # Back to top link
            nav_links.append("[Back to Top](#table-of-contents)")
            
            # Previous section link
            if i > 0:
                prev_text = headings[i-1]["text"]
                prev_link = self._create_link_target(prev_text)
                nav_links.append(f"[Previous: {prev_text}](#{prev_link})")
                
            # Next section link
            if i < len(headings) - 1:
                next_text = headings[i+1]["text"]
                next_link = self._create_link_target(next_text)
                nav_links.append(f"[Next: {next_text}](#{next_link})")
                
            # Create navigation line
            nav_line = " | ".join(nav_links)
            
            # Insert after heading
            lines.insert(line_idx + 1, "")
            lines.insert(line_idx + 2, f"<div class='nav-links'>{nav_line}</div>")
            lines.insert(line_idx + 3, "")
            
        return "\n".join(lines)
        
    def _create_link_target(self, text):
        """Create a link target from heading text."""
        # Convert to lowercase, replace spaces with hyphens, remove special chars
        return re.sub(r'[^\w\- ]', '', text.lower().replace(' ', '-'))
```

## Document Structure Templates

The system comes with predefined document structure templates for different types of academic and research documents:

1. **Academic Paper Template**
   - Abstract
   - Introduction
   - Literature Review
   - Methodology
   - Results
   - Discussion
   - Conclusion
   - References

2. **Technical Report Template**
   - Executive Summary
   - Introduction
   - Background
   - Technical Approach
   - Results and Analysis
   - Implementation Details
   - Conclusion and Recommendations
   - References
   - Appendices

3. **Research Proposal Template**
   - Abstract
   - Problem Statement
   - Research Objectives
   - Literature Review
   - Methodology
   - Timeline
   - Expected Outcomes
   - References

## Integration with Content Generation Pipeline

The Document Structure Service integrates with the content generation pipeline at several key points:

1. **Planning Phase**:
   - Generate initial document structure from template
   - Set up section hierarchy and requirements

2. **Writing Phase**:
   - Apply structure to generated content
   - Ensure content follows the planned structure

3. **Enhancement Phase**:
   - Validate document structure
   - Generate table of contents

4. **Final Processing**:
   - Insert table of contents
   - Apply section numbering
   - Add navigation links
   - Generate front matter

## Structural Validation

The system validates document structure against the following criteria:

1. **Heading Hierarchy**: Ensures headings follow proper hierarchy (e.g., no H3 directly under H1)
2. **Required Sections**: Verifies that all required sections are present
3. **Section Order**: Checks that sections appear in the expected order
4. **Content Balance**: Validates that sections have appropriate content length
5. **Heading Format**: Ensures consistent heading formatting

## Special Features

1. **Automatic Section Numbering**: Hierarchical section numbers (1, 1.1, 1.1.1)
2. **Cross-References**: Support for internal document references
3. **Collapsible Sections**: Optional support for collapsible document sections
4. **Custom Templates**: Ability to define custom document structure templates
5. **Navigation Aids**: Back-to-top, previous/next section links
6. **Print Optimizations**: Special handling for print formatting
7. **Structure Visualization**: Ability to visualize document structure

## Future Extensions

1. **Interactive TOC**: Client-side interactive table of contents
2. **Structure Templates Library**: Expanded library of document templates
3. **Custom Structure Rules**: User-defined structural validation rules
4. **Smart Structure Suggestions**: AI-powered suggestions for document organization
5. **Structure Analytics**: Metrics on document structure and readability