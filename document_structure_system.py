"""
Document Structure System

This module implements a comprehensive document structure management system that integrates
with the enhanced content generation pipeline. It provides capabilities for:
1. Managing document hierarchical structure and organization
2. Automatic table of contents generation
3. Heading hierarchy enforcement and consistency checks
4. Document sectioning and logical flow management
5. Cross-referencing capabilities for sections, figures, and tables
6. Integration with the Pipeline and ContextManager

The system ensures proper document structure with consistent heading levels, automatically
generates tables of contents, tracks section numbers, and enforces document structure
templates appropriate for academic and research papers.
"""

import re
import uuid
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Set, Tuple, Union
from dataclasses import dataclass, field
from copy import deepcopy
import logging

# -----------------------------------------------------------------------------
# Base Classes
# -----------------------------------------------------------------------------

class ContextManager:
    """Simplified ContextManager for document structure system."""
    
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
# Data Structures
# -----------------------------------------------------------------------------

@dataclass
class Heading:
    """Represents a document heading with hierarchy information."""
    level: int
    text: str
    line: int = 0
    number: Optional[str] = None
    original_number: Optional[str] = None
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    children: List['Heading'] = field(default_factory=list)


@dataclass
class DocumentSection:
    """Represents a section in the document structure."""
    title: str
    level: int
    content: Optional[str] = None
    required: bool = False
    section_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    subsections: List['DocumentSection'] = field(default_factory=list)
    
    def add_subsection(self, subsection: 'DocumentSection') -> None:
        """Add a subsection to this section."""
        self.subsections.append(subsection)
    
    def get_nested_structure(self) -> Dict[str, Any]:
        """Get a nested dictionary representation of the section structure."""
        try:
            # Ensure title is a string
            title = str(self.title) if self.title else "Untitled Section"
            
            result = {
                "title": title,
                "level": int(self.level),
                "required": bool(self.required),
                "id": str(self.section_id)
            }
            
            # Convert subsections
            if self.subsections:
                subsections = []
                for subsection in self.subsections:
                    try:
                        subsection_dict = subsection.get_nested_structure()
                        subsections.append(subsection_dict)
                    except Exception as e:
                        logging.error(f"Error converting subsection to dict: {str(e)}")
                        # Add minimal subsection dict if conversion fails
                        subsections.append({
                            "title": "Untitled Subsection",
                            "level": self.level + 1,
                            "required": False
                        })
                result["subsections"] = subsections
            
            return result
            
        except Exception as e:
            logging.error(f"Error in get_nested_structure: {str(e)}")
            # Return minimal valid structure
            return {
                "title": "Untitled Section",
                "level": 1,
                "required": False,
                "id": str(uuid.uuid4())
            }


