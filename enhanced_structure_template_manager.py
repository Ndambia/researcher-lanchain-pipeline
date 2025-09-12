"""
Enhanced Structure Template Manager

This module extends the StructureTemplateManager to include a comprehensive report template
that contains all required sections in the proper order:
- Title page
- Table of contents
- Executive summary
- Introduction
- Content sections
- Conclusion
- References

The implementation builds upon the existing architecture while ensuring backward compatibility.
"""

from typing import Dict, Any, List, Optional
from copy import deepcopy
from document_structure_system import StructureTemplateManager, DocumentStructure, DocumentSection


class EnhancedStructureTemplateManager(StructureTemplateManager):
    """
    Enhanced template manager with comprehensive report structures and improved section organization.
    """
    
    def __init__(self):
        """Initialize the enhanced structure template manager with additional templates."""
        super().__init__()
        
        # Add new comprehensive report template
        self.templates["comprehensive_report"] = {
            "sections": [
                {"title": "Executive Summary", "level": 1, "required": True},
                {"title": "Introduction", "level": 1, "required": True, "subsections": [
                    {"title": "Background", "level": 2, "required": False},
                    {"title": "Purpose and Scope", "level": 2, "required": True},
                    {"title": "Research Questions", "level": 2, "required": False}
                ]},
                {"title": "Literature Review", "level": 1, "required": True},
                {"title": "Methodology", "level": 1, "required": True, "subsections": [
                    {"title": "Research Design", "level": 2, "required": True},
                    {"title": "Data Collection", "level": 2, "required": True},
                    {"title": "Data Analysis", "level": 2, "required": True}
                ]},
                {"title": "Results", "level": 1, "required": True},
                {"title": "Discussion", "level": 1, "required": True, "subsections": [
                    {"title": "Interpretation of Findings", "level": 2, "required": True},
                    {"title": "Limitations", "level": 2, "required": True},
                    {"title": "Implications", "level": 2, "required": True}
                ]},
                {"title": "Conclusion", "level": 1, "required": True, "subsections": [
                    {"title": "Summary of Findings", "level": 2, "required": True},
                    {"title": "Recommendations", "level": 2, "required": True},
                    {"title": "Future Research", "level": 2, "required": False}
                ]},
                {"title": "References", "level": 1, "required": True},
                {"title": "Appendices", "level": 1, "required": False}
            ],
            "front_matter": ["title", "authors", "date", "institution", "executive_summary"],
            "required_sections": ["Introduction", "Methodology", "Results", "Discussion", "Conclusion", "References"]
        }
        
        # Add technical report template
        self.templates["technical_report"] = {
            "sections": [
                {"title": "Executive Summary", "level": 1, "required": True},
                {"title": "Introduction", "level": 1, "required": True, "subsections": [
                    {"title": "Problem Statement", "level": 2, "required": True},
                    {"title": "Objectives", "level": 2, "required": True},
                    {"title": "Scope", "level": 2, "required": True}
                ]},
                {"title": "Technical Background", "level": 1, "required": True},
                {"title": "System Architecture", "level": 1, "required": True, "subsections": [
                    {"title": "Overview", "level": 2, "required": True},
                    {"title": "Components", "level": 2, "required": True},
                    {"title": "Interfaces", "level": 2, "required": True}
                ]},
                {"title": "Methodology", "level": 1, "required": True},
                {"title": "Implementation Details", "level": 1, "required": True},
                {"title": "Testing and Validation", "level": 1, "required": True, "subsections": [
                    {"title": "Test Plan", "level": 2, "required": True},
                    {"title": "Test Results", "level": 2, "required": True},
                    {"title": "Performance Metrics", "level": 2, "required": True}
                ]},
                {"title": "Results and Discussion", "level": 1, "required": True},
                {"title": "Conclusion and Recommendations", "level": 1, "required": True},
                {"title": "References", "level": 1, "required": True},
                {"title": "Appendices", "level": 1, "required": False, "subsections": [
                    {"title": "Technical Specifications", "level": 2, "required": False},
                    {"title": "Source Code", "level": 2, "required": False},
                    {"title": "Data Tables", "level": 2, "required": False}
                ]}
            ],
            "front_matter": ["title", "authors", "date", "institution", "executive_summary"],
            "required_sections": ["Introduction", "System Architecture", "Methodology", "Results and Discussion", "Conclusion and Recommendations"]
        }
        
        # Add thesis template
        self.templates["thesis"] = {
            "sections": [
                {"title": "Abstract", "level": 1, "required": True},
                {"title": "Acknowledgments", "level": 1, "required": False},
                {"title": "Introduction", "level": 1, "required": True, "subsections": [
                    {"title": "Background", "level": 2, "required": True},
                    {"title": "Research Problem", "level": 2, "required": True},
                    {"title": "Research Questions", "level": 2, "required": True},
                    {"title": "Significance", "level": 2, "required": True},
                    {"title": "Structure of the Thesis", "level": 2, "required": True}
                ]},
                {"title": "Literature Review", "level": 1, "required": True},
                {"title": "Theoretical Framework", "level": 1, "required": True},
                {"title": "Methodology", "level": 1, "required": True, "subsections": [
                    {"title": "Research Design", "level": 2, "required": True},
                    {"title": "Data Collection", "level": 2, "required": True},
                    {"title": "Data Analysis", "level": 2, "required": True},
                    {"title": "Ethical Considerations", "level": 2, "required": True}
                ]},
                {"title": "Results", "level": 1, "required": True},
                {"title": "Discussion", "level": 1, "required": True, "subsections": [
                    {"title": "Interpretation of Findings", "level": 2, "required": True},
                    {"title": "Relation to Previous Research", "level": 2, "required": True},
                    {"title": "Theoretical Implications", "level": 2, "required": True},
                    {"title": "Practical Implications", "level": 2, "required": True},
                    {"title": "Limitations", "level": 2, "required": True}
                ]},
                {"title": "Conclusion", "level": 1, "required": True, "subsections": [
                    {"title": "Summary of Findings", "level": 2, "required": True},
                    {"title": "Contribution to Knowledge", "level": 2, "required": True},
                    {"title": "Recommendations", "level": 2, "required": True},
                    {"title": "Future Research", "level": 2, "required": True}
                ]},
                {"title": "References", "level": 1, "required": True},
                {"title": "Appendices", "level": 1, "required": False}
            ],
            "front_matter": ["title", "authors", "date", "institution", "degree", "department", "abstract"],
            "required_sections": ["Abstract", "Introduction", "Literature Review", "Methodology", "Results", "Discussion", "Conclusion", "References"]
        }
    
    def create_base_structure(self, template: Dict[str, Any], title: str, research_questions: Optional[List[str]] = None) -> DocumentStructure:
        """
        Create a base document structure from template with enhanced support for document elements.
        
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
            
            # Add subsections if defined
            if "subsections" in section_config:
                for subsection_config in section_config["subsections"]:
                    subsection = DocumentSection(
                        title=subsection_config["title"],
                        level=subsection_config["level"],
                        required=subsection_config.get("required", False)
                    )
                    section.add_subsection(subsection)
                    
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
                    # Check if Research Questions subsection already exists
                    has_rq_section = any(s.title == "Research Questions" for s in section.subsections)
                    
                    if not has_rq_section:
                        research_section = DocumentSection(
                            title="Research Questions",
                            level=section.level + 1,
                            required=True
                        )
                        section.add_subsection(research_section)
                    break
        
        return structure
    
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
        template = self.load_template(template_name)
        structure = self.create_base_structure(template, title)
        
        # Start building the document
        doc_lines = []
        
        # Add title page placeholder
        doc_lines.extend([
            "<!-- TITLE PAGE -->",
            f"# {title}",
            "",
            "**Authors:** " + metadata.get("authors", "Author Name"),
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
        
        # Add the rest of the sections
        for section in structure.sections:
            # Skip sections already added
            if section.title in ["Executive Summary", "Abstract"]:
                continue
                
            doc_lines.append(f"# {section.title}")
            doc_lines.append("")
            doc_lines.append(f"[{section.title} content goes here.]")
            doc_lines.append("")
            
            # Add subsections
            for subsection in section.subsections:
                doc_lines.append(f"## {subsection.title}")
                doc_lines.append("")
                doc_lines.append(f"[{subsection.title} content goes here.]")
                doc_lines.append("")
        
        return "\n".join(doc_lines)
    
    def generate_front_matter(self, template: Dict[str, Any], metadata: Dict[str, Any]) -> str:
        """
        Generate enhanced document front matter.
        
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
            
        # Institution
        if "institution" in metadata:
            front_matter.append(f"**Institution:** {metadata['institution']}")
            front_matter.append("")
            
        # Department or degree (for academic papers)
        if "department" in metadata:
            front_matter.append(f"**Department:** {metadata['department']}")
            front_matter.append("")
            
        if "degree" in metadata:
            front_matter.append(f"**Degree:** {metadata['degree']}")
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
    
    def create_comprehensive_structure(self, title: str, research_questions: Optional[List[str]] = None,
                                       custom_sections: Optional[List[Dict[str, Any]]] = None) -> DocumentStructure:
        """
        Create a comprehensive report structure with all required elements.
        
        Args:
            title: Document title
            research_questions: Research questions
            custom_sections: Custom sections to include
            
        Returns:
            Comprehensive document structure
            
        Raises:
            ValueError: If structure validation fails
        """
        template = self.load_template("comprehensive_report")
        
        # Create base structure
        structure = self.create_base_structure(template, title, research_questions)
        
        # Merge custom sections if provided
        if custom_sections:
            structure = self.merge_custom_sections(structure, custom_sections)
        
        # Ensure all required sections from the template are included
        self._enforce_required_sections(structure, template)
        
        # Validate section relationships and dependencies
        self._validate_section_relationships(structure, template)
        
        # Validate section ordering
        self._validate_section_order(structure, template)
            
        return structure
        
    def _validate_section_relationships(self, structure: DocumentStructure, template: Dict[str, Any]) -> None:
        """
        Validate relationships and dependencies between sections.
        
        Args:
            structure: Document structure to validate
            template: Template configuration
            
        Raises:
            ValueError: If section relationships are invalid
        """
        sections = {section.title: section for section in structure.sections}
        
        # Validate Introduction references Literature Review
        if "Introduction" in sections and "Literature Review" in sections:
            intro = sections["Introduction"]
            if not any("literature" in subsec.title.lower() for subsec in intro.subsections):
                intro.add_subsection(DocumentSection(
                    title="Literature Overview",
                    level=intro.level + 1,
                    required=True
                ))
        
        # Validate Methods references Results
        if "Methodology" in sections and "Results" in sections:
            methods = sections["Methodology"]
            if not any("analysis" in subsec.title.lower() for subsec in methods.subsections):
                methods.add_subsection(DocumentSection(
                    title="Data Analysis",
                    level=methods.level + 1,
                    required=True
                ))
        
        # Validate Discussion references Results
        if "Discussion" in sections and "Results" in sections:
            discussion = sections["Discussion"]
            if not any("findings" in subsec.title.lower() for subsec in discussion.subsections):
                discussion.add_subsection(DocumentSection(
                    title="Interpretation of Findings",
                    level=discussion.level + 1,
                    required=True
                ))
                
    def _validate_section_order(self, structure: DocumentStructure, template: Dict[str, Any]) -> None:
        """
        Validate the order of sections matches the template.
        
        Args:
            structure: Document structure to validate
            template: Template configuration
            
        Raises:
            ValueError: If section order is invalid
        """
        template_order = {
            section["title"]: idx
            for idx, section in enumerate(template.get("sections", []))
        }
        
        current_order = {
            section.title: idx
            for idx, section in enumerate(structure.sections)
        }
        
        # Check if sections appear in correct order
        for title1, idx1 in current_order.items():
            if title1 not in template_order:
                continue
            for title2, idx2 in current_order.items():
                if title2 not in template_order:
                    continue
                if template_order[title1] < template_order[title2] and idx1 > idx2:
                    raise ValueError(
                        f"Invalid section order: {title1} should appear before {title2}"
                    )
        
    def _enforce_required_sections(self, structure: DocumentStructure, template: Dict[str, Any]) -> None:
        """
        Ensure all required sections from the template are included in the document structure
        and maintain proper ordering.
        
        Args:
            structure: Document structure to check and modify
            template: Template configuration containing required sections
            
        Raises:
            ValueError: If required sections are missing or in incorrect order
        """
        # Get template sections in their defined order
        template_sections = template.get("sections", [])
        required_sections = template.get("required_sections", [])
        
        # Map of section titles to their template order
        section_order = {
            section["title"]: idx
            for idx, section in enumerate(template_sections)
        }
        
        # Validate and fix section presence and order
        current_sections = structure.sections
        ordered_sections = []
        missing_sections = set(required_sections)
        
        # First pass: Process existing sections
        for section in current_sections:
            if section.title in section_order:
                ordered_sections.append((section_order[section.title], section))
                if section.title in missing_sections:
                    missing_sections.remove(section.title)
                    
                # Validate subsections if defined in template
                template_section = next(s for s in template_sections if s["title"] == section.title)
                if "subsections" in template_section:
                    required_subsections = [
                        s["title"] for s in template_section["subsections"]
                        if s.get("required", False)
                    ]
                    current_subsections = [s.title for s in section.subsections]
                    for req_sub in required_subsections:
                        if req_sub not in current_subsections:
                            new_subsection = DocumentSection(
                                title=req_sub,
                                level=section.level + 1,
                                required=True
                            )
                            section.add_subsection(new_subsection)
        
        # Add missing required sections
        for section_title in missing_sections:
            if section_title in section_order:
                template_section = next(
                    s for s in template_sections if s["title"] == section_title
                )
                new_section = DocumentSection(
                    title=section_title,
                    level=template_section["level"],
                    required=True
                )
                # Add required subsections if any
                if "subsections" in template_section:
                    for subsection in template_section["subsections"]:
                        if subsection.get("required", False):
                            new_subsection = DocumentSection(
                                title=subsection["title"],
                                level=new_section.level + 1,
                                required=True
                            )
                            new_section.add_subsection(new_subsection)
                ordered_sections.append((section_order[section_title], new_section))
        
        # Sort sections by template order
        ordered_sections.sort(key=lambda x: x[0])
        
        # Update structure with ordered sections
        structure.sections = [section for _, section in ordered_sections]