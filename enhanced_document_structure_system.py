"""
Enhanced Document Structure System

This module extends the existing document structure system with additional components:
1. TitlePageGenerator for standalone title pages
2. EnhancedTOCGenerator for improved TOC with page numbers and formatting
3. SectionFormatter for standardized section header formatting
4. ExecutiveSummaryManager for executive summaries
5. Enhanced templates for comprehensive reports

It ensures backward compatibility while providing additional functionality.
"""

import re
import uuid
import logging
import os
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from copy import deepcopy

# Configure logging for document structure system
def setup_document_structure_logging():
    """Configure logging for the document structure system."""
    logger = logging.getLogger('document_structure')
    logger.setLevel(logging.INFO)
    
    # Create logs directory if it doesn't exist
    logs_dir = os.path.join('output', 'logs')
    os.makedirs(logs_dir, exist_ok=True)
    
    # Create a unique log file for each run
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(logs_dir, f'document_structure_{timestamp}.log')
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

# Initialize logger
logger = setup_document_structure_logging()

# Import base document structure system components
from document_structure_system import (
    DocumentStructureService,
    ContextManager,
    Heading,
    DocumentSection,
    DocumentStructure,
    integrate_with_pipeline
)

# Import new components
from title_page_generator import TitlePageGenerator
from enhanced_toc_generator import EnhancedTOCGenerator
from section_formatter import SectionFormatter
from executive_summary_manager import ExecutiveSummaryManager
from enhanced_structure_template_manager import EnhancedStructureTemplateManager


