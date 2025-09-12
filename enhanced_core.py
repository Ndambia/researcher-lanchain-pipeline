"""
Enhanced Core Module

This module integrates the enhanced document structure system with the content generation pipeline.
It extends the core.py functionality while ensuring backward compatibility with existing code.

The integration connects:
1. TitlePageGenerator for creating standalone title pages
2. EnhancedTOCGenerator for improved table of contents with page numbers
3. SectionFormatter for consistent section header formatting
4. ExecutiveSummaryManager for executive summary generation and management
5. Enhanced templates for comprehensive document structures

This module serves as the bridge between the enhanced document structure components and the
existing pipeline stages (research, planning, writing, enhancement, grammar_style).
"""

import re
from typing import Dict, Any, List, Optional, Union

def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing or replacing invalid characters.
    
    Args:
        filename: The filename to sanitize
        
    Returns:
        A sanitized version of the filename safe for file system use
    """
    # Replace invalid characters with underscores
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove any leading/trailing whitespace and periods
    sanitized = sanitized.strip('. ')
    # Ensure the filename is not empty
    if not sanitized:
        sanitized = 'untitled'
    return sanitized

import logging
from dataclasses import dataclass, field

# Import from core for backward compatibility
from core import (
    registry, Module, ResearchOutput, PlanningOutput, WritingOutput,
    EnhancementOutput, StyleOutput, ReflectionOutput,
    ModuleRegistry, ensure_directory
)

# Import ContextManager from document_structure_system
from document_structure_system import ContextManager

# Import enhanced document structure components
from enhanced_document_structure_system import (
    EnhancedDocumentStructureService,
    enhanced_integrate_with_pipeline
)
from title_page_generator import TitlePageGenerator
from enhanced_toc_generator import EnhancedTOCGenerator
from section_formatter import SectionFormatter
from executive_summary_manager import ExecutiveSummaryManager
from enhanced_structure_template_manager import EnhancedStructureTemplateManager

# Create logger
logger = logging.getLogger(__name__)

class EnhancedContextManager(ContextManager):
    """
    Enhanced context manager that extends the base ContextManager with additional
    document structure related functionality.
    """
    
    def __init__(self):
        """Initialize the enhanced context manager."""
        super().__init__()
        self.document_structure_service = None
        
    def initialize_document_structure(self, template: str = "comprehensive_report") -> None:
        """
        Initialize the document structure service with a specified template.
        
        Args:
            template: Template name to use
        """
        self.document_structure_service = EnhancedDocumentStructureService(template)
        self.document_structure_service.initialize(self)
        
    def get_document_structure_service(self) -> EnhancedDocumentStructureService:
        """Get the document structure service instance."""
        if not self.document_structure_service:
            self.initialize_document_structure()
        return self.document_structure_service

class EnhancedModuleRegistry(ModuleRegistry):
    """
    Enhanced module registry that extends the base ModuleRegistry with 
    document structure integration capabilities.
    """
    
    def __init__(self):
        """Initialize the enhanced module registry."""
        super().__init__()
        self.context_manager = EnhancedContextManager()
        
    def execute_enhanced_pipeline(self, initial_input: Any, module_budgets: Dict[str, int],
                                   structure_template: str = "comprehensive_report") -> Dict[str, Any]:
        """
        Execute the full pipeline with enhanced document structure integration.
        
        Args:
            initial_input: Initial input for the pipeline (query or ResearchOutput)
            module_budgets: Token budgets for each module
            structure_template: Document structure template to use
            
        Returns:
            Dictionary of results for each pipeline stage
        """
        # Initialize template manager first
        template_manager = EnhancedStructureTemplateManager()
        
        # Ensure we have the comprehensive_report template
        if "comprehensive_report" not in template_manager.templates:
            raise ValueError("Required template 'comprehensive_report' not found")
            
        # Initialize document structure service with explicit template
        self.context_manager.initialize_document_structure("comprehensive_report")
        document_service = self.context_manager.get_document_structure_service()
        
        # Store original query in context
        if isinstance(initial_input, str):
            self.context_manager.update("original_query", initial_input)
            
        # Store template in context
        self.context_manager.update("document_structure", {
            "template_name": "comprehensive_report",
            "template": template_manager.templates["comprehensive_report"]
        })
        
        # Add pipeline callbacks for document structure integration
        from enhanced_document_structure_system import enhanced_integrate_with_pipeline
        
        # Create a mock pipeline object that supports callbacks
        class PipelineMock:
            def __init__(self):
                self.callbacks = {}
            
            def add_callback(self, phase, callback):
                if phase not in self.callbacks:
                    self.callbacks[phase] = []
                self.callbacks[phase].append(callback)
                
            def trigger_callbacks(self, phase, progress, data):
                if phase in self.callbacks:
                    for callback in self.callbacks[phase]:
                        callback(phase, progress, data)
        
        pipeline_mock = PipelineMock()
        enhanced_integrate_with_pipeline(pipeline_mock, self.context_manager)
        
        # Store the original pipeline results
        results = {}
        current_input = initial_input
        original_query = None
        
        # If initial_input is a string, assume it's the original query
        if isinstance(initial_input, str):
            original_query = initial_input
            logger.info(f"EnhancedModuleRegistry: Starting pipeline with original query: '{original_query}'")
        
        # Execute modules in sequence with document structure enhancements
        for module_name in ["research", "planning", "writing", "enhancement", "grammar_style"]:
            module = self.get_module(module_name)
            
            # Get max_output_tokens for the current module from budgets
            max_output_tokens = module_budgets.get(module_name, 2000)
            
            # Validate input
            if not module.validate_input(current_input):
                raise ValueError(f"Invalid input for module {module_name}")
            
            # Before processing, trigger pre-callbacks for document structure
            pipeline_mock.trigger_callbacks(module_name, 0.1, {"current_module": module_name})
            
            # Process input
            output = module.process(
                current_input,
                max_output_tokens=max_output_tokens
            )
            
            # After processing, apply document structure enhancements
            pipeline_mock.trigger_callbacks(module_name, 0.7, {
                "current_module": module_name,
                "current_section": getattr(output, "current_section", "")
            })
            
            # Maintain topic continuity
            if module_name == "research" and hasattr(output, "original_query"):
                original_query = output.original_query
            elif original_query and hasattr(output, "original_query"):
                if not output.original_query:
                    logger.warning(f"EnhancedModuleRegistry: Missing original query in {module_name} output, restoring it")
                    output.original_query = original_query
                elif output.original_query != original_query:
                    logger.warning(f"EnhancedModuleRegistry: Query changed in {module_name}, restoring it")
                    output.original_query = original_query
            
            # Apply special document structure enhancements for specific modules
            if module_name == "research":
                # Apply ExecutiveSummaryManager after research phase
                apply_executive_summary(output, self.context_manager)
                
            elif module_name == "planning":
                # Add document structure metadata during planning
                apply_document_structure_planning(output, self.context_manager)
                
            elif module_name == "writing":
                # Apply SectionFormatter during writing
                apply_section_formatting(output, self.context_manager)
                
            elif module_name == "enhancement":
                # Apply EnhancedTOCGenerator after content generation
                apply_enhanced_toc(output, self.context_manager)
                
            elif module_name == "grammar_style":
                # Add TitlePageGenerator in the final stage
                apply_title_page(output, self.context_manager)
                
            # Perform reflection
            reflection = module.reflect(output)
            
            # Store results
            results[module_name] = {
                "output": output,
                "reflection": reflection
            }
            
            # Pass output to next module
            current_input = output
            
        # Finalize document with all enhanced components
        finalize_enhanced_document(results, self.context_manager)
        
        return results

# Helper functions for document structure enhancements

def apply_executive_summary(research_output: ResearchOutput, context_manager: EnhancedContextManager) -> None:
    """
    Apply the ExecutiveSummaryManager to generate an executive summary from research.
    
    Args:
        research_output: Research module output
        context_manager: Enhanced context manager
    """
    document_service = context_manager.get_document_structure_service()
    executive_summary_manager = document_service.executive_summary_manager
    
    # Set comprehensive template for executive summary
    executive_summary_manager.set_template("comprehensive")
    
    # Extract key components from research summary
    summary_points = research_output.research_summary
    
    # Categorize summary points into sections
    purpose_points = [p for p in summary_points if any(kw in p.lower() for kw in ["aim", "goal", "purpose", "objective"])]
    method_points = [p for p in summary_points if any(kw in p.lower() for kw in ["method", "approach", "process", "technique"])]
    finding_points = [p for p in summary_points if any(kw in p.lower() for kw in ["find", "result", "show", "reveal", "indicate"])]
    conclusion_points = [p for p in summary_points if any(kw in p.lower() for kw in ["conclude", "conclusion", "therefore", "thus", "overall"])]
    
    # Create structured summary content
    summary_sections = {
        "purpose": "**Purpose:**\n" + "\n".join(f"- {p}" for p in (purpose_points or [summary_points[0]])),
        "methods": "**Methods:**\n" + "\n".join(f"- {p}" for p in (method_points or [])),
        "key_findings": "**Key Findings:**\n" + "\n".join(f"- {p}" for p in (finding_points or [])),
        "conclusions": "**Conclusions:**\n" + "\n".join(f"- {p}" for p in (conclusion_points or [summary_points[-1]]))
    }
    
    summary_content = "\n\n".join(section for section in summary_sections.values() if section)
    
    # Format the executive summary with proper structure
    formatted_summary = executive_summary_manager.format_executive_summary(summary_content)
    
    # Validate the summary meets requirements
    try:
        structure = executive_summary_manager.generate_summary_structure()
        for section in structure["sections"]:
            if section["name"] not in summary_sections:
                logger.warning(f"Missing required executive summary section: {section['name']}")
    except Exception as e:
        logger.error(f"Executive summary validation failed: {e}")
    
    # Store in context for later use
    context_manager.update("executive_summary", formatted_summary)
    logger.info("Generated structured executive summary from research")

def apply_document_structure_planning(planning_output: PlanningOutput, context_manager: EnhancedContextManager) -> None:
    """
    Apply document structure planning to ensure proper structure.
    
    Args:
        planning_output: Planning module output
        context_manager: Enhanced context manager
    """
    document_service = context_manager.get_document_structure_service()
    template_manager = document_service.template_manager
    
    # Get document structure from context
    doc_structure = context_manager.get("document_structure", {})
    template = doc_structure.get("template")
    
    if not template:
        template = template_manager.templates["comprehensive_report"]
        
    # Get title from context
    title = context_manager.get("original_query", planning_output.original_query)
    
    # Extract research questions from outline
    research_questions = []
    if hasattr(planning_output, "outline"):
        outline = planning_output.outline
        if isinstance(outline, list):
            for section in outline:
                if isinstance(section, dict) and "title" in section:
                    if "research" in section["title"].lower():
                        research_questions.extend(section.get("content_goals", []))
    
    # Create base structure
    structure = template_manager.create_comprehensive_structure(title, research_questions)
    
    # Ensure required sections
    template_manager._enforce_required_sections(structure, template)
    
    # Convert structure to outline format
    new_outline = []
    for section in structure.sections:
        section_dict = {
            "title": section.title,
            "level": section.level,
            "content_goals": [],
            "subsections": []
        }
        
        # Add subsections
        if section.subsections:
            for subsection in section.subsections:
                subsection_dict = {
                    "title": subsection.title,
                    "level": subsection.level,
                    "content_goals": []
                }
                section_dict["subsections"].append(subsection_dict)
                
        new_outline.append(section_dict)
    
    # Update planning output
    planning_output.outline = new_outline
    
    # Update context
    doc_structure.update({
        "structure": structure.to_dict(),
        "outline": new_outline
    })
    context_manager.update("document_structure", doc_structure)
    
    # Store in context
    context_manager.update("document_structure", {
        "title": title,
        "structure": structure.to_dict(),
        "research_questions": research_questions,
        "template": template
    })
    logger.info("Applied comprehensive document structure template with required sections")

def apply_section_formatting(writing_output: WritingOutput, context_manager: EnhancedContextManager) -> None:
    """
    Apply section formatting to the draft text.
    
    Args:
        writing_output: Writing module output
        context_manager: Enhanced context manager
    """
    document_service = context_manager.get_document_structure_service()
    section_formatter = document_service.section_formatter
    template_manager = document_service.template_manager
    
    # Get document structure from context
    doc_structure = context_manager.get("document_structure", {})
    template = doc_structure.get("template")
    
    if not template:
        template = template_manager.load_template("comprehensive_report")
    
    # Ensure all required sections exist in the text
    required_sections = template.get("required_sections", [])
    draft_text = writing_output.draft_text
    
    # Add missing required sections
    for section in required_sections:
        if f"# {section}" not in draft_text:
            draft_text += f"\n\n# {section}\n\n[Content for {section} section]\n"
    
    # Format section headings with consistent styling and numbering
    formatted_text = section_formatter.format_document_headings(draft_text)
    
    # Update the writing output with formatted text
    writing_output.draft_text = formatted_text
    
    # Store in context
    context_manager.update("document_content", formatted_text)
    logger.info("Applied section formatting and ensured required sections")

def apply_enhanced_toc(enhancement_output: EnhancementOutput, context_manager: EnhancedContextManager) -> None:
    """
    Apply enhanced table of contents generation.
    
    Args:
        enhancement_output: Enhancement module output
        context_manager: Enhanced context manager
    """
    document_service = context_manager.get_document_structure_service()
    toc_generator = document_service.toc_generator
    
    # Generate enhanced TOC with page numbers
    toc_generator.estimate_page_numbers(enhancement_output.improved_text)
    toc = document_service.generate_enhanced_toc(enhancement_output.improved_text)
    
    # Insert TOC into the document
    content_with_toc = document_service.insert_enhanced_toc(enhancement_output.improved_text, toc)
    
    # Update the enhancement output with TOC
    enhancement_output.improved_text = content_with_toc
    
    # Store in context
    context_manager.update("document_content", content_with_toc)
    context_manager.update("toc", toc)
    logger.info("Generated and inserted enhanced table of contents")

def apply_title_page(style_output: StyleOutput, context_manager: EnhancedContextManager) -> None:
    """
    Apply title page generation to the final text.
    
    Args:
        style_output: Grammar and style module output
        context_manager: Enhanced context manager
    """
    document_service = context_manager.get_document_structure_service()
    title_page_generator = document_service.title_page_generator
    
    # Get metadata from context
    document_structure = context_manager.get("document_structure", {})
    title = document_structure.get("title", style_output.original_query)
    
    # Generate title page
    title_page = title_page_generator.generate_title_page(
        title=title,
        authors=["Author"],  # This could be customized or retrieved from context
        date=None,  # Current date will be used
        institution="Institution Name"  # This could be customized
    )
    
    # Prepend title page to the final text
    final_text_with_title = title_page + "\n\n" + style_output.final_text
    
    # Update the style output with title page
    style_output.final_text = final_text_with_title
    
    # Store in context
    context_manager.update("document_content", final_text_with_title)
    context_manager.update("has_title_page", True)
    logger.info("Generated and added title page to final document")

def finalize_enhanced_document(results: Dict[str, Dict[str, Any]], context_manager: EnhancedContextManager) -> None:
    """
    Finalize the enhanced document with all components.
    
    Args:
        results: Pipeline results
        context_manager: Enhanced context manager
    """
    document_service = context_manager.get_document_structure_service()
    
    # Get the final document content
    final_content = context_manager.get("document_content", "")
    if not final_content and "grammar_style" in results:
        final_content = results["grammar_style"]["output"].final_text
    
    # Get metadata
    document_structure = context_manager.get("document_structure", {})
    title = document_structure.get("title", "")
    
    # Create complete metadata dictionary
    metadata = {
        "title": title,
        "authors": ["Author"],  # This could be customized
        "date": None,  # Current date will be used
        "institution": "Institution Name"  # This could be customized
    }
    
    # Generate complete document with all components
    enhanced_document = document_service.generate_complete_document(title, metadata)
    
    # Store the enhanced document in context
    context_manager.update("enhanced_document", enhanced_document)
    logger.info("Finalized enhanced document with all structural components")

# Create enhanced registry instance
enhanced_registry = EnhancedModuleRegistry()

# Import modules to ensure they are registered
import research
import planning
import writing
import enhancement
import grammar_style
import reflection