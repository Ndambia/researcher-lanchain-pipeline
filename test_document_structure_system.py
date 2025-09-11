"""
Test module for the Document Structure System.

This module contains tests for verifying the functionality and integration
of the Document Structure System with the rest of the enhanced content generation pipeline.
"""

import unittest
from unittest.mock import MagicMock, patch
import os
import sys
import json

# Import the DocumentStructureService and related classes
from document_structure_system import (
    DocumentStructureService,
    TOCGenerator,
    HeadingManager,
    SectionNumberer,
    StructureTemplateManager,
    NavigationManager,
    CrossReferenceManager,
    DocumentStructure,
    DocumentSection,
    Heading,
    CrossReference,
    ContextManager,
    integrate_with_pipeline
)

class TestDocumentStructureSystem(unittest.TestCase):
    """Test cases for the Document Structure System."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.context_manager = ContextManager()
        self.service = DocumentStructureService(structure_template="academic_paper")
        self.service.initialize(self.context_manager)
        
        # Sample document content for testing
        self.sample_content = """# Sample Document
        
## Introduction

This is the introduction section.

## Methodology

This is the methodology section.

### Data Collection

Details about data collection.

### Analysis

Details about analysis.

## Results

This is the results section.

## Conclusion

This is the conclusion section.
        """
        
    def test_service_initialization(self):
        """Test that the service initializes correctly."""
        self.assertTrue(self.service.initialized)
        self.assertEqual(self.service.structure_template, "academic_paper")
        self.assertIsNotNone(self.service.template)
        
        # Verify context is set up
        doc_structure = self.context_manager.get("document_structure", {})
        self.assertEqual(doc_structure.get("template"), "academic_paper")
        
    def test_extract_headings(self):
        """Test extracting headings from document content."""
        headings = self.service.heading_manager.extract_headings(self.sample_content)
        
        # Verify headings
        self.assertEqual(len(headings), 7)
        self.assertEqual(headings[0].text, "Sample Document")
        self.assertEqual(headings[0].level, 1)
        self.assertEqual(headings[1].text, "Introduction")
        self.assertEqual(headings[1].level, 2)
        
        # Check deeper levels
        self.assertEqual(headings[3].text, "Data Collection")
        self.assertEqual(headings[3].level, 3)
        
    def test_section_numbering(self):
        """Test applying section numbers to headings."""
        headings = self.service.heading_manager.extract_headings(self.sample_content)
        numbered_headings = self.service.section_numberer.apply_section_numbers(headings)
        
        # Verify numbering
        self.assertEqual(numbered_headings[0].number, "1")  # Sample Document -> 1
        self.assertEqual(numbered_headings[1].number, "1.1")  # Introduction -> 1.1
        self.assertEqual(numbered_headings[2].number, "1.2")  # Methodology -> 1.2
        self.assertEqual(numbered_headings[3].number, "1.2.1")  # Data Collection -> 1.2.1
        self.assertEqual(numbered_headings[4].number, "1.2.2")  # Analysis -> 1.2.2
        
    def test_update_section_numbers(self):
        """Test updating section numbers in document content."""
        numbered_content = self.service.update_section_numbers(self.sample_content)
        
        # Verify section numbers were added
        self.assertIn("# 1 Sample Document", numbered_content)
        self.assertIn("## 1.1 Introduction", numbered_content)
        self.assertIn("## 1.2 Methodology", numbered_content)
        self.assertIn("### 1.2.1 Data Collection", numbered_content)
        
    def test_generate_toc(self):
        """Test generating table of contents."""
        toc = self.service.generate_toc(self.sample_content)
        
        # Verify TOC
        self.assertIn("# Table of Contents", toc)
        self.assertIn("- [Sample Document](#sample-document)", toc)
        self.assertIn("    - [Introduction](#introduction)", toc)
        self.assertIn("    - [Methodology](#methodology)", toc)
        self.assertIn("        - [Data Collection](#data-collection)", toc)
        
        # Test with numbered headings
        numbered_content = self.service.update_section_numbers(self.sample_content)
        numbered_toc = self.service.generate_toc(numbered_content)
        
        # Verify numbered TOC
        self.assertIn("- [1 Sample Document](#sample-document)", numbered_toc)
        self.assertIn("    - [1.1 Introduction](#introduction)", numbered_toc)
        
    def test_insert_toc(self):
        """Test inserting table of contents into document."""
        # Add TOC placeholder
        content_with_placeholder = "# Sample Document\n\n[TOC]\n\n## Introduction"
        result = self.service.insert_toc(content_with_placeholder)
        
        # Verify TOC was inserted at placeholder
        self.assertIn("# Table of Contents", result)
        self.assertNotIn("[TOC]", result)
        
        # Test inserting after title
        result = self.service.insert_toc(self.sample_content)
        lines = result.split("\n")
        
        # Find title and TOC
        title_index = -1
        toc_index = -1
        for i, line in enumerate(lines):
            if line.strip() == "# Sample Document":
                title_index = i
            if line.strip() == "# Table of Contents":
                toc_index = i
                
        # Verify TOC is after title
        self.assertGreater(toc_index, title_index)
        
    def test_generate_structure(self):
        """Test generating document structure from template."""
        title = "Research Paper Title"
        research_questions = ["Question 1?", "Question 2?"]
        
        structure = self.service.generate_structure(title, research_questions)
        
        # Verify structure
        self.assertEqual(structure.title, title)
        self.assertEqual(structure.research_questions, research_questions)
        self.assertGreaterEqual(len(structure.sections), 7)  # At least 7 sections in academic paper
        
        # Verify introduction has research questions subsection
        intro_section = structure.find_section_by_title("Introduction")
        self.assertIsNotNone(intro_section)
        self.assertTrue(any(s.title == "Research Questions" for s in intro_section.subsections))
        
    def test_validate_structure(self):
        """Test validating document structure."""
        # Create content missing required sections
        incomplete_content = """# Sample Document
        