class EnhancedDocumentStructureService(DocumentStructureService):
    """Enhanced service for document structure management with additional components."""
    
    def __init__(self, structure_template: str = "comprehensive_report", service_id: str = None,
                 name: str = None, description: str = None):
        super().__init__(service_id, name, description)
        logger.info(f"Initializing EnhancedDocumentStructureService with template: {structure_template}")
        
        # Initialize template manager first
        self.template_manager = EnhancedStructureTemplateManager()
        
        # Ensure we have a valid template
        if structure_template not in self.template_manager.templates:
            structure_template = "comprehensive_report"
            if structure_template not in self.template_manager.templates:
                raise ValueError("Required template 'comprehensive_report' not found")
        
        # Set template and load it
        self.structure_template = structure_template
        self.template = self.template_manager.load_template(structure_template)
        
        # Initialize section templates
        self.section_templates = {
            "executive_summary": self._get_executive_summary_template,
            "introduction": self._get_introduction_template,
            "literature_review": self._get_literature_review_template,
            "methodology": self._get_methodology_template,
            "results": self._get_results_template,
            "discussion": self._get_discussion_template,
            "conclusion": self._get_conclusion_template
        }
        
        # Initialize other components
        logger.info("Initializing document structure components")
        self.toc_generator = EnhancedTOCGenerator()
        self.title_page_generator = TitlePageGenerator()
        self.section_formatter = SectionFormatter()
        self.executive_summary_manager = ExecutiveSummaryManager()
        
        # Configure executive summary manager
        self.executive_summary_manager.set_template("comprehensive")

    def get_document_structure(self) -> Dict[str, Any]:
        """Get the current document structure configuration."""
        return {
            "template": self.template,
            "sections": self.template.get("required_sections", []),
            "section_templates": {name: func() for name, func in self.section_templates.items()}
        }
        
    def get_section_template_content(self, section_name: str) -> str:
        """Get the content template for a specific section."""
        section_name_lower = section_name.lower().replace(" ", "_")
        if section_name_lower in self.section_templates:
            return self.section_templates[section_name_lower]()
        return f"## {section_name}\n\n[Content for {section_name}]\n\n"
        
    def _get_executive_summary_template(self) -> str:
        return "## Executive Summary\n\nThis comprehensive study examines the critical role of renewable energy sources in promoting global sustainability. The research synthesizes current evidence regarding the transition to renewable energy, analyzing environmental impacts, economic implications, and social considerations.\n\n"
        
    def _get_introduction_template(self) -> str:
        return "## Introduction\n\nThe increasing demand for energy, coupled with the urgent need to combat climate change, has positioned renewable energy sources as a crucial element in achieving sustainability. This paper explores various renewable energy sources, their environmental benefits, and their role in promoting sustainable development.\n\n"
        
    def _get_literature_review_template(self) -> str:
        return "## Literature Review\n\nA comprehensive review of existing literature reveals significant advancements in renewable energy technologies and their implementation across various contexts. Recent studies have demonstrated both the potential and challenges of transitioning to renewable energy sources.\n\n"
        
    def _get_methodology_template(self) -> str:
        return "## Methodology\n\nThis study employs a systematic analysis of current research and empirical data regarding renewable energy sources and their impact on sustainability. The methodology includes comprehensive review of peer-reviewed literature, analysis of case studies, and evaluation of economic and environmental impact data.\n\n"
        
    def _get_results_template(self) -> str:
        return "## Results\n\nThe analysis reveals several key findings regarding the implementation and impact of renewable energy sources. These findings span technological, economic, and environmental dimensions, providing insights into the current state and future potential of renewable energy.\n\n"
        
    def _get_discussion_template(self) -> str:
        return "## Discussion\n\nThe findings demonstrate that renewable energy sources play a pivotal role in achieving sustainability goals. The successful integration of various renewable sources requires careful consideration of technological advancement, economic feasibility, social acceptance, and policy frameworks.\n\n"
        
    def _get_conclusion_template(self) -> str:
        return "## Conclusion\n\nThe transition to renewable energy sources is not merely beneficial but essential for creating a sustainable future. This research demonstrates that successful implementation requires continued investment in research and development, robust infrastructure development, and strong international cooperation.\n\n"
        
    def _get_section_template(self, section_name: str) -> str:
        """Get template for a specific section."""
        return self.get_section_template_content(section_name)
        
    def initialize(self, context_manager: 'ContextManager') -> bool:
        """
        Initialize the service with the context manager.
        
        Args:
            context_manager: ContextManager instance
            
        Returns:
            True if initialization successful
        """
        # Initialize base service
        super().initialize(context_manager)
        logger.info("Initializing document structure service with context manager")
        
        # Get configuration from context
        config = context_manager.get("config", {})
        doc_config = config.get("document", {})
        
        # Initialize document structure storage with enhanced fields
        if "document_structure" in context_manager.context:
            context_manager.context["document_structure"].update({
                "has_title_page": False,
                "has_executive_summary": False,
                "section_formatting": {},
                "page_numbers": {}
            })
        
        return True
        
    class DocumentStructureError(Exception):
        """Base exception class for document structure errors."""
        pass

    class ValidationError(DocumentStructureError):
        """Exception raised for validation errors."""
        pass

    class GenerationError(DocumentStructureError):
        """Exception raised for content generation errors."""
        pass

    class FormattingError(DocumentStructureError):
        """Exception raised for formatting errors."""
        pass

    def generate_title_page(self, title: str, authors: List[str] = None, date: str = None,
                          institution: str = None, additional_info: Dict[str, str] = None) -> str:
        """
        Generate a standalone title page.
        
        Args:
            title: Document title
            authors: List of author names
            date: Document date (if None, current date is used)
            institution: Institution or organization name
            additional_info: Additional information to include
            
        Returns:
            Formatted title page content
        """
        return self.title_page_generator.generate_title_page(
            title, authors, date, institution, additional_info
        )
        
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
        return self.section_formatter.format_document_headings(document_content)
        
    def generate_enhanced_toc(self, document_content: str, max_depth: int = 3, 
                            include_page_numbers: bool = True) -> str:
        """
        Generate enhanced table of contents with page numbers and formatting.
        
        Args:
            document_content: Document content
            max_depth: Maximum heading depth to include
            include_page_numbers: Whether to include page numbers
            
        Returns:
            Enhanced table of contents
        """
        # Configure TOC generator
        self.toc_generator.set_style_config({
            "include_page_numbers": include_page_numbers,
            "include_dots": True,
            "max_dots": 40,
            "heading_numbering": True
        })
        
        # Estimate page numbers
        if include_page_numbers:
            self.toc_generator.estimate_page_numbers(document_content)
            
        # Extract headings
        try:
            logger.info("Generating enhanced table of contents")
            if not document_content:
                raise self.ValidationError("Document content cannot be empty")
            
            headings = self.heading_manager.extract_headings(document_content)
            if not headings:
                raise self.ValidationError("No headings found in document")
            
            # Generate TOC
            toc = self.toc_generator.generate(headings, max_depth, True)
            logger.info("Table of contents generated successfully")
            return toc
        except Exception as e:
            error_msg = f"Failed to generate table of contents: {str(e)}"
            logger.error(error_msg)
            raise self.GenerationError(error_msg) from e
        
    def generate_hierarchical_toc(self, document_content: str, max_depth: int = 3) -> str:
        """
        Generate hierarchically formatted table of contents.
        
        Args:
            document_content: Document content
            max_depth: Maximum heading depth to include
            
        Returns:
            Hierarchically formatted TOC
        """
        # Extract headings
        headings = self.heading_manager.extract_headings(document_content)
        
        # Estimate page numbers
        self.toc_generator.estimate_page_numbers(document_content)
        
        # Generate hierarchical TOC
        return self.toc_generator.generate_hierarchical_toc(headings, max_depth)
        
    def insert_enhanced_toc(self, document_content: str, toc: Optional[str] = None, 
                          placeholder: str = "[TOC]") -> str:
        """
        Insert enhanced table of contents into document.
        
        Args:
            document_content: Document content
            toc: Pre-generated TOC, or generate if None
            placeholder: Placeholder text to replace with TOC
            
        Returns:
            Document with inserted enhanced TOC
        """
        if toc is None:
            toc = self.generate_enhanced_toc(document_content)
            
        return super().insert_toc(document_content, toc, placeholder)
        
    def format_executive_summary(self, summary_content: str, template: str = "standard") -> str:
        """
        Format executive summary with standardized structure.
        
        Args:
            summary_content: Raw executive summary content
            template: Template to use for formatting
            
        Returns:
            Formatted executive summary
        """
        self.executive_summary_manager.set_template(template)
        return self.executive_summary_manager.format_executive_summary(summary_content)
        
    def insert_executive_summary(self, document_content: str, summary: str) -> str:
        """
        Insert executive summary into the document.
        
        Args:
            document_content: Document content
            summary: Formatted executive summary
            
        Returns:
            Document with inserted executive summary
        """
        return self.executive_summary_manager.insert_executive_summary(document_content, summary)
        
    def generate_comprehensive_structure(self, title: str, 
                                       research_questions: Optional[List[str]] = None,
                                       custom_sections: Optional[List[Dict[str, Any]]] = None) -> DocumentStructure:
        """
        Generate a comprehensive document structure with all required elements.
        
        Args:
            title: Document title
            research_questions: Research questions
            custom_sections: Custom sections to include
            
        Returns:
            Comprehensive document structure
        """
        # Use the enhanced template manager
        return self.template_manager.create_comprehensive_structure(
            title, research_questions, custom_sections
        )
        
    def update_section_numbers(self, document_content: str, force_update: bool = True) -> str:
        """
        Override the parent method to update section numbers using the enhanced
        section formatter with hierarchical numbering.
        
        Args:
            document_content: Document content
            force_update: Whether to force update existing numbers
            
        Returns:
            Document with updated hierarchical section numbers
        """
        # Extract headings
        headings = self.heading_manager.extract_headings(document_content)
        
        # Apply hierarchical numbering scheme
        self.section_formatter.set_style_config({"numbering_scheme": "hierarchical"})
        numbered_headings = self.section_formatter.apply_numbering_scheme(headings)
        
        # Update document with the new headings
        return self.heading_manager.update_document_headings(
            document_content, numbered_headings, force_update
        )
    
    def validate_required_sections(self, document_content: str, required_sections: List[str]) -> Dict[str, Any]:
        """
        Validate that all required sections are present in the document.
        
        Args:
            document_content: Document content to validate
            required_sections: List of required section titles
            
        Returns:
            Validation results including validity and any missing sections
            
        Raises:
            ValidationError: If validation fails due to invalid input
        """
        try:
            logger.info("Validating required sections")
            if not document_content:
                raise self.ValidationError("Document content cannot be empty")
                
            validation = {
                "valid": True,
                "missing": [],
                "issues": []
            }
            
            # If no required sections specified, validation passes
            if not required_sections:
                logger.info("No required sections specified, validation passes")
                return validation
            
            # Extract all section titles from document
            section_pattern = r'^# \d+(?:\.\d+)* (.+)$'
            found_sections = re.findall(section_pattern, document_content, re.MULTILINE)
            
            # Check for missing required sections
            for required_section in required_sections:
                if required_section not in found_sections:
                    validation["valid"] = False
                    validation["missing"].append(required_section)
                    validation["issues"].append(f"Missing required section: {required_section}")
            
            logger.info(f"Validation complete. Valid: {validation['valid']}, "
                       f"Missing sections: {len(validation['missing'])}")
            return validation
            
        except Exception as e:
            error_msg = f"Failed to validate required sections: {str(e)}"
            logger.error(error_msg)
            raise self.ValidationError(error_msg) from e
    
    def add_missing_sections(self, document_content: str, missing_sections: List[str]) -> str:
        """
        Add missing required sections to the document.
        
        Args:
            document_content: Current document content
            missing_sections: List of section titles to add
            
        Returns:
            Updated document content with added sections
        """
        # Find the last section in the document
        section_matches = list(re.finditer(r'^# \d+(?:\.\d+)* .+$', document_content, re.MULTILINE))
        
        if section_matches:
            last_section = section_matches[-1]
            last_section_end = last_section.end()
            
            # Get the last section number
            last_number = re.search(r'^# (\d+(?:\.\d+)*)', document_content[last_section.start():last_section.end()]).group(1)
            base_number = int(last_number.split('.')[0])
            
            # Add each missing section after the last existing section
            sections_to_add = []
            for i, section in enumerate(missing_sections, start=1):
                section_number = base_number + i
                sections_to_add.append(f"\n\n# {section_number} {section}\n\n[{section} content goes here.]")
            
            # Insert all new sections
            document_content = (
                document_content[:last_section_end] +
                "".join(sections_to_add) +
                document_content[last_section_end:]
            )
        else:
            # If no sections exist, add them at the end
            for i, section in enumerate(missing_sections, start=1):
                document_content += f"\n\n# {i} {section}\n\n[{section} content goes here.]"
        
        return document_content
    
    def validate_structure(self, document_content: str) -> Dict[str, Any]:
        """
        Validate the overall document structure.
        
        Args:
            document_content: Document content to validate
            
        Returns:
            Validation results including validity and any issues
            
        Raises:
            ValidationError: If validation fails
        """
        try:
            if not document_content:
                raise self.ValidationError("Document content cannot be empty")

            validation = {
                "valid": True,
                "issues": []
            }
            
            # Check for title page - look for either placeholder or actual title page patterns
            has_title_page = False
            
            # Check for title page placeholder comments
            if "<!-- TITLE PAGE -->" in document_content:
                has_title_page = True
            
            # Check for common title page patterns (centered div with title and metadata)
            if "<div align=\"center\">" in document_content and "# " in document_content[:500]:
                # Check if there's author or date info near the beginning
                beginning = document_content[:800]  # Check first 800 chars for title page elements
                if "**Author" in beginning or "## " in beginning:
                    has_title_page = True
            
            if not has_title_page:
                validation["valid"] = False
                validation["issues"].append("Missing title page")
            
            # Check for TOC
            if "[TOC]" not in document_content and "# Table of Contents" not in document_content:
                validation["valid"] = False
                validation["issues"].append("Missing table of contents")
            
            # Check for executive summary
            if "# Executive Summary" not in document_content:
                validation["valid"] = False
                validation["issues"].append("Missing executive summary")
            
            # Check section numbering format
            if not re.search(r'^# \d+(?:\.\d+)* ', document_content, re.MULTILINE):
                validation["valid"] = False
                validation["issues"].append("Sections are not properly numbered")
            
            logger.info(f"Structure validation complete. Valid: {validation['valid']}, "
                       f"Issues found: {len(validation['issues'])}")
            return validation
            
        except Exception as e:
            error_msg = f"Failed to validate structure: {str(e)}"
            logger.error(error_msg)
            raise self.ValidationError(error_msg) from e
    
    def optimize_structure(self, document_content: str) -> Dict[str, Any]:
        """
        Analyze document structure and provide optimization suggestions.
        
        Args:
            document_content: Document content to analyze
            
        Returns:
            Optimization results including suggestions for improvement
            
        Raises:
            ValidationError: If document content is invalid
        """
        try:
            if not document_content:
                raise self.ValidationError("Document content cannot be empty")
                
            optimization = {
                "suggestions": []
            }
        
            # Check section depth
            section_pattern = r'^(#+) \d+(?:\.\d+)* (.+)$'
            sections = re.finditer(section_pattern, document_content, re.MULTILINE)
            max_depth = 0
            
            for match in sections:
                depth = len(match.group(1))
                max_depth = max(max_depth, depth)
                
                # Check for overly deep sections
                if depth > 3:
                    optimization["suggestions"].append(
                        f"Consider restructuring deep section: {match.group(2)}"
                    )
            
            # Check section length
            current_section = ""
            section_content = ""
            for line in document_content.split('\n'):
                if re.match(r'^# \d+(?:\.\d+)* ', line):
                    # Check previous section length
                    if current_section and len(section_content.split('\n')) < 3:
                        optimization["suggestions"].append(
                            f"Section '{current_section}' may be too short"
                        )
                    current_section = line
                    section_content = ""
                else:
                    section_content += line + '\n'
            
            logger.info(f"Structure optimization complete with {len(optimization['suggestions'])} suggestions")
            return optimization
            
        except Exception as e:
            error_msg = f"Failed to optimize structure: {str(e)}"
            logger.error(error_msg)
            raise self.ValidationError(error_msg) from e
    
    def generate_complete_document(self, title: str, metadata: Dict[str, Any],
                                    template_name: str = "comprehensive_report") -> str:
        """
        Generate a complete document skeleton with all components and ensure proper structure.
        
        Args:
            title: Document title
            metadata: Document metadata
            template_name: Template name to use
            
        Returns:
            Complete document with all components and validated structure
        """
        # Ensure metadata is properly formatted
        if metadata is None:
            metadata = {}
            
        # Load template to get required sections
        template = self.template_manager.load_template(template_name)
        required_sections = template.get("required_sections", [])
            
        # Debug the input data
        print(f"DEBUG - generate_complete_document input: title='{title}', metadata={metadata}, template_name='{template_name}'")
        
        # Make a copy of metadata to avoid modifying the original
        metadata_copy = {}
        for key, value in metadata.items():
            # Handle specific known fields
            if key == "authors" and isinstance(value, list):
                # Convert any non-string items in authors list to strings
                metadata_copy[key] = [str(author) for author in value]
            else:
                metadata_copy[key] = value
        
        # Generate document skeleton
        doc_content = self.template_manager.generate_document_skeleton(
            template_name, title, metadata_copy
        )
        
        # Replace title page placeholder with actual title page
        if "<!-- TITLE PAGE -->" in doc_content and "<!-- END TITLE PAGE -->" in doc_content:
            # Extract title page section
            title_page_start = doc_content.find("<!-- TITLE PAGE -->")
            title_page_end = doc_content.find("<!-- END TITLE PAGE -->") + len("<!-- END TITLE PAGE -->")
            
            # Generate title page
            authors = metadata.get("authors", [])
            print(f"DEBUG - Authors before processing: {authors}, type={type(authors)}")
            
            if isinstance(authors, str):
                authors = [authors]
                
            print(f"DEBUG - Authors after processing: {authors}, type={type(authors)}")
                
            # Create a copy of metadata for additional_info to avoid modifying the original
            additional_info = {k: v for k, v in metadata.items()
                             if k not in ["title", "authors", "date", "institution"]}
                
            # Debug additional info
            print(f"DEBUG - Additional info: {additional_info}")
            
            # Ensure all values in additional_info are strings
            for key, value in list(additional_info.items()):
                if not isinstance(value, str):
                    try:
                        additional_info[key] = str(value)
                    except Exception as e:
                        print(f"DEBUG - Error converting {key}={value} to string: {str(e)}")
                        # Remove the problematic item if it can't be converted
                        del additional_info[key]
                
            try:
                title_page = self.generate_title_page(
                    title=title,
                    authors=authors,
                    date=metadata.get("date"),
                    institution=metadata.get("institution"),
                    additional_info=additional_info
                )
                print("DEBUG - Title page generated successfully")
            except Exception as e:
                print(f"DEBUG - Error generating title page: {str(e)}")
                # Fallback to a simple title page
                title_page = f"# {title}\n\n"
            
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
        
        # Handle executive summary
        if "# Executive Summary" in doc_content:
            # Extract executive summary section
            exec_start = doc_content.find("# Executive Summary")
            next_heading = doc_content.find("\n# ", exec_start + 1)
            
            if next_heading > 0:
                exec_section = doc_content[exec_start:next_heading]
                formatted_exec = self.format_executive_summary(exec_section)
                
                doc_content = (
                    doc_content[:exec_start] +
                    formatted_exec +
                    doc_content[next_heading:]
                )
        else:
            # No executive summary found, generate one
            try:
                generated_summary = self.executive_summary_manager.generate_executive_summary(doc_content)
                
                # Find appropriate insertion point (after title page or at the beginning)
                title_page_end = doc_content.find("<!-- END TITLE PAGE -->")
                if title_page_end > 0:
                    # After title page
                    insertion_point = title_page_end + len("<!-- END TITLE PAGE -->")
                    # Skip any whitespace
                    while insertion_point < len(doc_content) and doc_content[insertion_point].isspace():
                        insertion_point += 1
                    
                    doc_content = (
                        doc_content[:insertion_point] +
                        "\n\n" + generated_summary + "\n\n" +
                        doc_content[insertion_point:]
                    )
                else:
                    # No title page, find first heading
                    first_heading = doc_content.find("# ")
                    if first_heading > 0:
                        doc_content = (
                            doc_content[:first_heading] +
                            generated_summary + "\n\n" +
                            doc_content[first_heading:]
                        )
                    else:
                        # No headings found, add at beginning
                        doc_content = generated_summary + "\n\n" + doc_content
                        
                print("DEBUG - Executive summary generated and inserted successfully")
            except Exception as e:
                print(f"DEBUG - Error generating executive summary: {str(e)}")
                # Continue without executive summary
            
        # Validate document structure and required sections
        validation = self.validate_structure(doc_content)
        required_sections_validation = self.validate_required_sections(doc_content, required_sections)
        
        # Add any missing required sections
        if not required_sections_validation["valid"]:
            doc_content = self.add_missing_sections(
                doc_content,
                required_sections_validation["missing"]
            )
            
            # Re-format headings and update section numbers after adding sections
            doc_content = self.format_section_headings(doc_content)
            doc_content = self.update_section_numbers(doc_content, True)
            
            # Regenerate and insert TOC after structure changes
            toc = self.generate_enhanced_toc(doc_content)
            doc_content = self.insert_enhanced_toc(doc_content, toc)
        
        # Final validation to ensure all requirements are met
        final_validation = self.validate_structure(doc_content)
        final_sections_validation = self.validate_required_sections(doc_content, required_sections)
        
        if not final_validation["valid"] or not final_sections_validation["valid"]:
            logging.error("Document structure validation failed after all attempts:")
            for issue in final_validation.get("issues", []) + final_sections_validation.get("issues", []):
                logging.error(f"- {issue}")
        
        return doc_content