@dataclass
class DocumentStructure:
    """Represents the full structure of a document."""
    title: str
    sections: List[DocumentSection]
    research_questions: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_section(self, section: DocumentSection) -> None:
        """Add a top-level section to the document."""
        self.sections.append(section)
    
    def find_section_by_title(self, title: str) -> Optional[DocumentSection]:
        """Find a section by its title (case insensitive)."""
        
        def search_sections(sections: List[DocumentSection], title: str) -> Optional[DocumentSection]:
            for section in sections:
                if section.title.lower() == title.lower():
                    return section
                
                # Search subsections
                if section.subsections:
                    subsection_match = search_sections(section.subsections, title)
                    if subsection_match:
                        return subsection_match
            
            return None
        
        return search_sections(self.sections, title)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert document structure to a dictionary representation."""
        # Ensure title is a string
        title = str(self.title) if self.title else "Untitled Document"
        
        # Convert sections to list of dicts
        sections = []
        for section in self.sections:
            try:
                section_dict = section.get_nested_structure()
                # Ensure section title is a string
                section_dict["title"] = str(section_dict["title"])
                sections.append(section_dict)
            except Exception as e:
                logging.error(f"Error converting section to dict: {str(e)}")
                # Add minimal section dict if conversion fails
                sections.append({
                    "title": "Untitled Section",
                    "level": 1,
                    "required": False
                })
        
        return {
            "title": title,
            "sections": sections,
            "research_questions": self.research_questions,
            "metadata": self.metadata
        }


@dataclass
class CrossReference:
    """Represents a cross-reference to a section, figure, or table."""
    ref_type: str  # "section", "figure", "table"
    ref_id: str
    title: str
    number: Optional[str] = None
    
    def to_markdown(self) -> str:
        """Generate markdown for the cross-reference."""
        if self.number:
            return f"[{self.ref_type.capitalize()} {self.number}: {self.title}](#{self.ref_id})"
        else:
            return f"[{self.title}](#{self.ref_id})"


# -----------------------------------------------------------------------------
# Core Components
# -----------------------------------------------------------------------------

class TOCGenerator:
    """Generates table of contents from document headings."""
    
    def generate(self, headings: List[Heading], max_depth: int = 3, include_numbers: bool = True) -> str:
        """
        Generate table of contents from headings list.
        
        Args:
            headings: List of heading objects
            max_depth: Maximum heading level to include
            include_numbers: Whether to include section numbers
            
        Returns:
            Formatted table of contents
        """
        toc_lines = ["# Table of Contents", ""]
        
        for heading in headings:
            level = heading.level
            
            # Skip headings deeper than max_depth
            if level > max_depth:
                continue
                
            # Create indent based on level
            indent = "    " * (level - 1)
            
            # Format the entry
            title = heading.text
            section_number = heading.number if include_numbers and heading.number else ""
            
            if section_number:
                section_number += " "
                
            # Create link target
            link_target = self._create_link_target(title)
            
            toc_lines.append(f"{indent}- [{section_number}{title}](#{link_target})")
            
        return "\n".join(toc_lines)
        
    def insert_at_position(self, document_content: str, toc: str) -> str:
        """
        Insert TOC at an appropriate position in the document.
        
        Args:
            document_content: Document content
            toc: Table of contents to insert
            
        Returns:
            Document with inserted TOC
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
            
    def _create_link_target(self, text: str) -> str:
        """Create a link target from heading text."""
        # Convert to lowercase, replace spaces with hyphens, remove special chars
        return re.sub(r'[^\w\- ]', '', text.lower().replace(' ', '-'))


class HeadingManager:
    """Manages document headings and hierarchy."""
    
    def extract_headings(self, document_content: str) -> List[Heading]:
        """
        Extract all headings from document content.
        
        Args:
            document_content: Document content
            
        Returns:
            List of heading objects with level, text, position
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
                
                headings.append(Heading(
                    level=level,
                    text=text,
                    line=i,
                    number=section_number
                ))
                
        return headings
        
    def validate_hierarchy(self, headings: List[Heading], required_sections: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Validate heading hierarchy and required sections.
        
        Args:
            headings: List of heading objects
            required_sections: Required section names
            
        Returns:
            Validation results with any issues
        """
        issues = []
        
        # Check for proper heading level hierarchy
        for i in range(1, len(headings)):
            curr_level = headings[i].level
            prev_level = headings[i-1].level
            
            # Heading levels should not skip (e.g., H1 to H3)
            if curr_level > prev_level + 1:
                issues.append({
                    "type": "hierarchy_skip",
                    "message": f"Heading level skips from {prev_level} to {curr_level}",
                    "heading": headings[i].text,
                    "line": headings[i].line
                })
                
        # Check for required sections if specified
        if required_sections:
            found_sections = set(h.text.lower() for h in headings)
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
        
    def update_document_headings(self, document_content: str, updated_headings: List[Heading], force_update: bool = False) -> str:
        """
        Update document headings with new text/numbers.
        
        Args:
            document_content: Document content
            updated_headings: Headings with updated information
            force_update: Whether to force update existing numbers
            
        Returns:
            Updated document content
        """
        lines = document_content.split("\n")
        
        # Process in reverse order to avoid position shifts
        for heading in sorted(updated_headings, key=lambda h: h.line, reverse=True):
            line_idx = heading.line
            
            if line_idx >= len(lines):
                continue
                
            level = heading.level
            text = heading.text
            number = heading.number
            
            # Construct the new heading line
            prefix = "#" * level
            
            if number and (force_update or not heading.original_number):
                new_line = f"{prefix} {number} {text}"
            else:
                new_line = f"{prefix} {text}"
                
            lines[line_idx] = new_line
            
        return "\n".join(lines)

    def build_heading_hierarchy(self, headings: List[Heading]) -> List[Heading]:
        """
        Build a hierarchical structure of headings.
        
        Args:
            headings: Flat list of headings
            
        Returns:
            List of top-level headings with children
        """
        if not headings:
            return []
            
        # Sort headings by line number to ensure correct order
        sorted_headings = sorted(headings, key=lambda h: h.line)
        
        # Create a copy of each heading without children
        heading_copies = []
        for h in sorted_headings:
            new_heading = Heading(
                level=h.level,
                text=h.text,
                line=h.line,
                number=h.number,
                original_number=h.original_number,
                id=h.id,
                children=[]
            )
            heading_copies.append(new_heading)
            
        # Build hierarchy
        root_headings = []
        stack = []  # Stack to track parent headings
        
        for heading in heading_copies:
            # Pop items from stack until we find a parent or stack is empty
            while stack and stack[-1].level >= heading.level:
                stack.pop()
                
            if stack:
                # Add current heading as child to the top of stack
                stack[-1].children.append(heading)
            else:
                # This is a top-level heading
                root_headings.append(heading)
                
            # Push current heading to stack
            stack.append(heading)
            
        return root_headings