## Introduction

This is the introduction.

## Background

Some background information.
        """
        
        validation = self.service.validate_structure(incomplete_content)
        
        # Verify validation results
        self.assertFalse(validation["valid"])
        self.assertTrue(any(i["type"] == "missing_sections" for i in validation["issues"]))
        
        # Test with valid structure
        validation = self.service.validate_structure(self.sample_content)
        self.assertFalse(validation["valid"])  # Still invalid because it's missing some required sections
        
        # Create complete content with all required sections
        complete_content = """# Sample Document
        
## Introduction

This is the introduction.

## Methodology

This is the methodology.

## Results

This is the results.

## Conclusion

This is the conclusion.
        """
        
        validation = self.service.validate_structure(complete_content)
        self.assertTrue(validation["valid"])
        
    def test_cross_references(self):
        """Test cross-reference functionality."""
        # Register some references
        ref1 = self.service.register_cross_reference("section", "intro", "Introduction", "1.1")
        ref2 = self.service.register_cross_reference("figure", "fig1", "Sample Figure", "1")
        
        # Create content with reference placeholders
        content_with_refs = """# Sample Document

See {{ref:section:intro}} for more information.

As shown in {{ref:figure:fig1}}, the results are significant.
        """
        
        processed_content = self.service.process_cross_references(content_with_refs)
        
        # Verify references were replaced
        self.assertIn("See [Section 1.1: Introduction](#intro) for more information", processed_content)
        self.assertIn("As shown in [Figure 1: Sample Figure](#fig1), the results are significant", processed_content)
        
    def test_optimize_structure(self):
        """Test structure optimization function."""
        # Create content with imbalanced sections
        imbalanced_content = """# Sample Document
        
## Introduction

This is a very short introduction.

## Methodology

This is a very long methodology section with lots of details.
This section goes on and on with many paragraphs.
It has multiple subsections and lots of content.
This section goes on and on with many paragraphs.
It has multiple subsections and lots of content.
This section goes on and on with many paragraphs.
It has multiple subsections and lots of content.
This section goes on and on with many paragraphs.
It has multiple subsections and lots of content.

## Results

This is a short results section.

## Conclusion

This is the conclusion.
        """
        
        optimization = self.service.optimize_structure(imbalanced_content)
        
        # Verify optimization suggestions
        self.assertGreaterEqual(len(optimization["suggestions"]), 1)
        
        # Check for specific suggestion types
        suggestion_types = [s["type"] for s in optimization["suggestions"]]
        self.assertTrue("short_section" in suggestion_types or "long_section" in suggestion_types)
        
    def test_add_navigation_aids(self):
        """Test adding navigation links to document."""
        content_with_nav = self.service.add_navigation_aids(self.sample_content)
        
        # Verify navigation links were added
        self.assertIn("[Back to Top](#table-of-contents)", content_with_nav)
        self.assertIn("[Next:", content_with_nav)
        self.assertIn("[Previous:", content_with_nav)
        self.assertIn("<div class='nav-links'>", content_with_nav)
        
    def test_integration_with_pipeline(self):
        """Test integration with the content generation pipeline."""
        # Create mock pipeline
        mock_pipeline = MagicMock()
        mock_pipeline.add_callback = MagicMock()
        
        # Integrate with pipeline
        integrate_with_pipeline(mock_pipeline, self.context_manager)
        
        # Verify callbacks were registered
        self.assertEqual(mock_pipeline.add_callback.call_count, 4)
        
        # Check callback phases
        callback_phases = [args[0] for args, _ in mock_pipeline.add_callback.call_args_list]
        self.assertIn("planning", callback_phases)
        self.assertIn("writing", callback_phases)
        self.assertIn("enhancement", callback_phases)
        self.assertIn("validation", callback_phases)
        
    def test_extract_document_structure(self):
        """Test extracting document structure from content."""
        structure = self.service.extract_document_structure(self.sample_content)
        
        # Verify extracted structure
        self.assertEqual(structure.title, "Sample Document")
        self.assertEqual(len(structure.sections), 4)  # Introduction, Methodology, Results, Conclusion
        
        # Check for subsections
        methodology = structure.find_section_by_title("Methodology")
        self.assertIsNotNone(methodology)
        self.assertEqual(len(methodology.subsections), 2)  # Data Collection, Analysis
        
if __name__ == "__main__":
    unittest.main()