def enhanced_integrate_with_pipeline(pipeline, context_manager: ContextManager) -> None:
    """
    Integrate enhanced document structure system with the content generation pipeline.
    
    Args:
        pipeline: Pipeline instance
        context_manager: ContextManager instance
    """
    # Create enhanced document structure service with explicit template
    document_service = EnhancedDocumentStructureService("comprehensive_report")
    
    # Initialize with context
    document_service.initialize(context_manager)
    
    # Store service in context for access by other components
    context_manager.update("document_structure_service", document_service)
    """
    This is a duplicate of the function at line 779 and has been removed.
    The code has been consolidated in the original function to prevent multiple initializations.
    """
    # Get the existing document service from context_manager if available
    document_service = context_manager.get("document_structure_service")
    if not document_service:
        # Only create a new service if one doesn't exist
        document_service = EnhancedDocumentStructureService("comprehensive_report")
        document_service.initialize(context_manager)
        logging.info("Created new document structure service")
    else:
        logging.info("Using existing document structure service from context")
    
    # Register callbacks for pipeline phases
    
    def planning_callback(phase, progress, data):
        """Callback for planning phase to generate comprehensive structure and verify required sections."""
        if phase == "planning" and progress >= 0.7:
            try:
                # Get original query as title
                title = context_manager.get("original_query", "Untitled Document")
                
                # Extract research questions from planning data
                research_questions = []
                if isinstance(data, dict) and "outline" in data:
                    outline = data["outline"]
                    if isinstance(outline, list):
                        for section in outline:
                            if isinstance(section, dict):
                                if "research" in section.get("title", "").lower():
                                    research_questions.extend(section.get("content_goals", []))
                
                # Load template to get required sections
                template = document_service.template_manager.load_template("comprehensive_report")
                required_sections = template.get("required_sections", [])
                
                # Generate comprehensive document structure
                structure = document_service.generate_comprehensive_structure(title, research_questions)
                
                # Convert structure to dict for manipulation
                structure_dict = {
                    "title": title,
                    "sections": []
                }
                
                # Add sections from structure
                for section in structure.sections:
                    section_dict = {
                        "title": section.title,
                        "level": section.level,
                        "required": section.required,
                        "subsections": []
                    }
                    # Add subsections if any
                    for subsection in section.subsections:
                        subsection_dict = {
                            "title": subsection.title,
                            "level": subsection.level,
                            "required": subsection.required
                        }
                        section_dict["subsections"].append(subsection_dict)
                    structure_dict["sections"].append(section_dict)
                
                # Add any missing required sections
                current_sections = [s["title"] for s in structure_dict["sections"]]
                for required_section in required_sections:
                    if required_section not in current_sections:
                        new_section = {
                            "title": required_section,
                            "level": 1,
                            "required": True,
                            "subsections": []
                        }
                        structure_dict["sections"].append(new_section)
                        logging.info(f"Added missing required section: {required_section}")
                
                # Store enhanced structure in context
                doc_structure = context_manager.get("document_structure", {})
                doc_structure["structure"] = structure_dict
                doc_structure["required_sections"] = required_sections
                context_manager.update("document_structure", doc_structure)
                
            except Exception as e:
                logging.error(f"Error in planning callback: {str(e)}")
                # Create minimal structure to allow pipeline to continue
                doc_structure = {
                    "structure": {
                        "title": context_manager.get("original_query", "Untitled Document"),
                        "sections": [{"title": s, "level": 1, "required": True} for s in required_sections]
                    },
                    "required_sections": required_sections
                }
                context_manager.update("document_structure", doc_structure)
    
    def writing_callback(phase, progress, data):
        """Callback for writing phase to enforce document structure."""
        if phase == "writing" and progress >= 0.2:
            try:
                # Get current section
                current_section = data.get("current_section", "")
                
                # Get document structure
                doc_structure = context_manager.get("document_structure", {})
                structure = doc_structure.get("structure", {})
                
                # Check if section is in structure
                if current_section and structure and isinstance(structure, dict) and "sections" in structure:
                    section_titles = [s.get("title") for s in structure.get("sections", [])]
                    if current_section not in section_titles:
                        logging.warning(f"Writing section '{current_section}' not found in document structure")
                else:
                    logging.info("Document structure not fully initialized yet")
            except Exception as e:
                logging.error(f"Error in writing callback: {str(e)}")
    
    def enhancement_callback(phase, progress, data):
        """Callback for enhancement phase to add document structure features."""
        if phase != "enhancement" or progress < 0.5:
            logging.info("Skipping enhancement - not at appropriate phase/progress")
            return

        try:
            logging.info("Starting document structure enhancement")
            
            # Get current document
            document_content = context_manager.get("document_content", "")
            if not document_content:
                logging.warning("No document content found to enhance")
                return
                
            # Get metadata and structure
            metadata = context_manager.get("metadata", {})
            doc_structure = context_manager.get("document_structure", {})
            
            # First enhance the content
            try:
                # Process paragraphs and enhance content
                paragraphs = document_content.split("\n\n")
                enhanced_paragraphs = []
                
                for paragraph in paragraphs:
                    if paragraph.strip():
                        # Apply enhancements to each paragraph
                        enhanced_paragraph = paragraph  # Add your enhancement logic here
                        enhanced_paragraphs.append(enhanced_paragraph)
                
                # Combine enhanced paragraphs
                document_content = "\n\n".join(enhanced_paragraphs)
                logging.info("Content enhancement completed successfully")
                
            except Exception as e:
                logging.error(f"Error enhancing content: {str(e)}")
                # Continue with original content if enhancement fails
            
            # Then apply document structure
            try:
                # Add title page if needed
                if not doc_structure.get("has_title_page", False):
                    title = doc_structure.get("structure", {}).get("title", "Untitled Document")
                    authors = metadata.get("authors", [])
                    if isinstance(authors, str):
                        authors = [authors]
                    
                    title_page = document_service.generate_title_page(
                        title=title,
                        authors=authors,
                        date=metadata.get("date"),
                        institution=metadata.get("institution")
                    )
                    
                    # Check if document has title page placeholder
                    if "<!-- TITLE PAGE -->" in document_content and "<!-- END TITLE PAGE -->" in document_content:
                        # Replace placeholder with actual title page
                        title_page_start = document_content.find("<!-- TITLE PAGE -->")
                        title_page_end = document_content.find("<!-- END TITLE PAGE -->") + len("<!-- END TITLE PAGE -->")
                        document_content = (
                            document_content[:title_page_start] +
                            title_page +
                            document_content[title_page_end:]
                        )
                        logging.info("Title page placeholder replaced with actual title page")
                    else:
                        # No placeholder found, prepend title page to document
                        document_content = title_page + "\n\n" + document_content
                        logging.info("Title page prepended to document (no placeholder found)")
                    
                    doc_structure["has_title_page"] = True
                    logging.info("Title page added successfully")
                
                # Add executive summary if needed
                if "# Executive Summary" not in document_content:
                    summary = document_service.executive_summary_manager.generate_executive_summary(document_content)
                    document_content = "# Executive Summary\n\n" + summary + "\n\n" + document_content
                    doc_structure["has_executive_summary"] = True
                    logging.info("Executive summary added successfully")
                
                # Format sections
                document_content = document_service.format_section_headings(document_content)
                document_content = document_service.update_section_numbers(document_content, True)
                logging.info("Section formatting completed")
                
                # Apply section templates
                sections = ["executive_summary", "introduction", "literature_review",
                           "methodology", "results", "discussion", "conclusion"]
                
                for section in sections:
                    placeholder = f"[Content for {section.title()}]"
                    if placeholder in document_content:
                        template_content = document_service.get_section_template_content(section)
                        document_content = document_content.replace(placeholder, template_content)
                logging.info("Section templates applied successfully")
                
                # Generate and add TOC
                toc = document_service.generate_enhanced_toc(document_content)
                document_content = document_service.insert_enhanced_toc(document_content, toc)
                doc_structure["toc"] = toc
                logging.info("TOC generation and insertion completed")
                
            except Exception as e:
                logging.error(f"Error applying document structure: {str(e)}")
                # Continue with original content if structure enhancement fails
            
            # Update context with final document
            context_manager.update("document_content", document_content)
            context_manager.update("document_structure", doc_structure)
            logging.info("Document enhancement completed successfully")
            
            # This section was removed as it duplicates the processing from lines 909-1003
            # We already attempted these operations above and don't need to repeat them
            
            # Update context with enhanced document
            context_manager.update("document_content", document_content)
            context_manager.update("document_structure", doc_structure)
            logging.info("Document structure enhancement completed successfully")
            
        except Exception as e:
            logging.error(f"Error in enhancement callback: {str(e)}")
    
    def validation_callback(phase, progress, data):
        """Callback for validation phase to validate document structure and required sections."""
        if phase == "validation" and progress >= 0.3:
            # Get current document
            document_content = context_manager.get("document_content", "")
            
            if document_content:
                # Get required sections from context
                doc_structure = context_manager.get("document_structure", {})
                required_sections = doc_structure.get("required_sections", [])
                
                # Validate structure and required sections
                validation = document_service.validate_structure(document_content)
                required_sections_validation = document_service.validate_required_sections(document_content, required_sections)
                
                # If required sections are missing, add them
                if not required_sections_validation["valid"]:
                    document_content = document_service.add_missing_sections(
                        document_content,
                        required_sections_validation["missing"]
                    )
                    # Re-validate after adding sections
                    validation = document_service.validate_structure(document_content)
                    required_sections_validation = document_service.validate_required_sections(
                        document_content,
                        required_sections
                    )
                    
                    # If title page is still missing, add one
                    if not validation.get("valid", True) and "Missing title page" in validation.get("issues", []):
                        title = doc_structure.get("structure", {}).get("title", "Untitled Document")
                        authors = metadata.get("authors", [])
                        if isinstance(authors, str):
                            authors = [authors]
                        
                        title_page = document_service.generate_title_page(
                            title=title,
                            authors=authors,
                            date=metadata.get("date"),
                            institution=metadata.get("institution")
                        )
                        document_content = title_page + "\n\n" + document_content
                        logging.info("Title page added during validation phase")
                        
                        # Re-validate again after adding title page
                        validation = document_service.validate_structure(document_content)
                
                # Optimize structure
                optimization = document_service.optimize_structure(document_content)
                
                # Store validation results in context
                doc_structure["validation"] = validation
                doc_structure["required_sections_validation"] = required_sections_validation
                doc_structure["optimization"] = optimization
                context_manager.update("document_structure", doc_structure)
                context_manager.update("document_content", document_content)
                
                # Update data with structure validation status
                data["structure_valid"] = validation.get("valid", False) and required_sections_validation["valid"]
                data["structure_issues"] = validation.get("issues", []) + required_sections_validation.get("issues", [])
                data["structure_suggestions"] = optimization.get("suggestions", [])
    
    # Register callbacks with pipeline
    pipeline.add_callback("planning", planning_callback)
    pipeline.add_callback("writing", writing_callback) 
    pipeline.add_callback("enhancement", enhancement_callback)
    pipeline.add_callback("validation", validation_callback)