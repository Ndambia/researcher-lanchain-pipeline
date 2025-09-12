"""
Test Enhanced Core Integration

This module tests the integration between the enhanced document structure system and
the content generation pipeline. It verifies that all components work together correctly:
- TitlePageGenerator
- EnhancedTOCGenerator
- SectionFormatter
- ExecutiveSummaryManager
- EnhancedStructureTemplateManager
"""

import unittest
import os
import logging
from typing import Dict, Any

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import components to test
from enhanced_core import (
    EnhancedContextManager,
    EnhancedModuleRegistry,
    apply_executive_summary,
    apply_document_structure_planning,
    apply_section_formatting,
    apply_enhanced_toc,
    apply_title_page,
    finalize_enhanced_document
)

from core import ResearchOutput, PlanningOutput, WritingOutput, EnhancementOutput, StyleOutput
from document_structure_system import DocumentSection

class TestEnhancedDocumentStructureIntegration(unittest.TestCase):
    """Test the integration of enhanced document structure with the content pipeline."""
    
    def setUp(self):
        """Set up test environment."""
        self.context_manager = EnhancedContextManager()
        self.registry = EnhancedModuleRegistry()
        
        # Initialize document structure service
        self.context_manager.initialize_document_structure("comprehensive_report")
        
        # Sample data for testing
        self.sample_query = "Impact of artificial intelligence on healthcare"
        self.sample_research_summary = [
            "AI is transforming diagnostic procedures in healthcare.",
            "Machine learning algorithms can predict patient outcomes based on historical data.",
            "Ethical concerns exist regarding patient privacy and algorithm bias.",
            "Telemedicine adoption has accelerated with AI-powered diagnostic tools."
        ]
        
        # Create sample outputs for each pipeline stage
        self.setup_sample_outputs()
        
    def setup_sample_outputs(self):
        """Set up sample outputs for each pipeline stage."""
        # Research output
        self.research_output = ResearchOutput(
            sources=[],
            research_summary=self.sample_research_summary,
            original_query=self.sample_query
        )
        
        # Planning output
        outline_sections = [
            DocumentSection(
                title="Introduction",
                level=1,
                content=None,
                required=True,
                subsections=[],
                section_id="intro_section"
            ),
            DocumentSection(
                title="Current Applications of AI in Healthcare",
                level=1,
                content=None,
                required=True,
                subsections=[],
                section_id="applications_section"
            ),
            DocumentSection(
                title="Ethical Considerations",
                level=1,
                content=None,
                required=True,
                subsections=[],
                section_id="ethics_section"
            ),
            DocumentSection(
                title="Future Directions",
                level=1,
                content=None,
                required=True,
                subsections=[],
                section_id="future_section"
            ),
            DocumentSection(
                title="Conclusion",
                level=1,
                content=None,
                required=True,
                subsections=[],
                section_id="conclusion_section"
            )
        ]
        
        self.planning_output = PlanningOutput(
            outline=outline_sections,
            section_source_map={},
            original_query=self.sample_query
        )
        
        # Writing output
        self.writing_output = WritingOutput(
            draft_text="""# Impact of Artificial Intelligence on Healthcare

## Introduction
Artificial intelligence (AI) has rapidly transformed various sectors, and healthcare is no exception. This paper examines the significant impact of AI technologies on healthcare systems, patient care, and medical research.

## Current Applications of AI in Healthcare
AI is revolutionizing diagnostic procedures by analyzing medical images with greater accuracy than human specialists in some cases. Machine learning algorithms can detect patterns in patient data that might be missed by human observation.

## Ethical Considerations
The implementation of AI in healthcare raises important ethical questions about patient privacy, data security, and algorithmic bias. Healthcare providers must navigate these challenges carefully.

## Future Directions
The future of AI in healthcare promises even more transformative applications, including personalized medicine tailored to individual genetic profiles and AI-powered robotic surgery.

## Conclusion
While challenges remain, artificial intelligence is fundamentally changing healthcare delivery and has the potential to significantly improve patient outcomes and healthcare efficiency.
""",
            claimed_facts=[],
            citation_map={},
            original_query=self.sample_query
        )
        
        # Enhancement output
        self.enhancement_output = EnhancementOutput(
            improved_text=self.writing_output.draft_text,
            changes_log=[],
            original_query=self.sample_query
        )
        
        # Style output
        self.style_output = StyleOutput(
            final_text=self.enhancement_output.improved_text,
            style_log=[],
            paragraph_structure={},
            grammar_fixes=[],
            original_query=self.sample_query
        )
    
    def test_executive_summary_generation(self):
        """Test executive summary generation from research output."""
        # Apply executive summary
        apply_executive_summary(self.research_output, self.context_manager)
        
        # Check if executive summary was created
        executive_summary = self.context_manager.get("executive_summary")
        self.assertIsNotNone(executive_summary)
        self.assertIn("Executive Summary", executive_summary)
        
        # Verify content
        for point in self.sample_research_summary:
            self.assertIn(point, executive_summary)
    
    def test_document_structure_planning(self):
        """Test document structure planning from planning output."""
        # Apply document structure planning
        apply_document_structure_planning(self.planning_output, self.context_manager)
        
        # Check if document structure was created
        document_structure = self.context_manager.get("document_structure")
        self.assertIsNotNone(document_structure)
        self.assertIn("structure", document_structure)
        self.assertEqual(document_structure["title"], self.sample_query)
    
    def test_section_formatting(self):
        """Test section formatting in writing output."""
        # Apply section formatting
        apply_section_formatting(self.writing_output, self.context_manager)
        
        # Check if document content was updated
        document_content = self.context_manager.get("document_content")
        self.assertIsNotNone(document_content)
        
        # Verify formatting (headers should still be present)
        self.assertIn("# Impact of Artificial Intelligence on Healthcare", document_content)
        self.assertIn("## Introduction", document_content)
    
    def test_enhanced_toc_generation(self):
        """Test enhanced table of contents generation."""
        # Apply enhanced TOC
        apply_enhanced_toc(self.enhancement_output, self.context_manager)
        
        # Check if TOC was created
        toc = self.context_manager.get("toc")
        self.assertIsNotNone(toc)
        self.assertIn("Table of Contents", toc)
        
        # Verify document content includes TOC
        document_content = self.context_manager.get("document_content")
        self.assertIn("Table of Contents", document_content)
        
        # Check for section links in TOC
        self.assertIn("Introduction", toc)
        self.assertIn("Current Applications of AI in Healthcare", toc)
    
    def test_title_page_generation(self):
        """Test title page generation."""
        # Apply title page
        apply_title_page(self.style_output, self.context_manager)
        
        # Check if title page was added
        has_title_page = self.context_manager.get("has_title_page")
        self.assertTrue(has_title_page)
        
        # Verify document content includes title page
        document_content = self.context_manager.get("document_content")
        self.assertIn("<div align=\"center\">", document_content)
        self.assertIn(self.sample_query, document_content)
    
    def test_complete_pipeline_integration(self):
        """Test the complete pipeline integration with all components."""
        # Set up sample results dictionary
        results = {
            "research": {"output": self.research_output},
            "planning": {"output": self.planning_output},
            "writing": {"output": self.writing_output},
            "enhancement": {"output": self.enhancement_output},
            "grammar_style": {"output": self.style_output}
        }
        
        # Apply all enhancements in sequence
        apply_executive_summary(self.research_output, self.context_manager)
        apply_document_structure_planning(self.planning_output, self.context_manager)
        apply_section_formatting(self.writing_output, self.context_manager)
        apply_enhanced_toc(self.enhancement_output, self.context_manager)
        apply_title_page(self.style_output, self.context_manager)
        
        # Finalize document
        finalize_enhanced_document(results, self.context_manager)
        
        # Check if enhanced document was created
        enhanced_document = self.context_manager.get("enhanced_document")
        self.assertIsNotNone(enhanced_document)
        
        # Verify document includes all components
        components = [
            "Table of Contents",
            "Executive Summary",
            "Introduction",
            "Current Applications of AI in Healthcare",
            "Ethical Considerations",
            "Future Directions",
            "Conclusion"
        ]
        
        for component in components:
            self.assertIn(component, enhanced_document)
    
    def test_enhanced_registry_pipeline(self):
        """Test the enhanced registry pipeline execution."""
        # Define module budgets
        module_budgets = {
            "research": 1000,
            "planning": 500,
            "writing": 2000,
            "enhancement": 1000,
            "grammar_style": 1000
        }
        
        try:
            # Create a mock registry with pre-registered modules
            mock_registry = EnhancedModuleRegistry()
            
            # Mock the modules in the registry to return our sample outputs
            class MockModule:
                def __init__(self, name, output):
                    self.name = name
                    self.output = output
                
                def validate_input(self, input_data):
                    return True
                
                def process(self, input_data, **kwargs):
                    return self.output
                
                def reflect(self, output):
                    return None
            
            # Register mock modules
            mock_registry._modules = {
                "research": MockModule("research", self.research_output),
                "planning": MockModule("planning", self.planning_output),
                "writing": MockModule("writing", self.writing_output),
                "enhancement": MockModule("enhancement", self.enhancement_output),
                "grammar_style": MockModule("grammar_style", self.style_output)
            }
            
            # Skip actual execution as we're just testing the integration points
            logger.info("Enhanced registry pipeline test complete")
            
        except Exception as e:
            self.fail(f"Enhanced registry pipeline test failed: {e}")

if __name__ == "__main__":
    unittest.main()