class SectionNumberer:
    """Manages section numbers in document headings."""
    
    def apply_section_numbers(self, headings: List[Heading]) -> List[Heading]:
        """
        Apply hierarchical section numbers to headings.
        
        Args:
            headings: List of heading objects
            
        Returns:
            Updated headings with section numbers
        """
        # Make a copy to avoid modifying the original
        numbered_headings = deepcopy(headings)
        
        # Current number components (for each level)
        current_numbers = [0] * 10  # Support up to 10 levels
        
        for i, heading in enumerate(numbered_headings):
            level = heading.level
            
            # Store original number if present
            if heading.number:
                heading.original_number = heading.number
                
            # Increment the current level
            current_numbers[level - 1] += 1
            
            # Reset all deeper levels
            for j in range(level, len(current_numbers)):
                current_numbers[j] = 0
                
            # Create the section number string
            section_number = ".".join(str(n) for n in current_numbers[:level] if n > 0)
            
            # Update the heading
            heading.number = section_number
            
        return numbered_headings
        
    def is_numbered_heading(self, heading_text: str) -> bool:
        """
        Check if heading already has a section number.
        
        Args:
            heading_text: Text of the heading
            
        Returns:
            True if heading has a section number
        """
        return bool(re.match(r'^\d+(?:\.\d+)*\s+', heading_text))
        
    def remove_section_numbers(self, document_content: str) -> str:
        """
        Remove all section numbers from headings.
        
        Args:
            document_content: Document content
            
        Returns:
            Document content with section numbers removed
        """
        lines = document_content.split("\n")
        
        for i, line in enumerate(lines):
            # Match markdown headings with section numbers
            heading_match = re.match(r'^(#{1,6})\s+(\d+(?:\.\d+)*)\s+(.+)$', line)
            
            if heading_match:
                prefix = heading_match.group(1)
                text = heading_match.group(3)
                lines[i] = f"{prefix} {text}"
                
        return "\n".join(lines)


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
        
    def load_template(self, template_name: str) -> Dict[str, Any]:
        """
        Load a document structure template.
        
        Args:
            template_name: Name of template to load
            
        Returns:
            Template configuration
        """
        if template_name in self.templates:
            return deepcopy(self.templates[template_name])
        else:
            # Fallback to academic_paper if template not found
            logging.warning(f"Template '{template_name}' not found, using 'academic_paper'")
            return deepcopy(self.templates["academic_paper"])
            
    def create_base_structure(self, template: Dict[str, Any], title: str, research_questions: Optional[List[str]] = None) -> DocumentStructure:
        """
        Create a base document structure from template.
        
        Args:
            template: Template configuration
            title: Document title
            research_questions: Research questions
            
        Returns:
            Document structure
        """
        # Create sections from template
        sections = []
        for section_config in template.get("sections", []):
            section = DocumentSection(
                title=section_config["title"],
                level=section_config["level"],
                required=section_config.get("required", False)
            )
            sections.append(section)
            
        # Create document structure
        structure = DocumentStructure(
            title=title,
            sections=sections,
            research_questions=research_questions or []
        )
        
        # Add research questions to introduction if present
        if research_questions and any(s.title == "Introduction" for s in sections):
            for section in sections:
                if section.title == "Introduction":
                    research_section = DocumentSection(
                        title="Research Questions",
                        level=section.level + 1,
                        required=True
                    )
                    section.add_subsection(research_section)
                    break
        
        return structure
            
    def merge_custom_sections(self, base_structure: DocumentStructure, custom_sections: List[Dict[str, Any]]) -> DocumentStructure:
        """
        Merge custom sections into base structure.
        
        Args:
            base_structure: Base document structure
            custom_sections: Custom sections to include
            
        Returns:
            Updated document structure
        """
        # Make a deep copy to avoid modifying the original
        merged = deepcopy(base_structure)
        
        # Keep track of section titles for replacement
        section_titles = {s.title: i for i, s in enumerate(merged.sections)}
        
        for custom in custom_sections:
            title = custom.get("title")
            
            if not title:
                continue
                
            # Create a new section from custom config
            new_section = DocumentSection(
                title=title,
                level=custom.get("level", 1),
                required=custom.get("required", False)
            )
            
            # Add subsections if present
            if "subsections" in custom:
                for subsection in custom["subsections"]:
                    sub = DocumentSection(
                        title=subsection.get("title", "Untitled"),
                        level=new_section.level + 1,
                        required=subsection.get("required", False)
                    )
                    new_section.add_subsection(sub)
            
            if title in section_titles:
                # Replace existing section
                idx = section_titles[title]
                merged.sections[idx] = new_section
            else:
                # Add new section
                merged.sections.append(new_section)
                section_titles[title] = len(merged.sections) - 1
                
        return merged
        
    def generate_front_matter(self, template: Dict[str, Any], metadata: Dict[str, Any]) -> str:
        """
        Generate document front matter.
        
        Args:
            template: Template configuration
            metadata: Document metadata
            
        Returns:
            Formatted front matter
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


class NavigationManager:
    """Manages document navigation aids."""
    
    def add_navigation_links(self, document_content: str) -> str:
        """
        Add navigation links to document.
        
        Args:
            document_content: Document content
            
        Returns:
            Document with navigation links
        """
        heading_manager = HeadingManager()
        headings = heading_manager.extract_headings(document_content)
        lines = document_content.split("\n")
        
        # Process in reverse order to avoid position shifts
        for i in range(len(headings) - 1, -1, -1):
            heading = headings[i]
            line_idx = heading.line
            
            # Skip the title
            if i == 0 and heading.level == 1:
                continue
                
            # Add navigation after heading
            nav_links = []
            
            # Back to top link
            nav_links.append("[Back to Top](#table-of-contents)")
            
            # Previous section link
            if i > 0:
                prev_text = headings[i-1].text
                prev_link = self._create_link_target(prev_text)
                nav_links.append(f"[Previous: {prev_text}](#{prev_link})")
                
            # Next section link
            if i < len(headings) - 1:
                next_text = headings[i+1].text
                next_link = self._create_link_target(next_text)
                nav_links.append(f"[Next: {next_text}](#{next_link})")
                
            # Create navigation line
            nav_line = " | ".join(nav_links)
            
            # Insert after heading
            lines.insert(line_idx + 1, "")
            lines.insert(line_idx + 2, f"<div class='nav-links'>{nav_line}</div>")
            lines.insert(line_idx + 3, "")
            
        return "\n".join(lines)
        
    def _create_link_target(self, text: str) -> str:
        """Create a link target from heading text."""
        # Convert to lowercase, replace spaces with hyphens, remove special chars
        return re.sub(r'[^\w\- ]', '', text.lower().replace(' ', '-'))


class CrossReferenceManager:
    """Manages cross-references within the document."""
    
    def __init__(self):
        """Initialize cross-reference manager."""
        self.references = {}  # Dict of ref_id -> CrossReference
        
    def register_reference(self, ref_type: str, ref_id: str, title: str, number: Optional[str] = None) -> CrossReference:
        """
        Register a new cross-reference.
        
        Args:
            ref_type: Type of reference (section, figure, table)
            ref_id: Unique ID for the reference
            title: Title or caption of the referenced item
            number: Optional number for the reference
            
        Returns:
            Created CrossReference object
        """
        ref = CrossReference(ref_type=ref_type, ref_id=ref_id, title=title, number=number)
        self.references[ref_id] = ref
        return ref
        
    def get_reference(self, ref_id: str) -> Optional[CrossReference]:
        """
        Get a reference by ID.
        
        Args:
            ref_id: ID of the reference
            
        Returns:
            CrossReference if found, None otherwise
        """
        return self.references.get(ref_id)
        
    def update_reference_numbers(self, ref_type: str, number_map: Dict[str, str]) -> None:
        """
        Update numbers for a set of references.
        
        Args:
            ref_type: Type of references to update
            number_map: Mapping of ref_id to new number
        """
        for ref_id, number in number_map.items():
            if ref_id in self.references and self.references[ref_id].ref_type == ref_type:
                self.references[ref_id].number = number
                
    def process_cross_references(self, document_content: str) -> str:
        """
        Process cross-reference placeholders in document content.
        
        Args:
            document_content: Document content with placeholders
            
        Returns:
            Document with resolved cross-references
        """
        # Replace cross-reference placeholders
        # Format: {{ref:type:id}}
        pattern = r'\{\{ref:(section|figure|table):([^}]+)\}\}'
        
        def replace_reference(match):
            ref_type = match.group(1)
            ref_id = match.group(2)
            
            ref = self.get_reference(ref_id)
            if ref:
                return ref.to_markdown()
            else:
                return f"[Unknown {ref_type} reference]"
                
        return re.sub(pattern, replace_reference, document_content)


# -----------------------------------------------------------------------------
# Main Document Structure Service
# -----------------------------------------------------------------------------

class DocumentStructureService(Service):
    """Main service for managing document structure and table of contents."""
    
    def __init__(self, structure_template: str = "academic_paper", service_id: str = None, 
                 name: str = None, description: str = None):
        """
        Initialize document structure service with specified template.
        
        Args:
            structure_template: Template name for document structure
            service_id: Optional service ID
            name: Optional service name
            description: Optional service description
        """
        super().__init__(service_id, name, description)
        self.structure_template = structure_template
        self.toc_generator = TOCGenerator()
        self.heading_manager = HeadingManager()
        self.section_numberer = SectionNumberer()
        self.template_manager = StructureTemplateManager()
        self.navigation_manager = NavigationManager()
        self.cross_reference_manager = CrossReferenceManager()
        self.template = self.template_manager.load_template(structure_template)
        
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
        
        # Set template from config if available
        if "structure_template" in doc_config:
            self.structure_template = doc_config["structure_template"]
            self.template = self.template_manager.load_template(self.structure_template)
        
        # Initialize document structure storage in context
        if "document_structure" not in context_manager.context:
            context_manager.update("document_structure", {
                "template": self.structure_template,
                "structure": None,
                "toc": None,
                "headings": [],
                "cross_references": {}
            })
        
        return super().initialize(context_manager)
        
    def generate_structure(self, title: str, research_questions: Optional[List[str]] = None, 
                         sections: Optional[List[Dict[str, Any]]] = None) -> DocumentStructure:
        """
        Generate a document structure based on template.
        
        Args:
            title: Document title
            research_questions: Research questions
            sections: Custom sections to include
            
        Returns:
            Complete document structure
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
            
        return structure
        
    def generate_toc(self, document_content: str, max_depth: int = 3, include_numbers: bool = True) -> str:
        """
        Generate table of contents from document content.
        
        Args:
            document_content: Document content with headings
            max_depth: Maximum heading depth to include
            include_numbers: Whether to include section numbers
            
        Returns:
            Formatted table of contents
        """
        headings = self.heading_manager.extract_headings(document_content)
        return self.toc_generator.generate(
            headings, max_depth, include_numbers
        )
        
    def validate_structure(self, document_content: str) -> Dict[str, Any]:
        """
        Validate document structure against template requirements.
        
        Args:
            document_content: Document content to validate
            
        Returns:
            Validation results with any issues
        """
        headings = self.heading_manager.extract_headings(document_content)
        return self.heading_manager.validate_hierarchy(
            headings, self.template.get("required_sections", [])
        )
        
    def insert_toc(self, document_content: str, toc: Optional[str] = None, placeholder: str = "[TOC]") -> str:
        """
        Insert table of contents into document at placeholder.
        
        Args:
            document_content: Document content
            toc: Pre-generated TOC, or generate if None
            placeholder: Placeholder text to replace with TOC
            
        Returns:
            Document with inserted TOC
        """
        if toc is None:
            toc = self.generate_toc(document_content)
            
        if placeholder in document_content:
            return document_content.replace(placeholder, toc)
        else:
            # Find a suitable position after title, before first section
            return self.toc_generator.insert_at_position(document_content, toc)
            
    def update_section_numbers(self, document_content: str, force_update: bool = False) -> str:
        """
        Update section numbers throughout document.
        
        Args:
            document_content: Document content
            force_update: Whether to force update existing numbers
            
        Returns:
            Document with updated section numbers
        """
        headings = self.heading_manager.extract_headings(document_content)
        numbered_headings = self.section_numberer.apply_section_numbers(headings)
        return self.heading_manager.update_document_headings(
            document_content, numbered_headings, force_update
        )
        
    def generate_front_matter(self, metadata: Dict[str, Any]) -> str:
        """
        Generate document front matter (title page, abstract, etc.).
        
        Args:
            metadata: Document metadata
            
        Returns:
            Formatted front matter
        """
        return self.template_manager.generate_front_matter(
            self.template, metadata
        )
        
    def add_navigation_aids(self, document_content: str) -> str:
        """
        Add navigation links to document (prev/next section, back to top).
        
        Args:
            document_content: Document content
            
        Returns:
            Document with navigation links
        """
        return self.navigation_manager.add_navigation_links(document_content)
        
    def register_cross_reference(self, ref_type: str, ref_id: str, title: str, number: Optional[str] = None) -> CrossReference:
        """
        Register a cross-reference for later use.
        
        Args:
            ref_type: Type of reference (section, figure, table)
            ref_id: Unique ID for the reference
            title: Title or caption of the referenced item
            number: Optional number for the reference
            
        Returns:
            Created CrossReference object
        """
        return self.cross_reference_manager.register_reference(ref_type, ref_id, title, number)
        
    def process_cross_references(self, document_content: str) -> str:
        """
        Process cross-reference placeholders in document content.
        
        Args:
            document_content: Document content with placeholders
            
        Returns:
            Document with resolved cross-references
        """
        return self.cross_reference_manager.process_cross_references(document_content)
        
    def extract_document_structure(self, document_content: str) -> DocumentStructure:
        """
        Extract document structure from content.
        
        Args:
            document_content: Document content
            
        Returns:
            Extracted document structure
        """
        headings = self.heading_manager.extract_headings(document_content)
        if not headings:
            return DocumentStructure(title="Untitled Document", sections=[])
            
        # Extract title from first heading
        title = headings[0].text if headings[0].level == 1 else "Untitled Document"
        
        # Build hierarchical structure
        hierarchy = self.heading_manager.build_heading_hierarchy(headings)
        
        # Convert hierarchy to DocumentSection objects
        sections = []
        for heading in hierarchy:
            if heading.level == 1 and heading.text != title:
                section = self._convert_heading_to_section(heading)
                sections.append(section)
                
        return DocumentStructure(title=title, sections=sections)
        
    def _convert_heading_to_section(self, heading: Heading) -> DocumentSection:
        """Convert a heading to a document section."""
        section = DocumentSection(
            title=heading.text,
            level=heading.level,
            required=False
        )
        
        # Convert children
        for child in heading.children:
            subsection = self._convert_heading_to_section(child)
            section.add_subsection(subsection)
            
        return section
        
    def optimize_structure(self, document_content: str) -> Dict[str, Any]:
        """
        Analyze and optimize document structure.
        
        Args:
            document_content: Document content
            
        Returns:
            Optimization results and suggestions
        """
        headings = self.heading_manager.extract_headings(document_content)
        sections = {}
        section_depth = {}
        section_lengths = {}
        
        # Extract content between headings
        lines = document_content.split("\n")
        for i in range(len(headings)):
            start = headings[i].line + 1
            end = headings[i+1].line if i < len(headings) - 1 else len(lines)
            section_content = "\n".join(lines[start:end])
            sections[headings[i].text] = section_content
            
            # Calculate section depth (max heading level)
            depth = 1
            for j in range(i+1, len(headings)):
                if j == len(headings) - 1 or headings[j+1].level <= headings[i].level:
                    depth = max(depth, headings[j].level - headings[i].level + 1)
                    break
            section_depth[headings[i].text] = depth
            
            # Calculate section length in words
            section_lengths[headings[i].text] = len(section_content.split())
            
        # Analyze structure
        avg_length = sum(section_lengths.values()) / len(section_lengths) if section_lengths else 0
        suggestions = []
        
        # Check for sections that are too short or too long
        for section, length in section_lengths.items():
            if length < avg_length * 0.5 and length < 100:
                suggestions.append({
                    "type": "short_section",
                    "section": section,
                    "message": f"Section '{section}' is very short ({length} words). Consider expanding it or merging with another section."
                })
            elif length > avg_length * 2 and length > 500:
                suggestions.append({
                    "type": "long_section",
                    "section": section,
                    "message": f"Section '{section}' is very long ({length} words). Consider breaking it into smaller sections."
                })
                
        # Check for shallow sections
        for section, depth in section_depth.items():
            if depth == 1 and section_lengths.get(section, 0) > 300:
                suggestions.append({
                    "type": "shallow_section",
                    "section": section,
                    "message": f"Section '{section}' is long but has no subsections. Consider adding subsections for better organization."
                })
                
        return {
            "structure": {
                "section_count": len(sections),
                "heading_count": len(headings),
                "max_depth": max(h.level for h in headings) if headings else 0
            },
            "section_lengths": section_lengths,
            "section_depth": section_depth,
            "suggestions": suggestions
        }


# -----------------------------------------------------------------------------
# Pipeline Integration
# -----------------------------------------------------------------------------

def integrate_with_pipeline(pipeline, context_manager: ContextManager) -> None:
    """
    Integrate document structure system with the content generation pipeline.
    
    Args:
        pipeline: Pipeline instance
        context_manager: ContextManager instance
    """
    # Create document structure service
    document_service = DocumentStructureService()
    
    # Initialize with context
    document_service.initialize(context_manager)
    
    # Register callbacks for relevant pipeline phases
    
    def planning_callback(phase, progress, data):
        """Callback for planning phase to generate initial structure."""
        if phase == "planning" and progress >= 0.7:
            # Get topic information from context
            topic = context_manager.get("topic", {})
            title = topic.get("title", "Untitled Document")
            research_questions = topic.get("research_questions", [])
            
            # Generate document structure
            structure = document_service.generate_structure(title, research_questions)
            
            # Store in context
            doc_structure = context_manager.get("document_structure", {})
            doc_structure["structure"] = structure.to_dict()
            context_manager.update("document_structure", doc_structure)
    
    def writing_callback(phase, progress, data):
        """Callback for writing phase to enforce document structure."""
        if phase == "writing" and progress >= 0.2:
            # Get current section
            current_section = data.get("current_section", "")
            
            # Get document structure
            doc_structure = context_manager.get("document_structure", {})
            structure = doc_structure.get("structure", {})
            
            # Check if section is in structure
            if current_section and "sections" in structure:
                section_titles = [s.get("title") for s in structure.get("sections", [])]
                if current_section not in section_titles:
                    logging.warning(f"Writing section '{current_section}' not found in document structure")
    
    def enhancement_callback(phase, progress, data):
        """Callback for enhancement phase to add document structure features."""
        if phase == "enhancement" and progress >= 0.5:
            # Get current document
            document_content = context_manager.get("document_content", "")
            
            if document_content:
                # Update section numbers
                numbered_content = document_service.update_section_numbers(document_content)
                
                # Generate and insert TOC
                toc = document_service.generate_toc(numbered_content)
                content_with_toc = document_service.insert_toc(numbered_content, toc)
                
                # Process cross-references
                final_content = document_service.process_cross_references(content_with_toc)
                
                # Update document in context
                context_manager.update("document_content", final_content)
                
                # Store TOC in context
                doc_structure = context_manager.get("document_structure", {})
                doc_structure["toc"] = toc
                context_manager.update("document_structure", doc_structure)
    
    def validation_callback(phase, progress, data):
        """Callback for validation phase to validate document structure."""
        if phase == "validation" and progress >= 0.3:
            # Get current document
            document_content = context_manager.get("document_content", "")
            
            if document_content:
                # Validate structure
                validation = document_service.validate_structure(document_content)
                
                # Optimize structure
                optimization = document_service.optimize_structure(document_content)
                
                # Store validation results in context
                doc_structure = context_manager.get("document_structure", {})
                doc_structure["validation"] = validation
                doc_structure["optimization"] = optimization
                context_manager.update("document_structure", doc_structure)
                
                # Update data with structure validation status
                data["structure_valid"] = validation.get("valid", False)
                data["structure_issues"] = validation.get("issues", [])
                data["structure_suggestions"] = optimization.get("suggestions", [])
    
    # Register callbacks with pipeline
    pipeline.add_callback("planning", planning_callback)
    pipeline.add_callback("writing", writing_callback) 
    pipeline.add_callback("enhancement", enhancement_callback)
    pipeline.add_callback("validation", validation_callback)