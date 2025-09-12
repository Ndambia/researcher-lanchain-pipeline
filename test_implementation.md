# Testing Implementation for Document Structure Fixes

This document outlines the testing approach to verify the fixes implemented for the document structure validation failures.

## Test Strategy

We'll use a multi-level testing approach to ensure all components work correctly:

1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test how components work together
3. **End-to-End Tests**: Test the entire pipeline with real documents

## Unit Tests

### 1. Section Formatter Tests

Create a test file `test_section_formatter.py` with the following tests:

```python
import unittest
from section_formatter import SectionFormatter
from document_structure_system import Heading, HeadingManager

class TestSectionFormatter(unittest.TestCase):
    """Tests for the SectionFormatter class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.formatter = SectionFormatter()
        self.heading_manager = HeadingManager()
        
    def test_apply_numbering_scheme_hierarchical(self):
        """Test applying hierarchical numbering scheme."""
        # Create test headings
        headings = [
            Heading(text="First Section", level=1, line=0),
            Heading(text="Subsection A", level=2, line=2),
            Heading(text="Subsection B", level=2, line=4),
            Heading(text="Deeper Level", level=3, line=6),
            Heading(text="Second Section", level=1, line=8),
            Heading(text="Another Subsection", level=2, line=10)
        ]
        
        # Apply hierarchical numbering
        self.formatter.set_style_config({"numbering_scheme": "hierarchical"})
        numbered_headings = self.formatter.apply_numbering_scheme(headings)
        
        # Verify numbering
        self.assertEqual(numbered_headings[0].number, "1")
        self.assertEqual(numbered_headings[1].number, "1.1")
        self.assertEqual(numbered_headings[2].number, "1.2")
        self.assertEqual(numbered_headings[3].number, "1.2.1")
        self.assertEqual(numbered_headings[4].number, "2")
        self.assertEqual(numbered_headings[5].number, "2.1")
        
    def test_update_section_numbers(self):
        """Test updating section numbers in a document."""
        # Create test document
        doc_content = """# First Section
        
        Content here.
        
        ## Subsection A
        
        More content.
        
        ## Subsection B
        
        Even more content.
        
        ### Deeper Level
        
        Deep content.
        
        # Second Section
        
        New section content.
        
        ## Another Subsection
        
        Final content.
        """
        
        # Update section numbers
        updated_content = self.formatter.update_section_numbers(doc_content, True)
        
        # Verify numbering in content
        self.assertIn("# 1 First Section", updated_content)
        self.assertIn("## 1.1 Subsection A", updated_content)
        self.assertIn("## 1.2 Subsection B", updated_content)
        self.assertIn("### 1.2.1 Deeper Level", updated_content)
        self.assertIn("# 2 Second Section", updated_content)
        self.assertIn("## 2.1 Another Subsection", updated_content)
        
    def test_validate_section_numbering(self):
        """Test validating section numbering in a document."""
        # Create test document with proper numbering
        doc_content = """# 1 First Section
        
        Content here.
        
        ## 1.1 Subsection A
        
        More content.
        
        ## 1.2 Subsection B
        
        Even more content.
        
        # 2 Second Section
        
        New section content.
        """
        
        # Validate numbering
        validation = self.formatter.validate_section_numbering(doc_content)
        
        # Verify validation results
        self.assertTrue(validation["has_numbered_headings"])
        self.assertTrue(validation["has_hierarchical_numbering"])
        self.assertTrue(validation["has_valid_hierarchy"])
```

### 2. Executive Summary Manager Tests

Create a test file `test_executive_summary_manager.py` with the following tests:

```python
import unittest
from executive_summary_manager import ExecutiveSummaryManager

class TestExecutiveSummaryManager(unittest.TestCase):
    """Tests for the ExecutiveSummaryManager class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = ExecutiveSummaryManager()
        
    def test_generate_default_executive_summary(self):
        """Test generating a default executive summary."""
        # Create test document
        doc_content = """# Test Document
        
        # Introduction
        
        This document explores an important topic. The purpose of this study is to investigate the effects.
        
        # Methodology
        
        We used various methods to collect and analyze data. The approach involved surveys and interviews.
        
        # Results
        
        The results indicate significant findings in several areas. We discovered important patterns.
        
        # Conclusion
        
        In conclusion, this study provides valuable insights. We recommend further research.
        """
        
        # Generate summary
        summary = self.manager.generate_default_executive_summary(doc_content, "Test Document")
        
        # Verify summary contains required elements
        self.assertIn("# Executive Summary", summary)
        self.assertIn("purpose", summary.lower())
        self.assertIn("method", summary.lower())
        self.assertIn("finding", summary.lower())
        self.assertIn("conclusion", summary.lower())
        
    def test_has_executive_summary(self):
        """Test checking if a document has an executive summary."""
        # Create test document with summary
        doc_with_summary = """# Test Document
        
        # Executive Summary
        
        The purpose of this study is to investigate effects. We used methods including surveys. 
        The findings indicate significant results. In conclusion, this study provides insights.
        
        # Introduction
        
        Content here.
        """
        
        # Create test document without summary
        doc_without_summary = """# Test Document
        
        # Introduction
        
        Content here.
        """
        
        # Check documents
        with_summary_result = self.manager.has_executive_summary(doc_with_summary)
        without_summary_result = self.manager.has_executive_summary(doc_without_summary)
        
        # Verify results
        self.assertTrue(with_summary_result["has_summary_header"])
        self.assertTrue(with_summary_result["has_purpose"])
        self.assertTrue(with_summary_result["has_methods"])
        self.assertTrue(with_summary_result["has_findings"])
        self.assertTrue(with_summary_result["has_conclusions"])
        
        self.assertFalse(without_summary_result["has_summary_header"])
        
    def test_insert_or_create_executive_summary(self):
        """Test inserting or creating an executive summary."""
        # Create test document without summary
        doc_without_summary = """# Test Document
        
        # Introduction
        
        Content here.
        """
        
        # Insert summary
        result = self.manager.insert_or_create_executive_summary(doc_without_summary, "Test Document")
        
        # Verify summary was added
        self.assertIn("# Executive Summary", result)
        self.assertTrue("# Introduction" in result)
        
        # Verify summary appears before introduction
        summary_pos = result.find("# Executive Summary")
        intro_pos = result.find("# Introduction")
        self.assertLess(summary_pos, intro_pos)
```

### 3. Template Manager Tests

Create a test file `test_enhanced_structure_template_manager.py` with the following tests:

```python
import unittest
from enhanced_structure_template_manager import EnhancedStructureTemplateManager

class TestEnhancedStructureTemplateManager(unittest.TestCase):
    """Tests for the EnhancedStructureTemplateManager class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.manager = EnhancedStructureTemplateManager()
        
    def test_validate_template_application(self):
        """Test validating template application."""
        # Create test document with all required sections
        complete_doc = """# Test Document
        
        # Executive Summary
        
        Summary content.
        
        # Introduction
        
        Introduction content.
        
        # Methodology
        
        Methodology content.
        
        # Results
        
        Results content.
        
        # Discussion
        
        Discussion content.
        
        # Conclusion
        
        Conclusion content.
        
        # References
        
        References content.
        """
        
        # Create test document with missing sections
        incomplete_doc = """# Test Document
        
        # Introduction
        
        Introduction content.
        
        # Results
        
        Results content.
        """
        
        # Validate documents
        complete_validation = self.manager.validate_template_application(complete_doc, "comprehensive_report")
        incomplete_validation = self.manager.validate_template_application(incomplete_doc, "comprehensive_report")
        
        # Verify results
        self.assertTrue(complete_validation["valid"])
        self.assertFalse(incomplete_validation["valid"])
        self.assertIn("Methodology", incomplete_validation["missing_sections"])
        self.assertIn("Discussion", incomplete_validation["missing_sections"])
        self.assertIn("Conclusion", incomplete_validation["missing_sections"])
        self.assertIn("References", incomplete_validation["missing_sections"])
        
    def test_enforce_template_structure(self):
        """Test enforcing template structure."""
        # Create test document with missing sections
        incomplete_doc = """# Test Document
        
        # Introduction
        
        Introduction content.
        
        # Results
        
        Results content.
        """
        
        # Enforce template
        enforced_doc = self.manager.enforce_template_structure(incomplete_doc, "comprehensive_report")
        
        # Verify missing sections were added
        self.assertIn("# Methodology", enforced_doc)
        self.assertIn("# Discussion", enforced_doc)
        self.assertIn("# Conclusion", enforced_doc)
        self.assertIn("# References", enforced_doc)
```

## Integration Tests

Create a test file `test_enhanced_document_integration.py` with the following tests:

```python
import unittest
from unittest.mock import MagicMock
from enhanced_document_structure_system import EnhancedDocumentStructureService
from document_structure_system import ContextManager

class TestEnhancedDocumentIntegration(unittest.TestCase):
    """Integration tests for the enhanced document structure system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.service = EnhancedDocumentStructureService(structure_template="comprehensive_report")
        self.context = ContextManager()
        self.service.initialize(self.context)
        
    def test_generate_complete_document(self):
        """Test generating a complete document."""
        # Set up test metadata
        metadata = {
            "authors": ["Test Author"],
            "date": "2025-09-12",
            "institution": "Test Institution"
        }
        
        # Generate document
        doc = self.service.generate_complete_document("Test Document", metadata)
        
        # Validate document structure
        validation = self.service.validate_structure(doc)
        
        # Verify document is valid
        self.assertTrue(validation["valid"])
        self.assertTrue(validation["title_page"]["valid"])
        self.assertTrue(validation["section_formatting"]["has_hierarchical_numbering"])
        
        # Verify required sections are present
        self.assertIn("# Executive Summary", doc)
        self.assertIn("# Introduction", doc)
        self.assertIn("# Methodology", doc)
        self.assertIn("# Results", doc)
        self.assertIn("# Discussion", doc)
        self.assertIn("# Conclusion", doc)
        self.assertIn("# References", doc)
        
    def test_pipeline_integration(self):
        """Test integration with the pipeline."""
        # Create mock pipeline
        pipeline = MagicMock()
        callbacks = {}
        
        def add_callback(phase, callback):
            callbacks[phase] = callback
            
        pipeline.add_callback = add_callback
        
        # Set up context
        self.context.update("topic", {"title": "Test Document"})
        self.context.update("metadata", {"authors": ["Test Author"]})
        
        # Create document with missing structure
        doc_content = "# Test Document\n\nContent here."
        self.context.update("document_content", doc_content)
        
        # Mock pipeline integration
        from enhanced_document_structure_system import enhanced_integrate_with_pipeline
        enhanced_integrate_with_pipeline(pipeline, self.context)
        
        # Simulate pipeline phases
        data = {}
        
        # Planning phase
        callbacks["planning"]("planning", 0.8, data)
        
        # Ensure structure was generated
        self.assertIn("structure", self.context.get("document_structure", {}))
        
        # Enhancement phase
        callbacks["enhancement"]("enhancement", 0.1, data)
        callbacks["enhancement"]("enhancement", 0.3, data)
        callbacks["enhancement"]("enhancement", 0.5, data)
        callbacks["enhancement"]("enhancement", 0.6, data)
        callbacks["enhancement"]("enhancement", 0.7, data)
        callbacks["enhancement"]("enhancement", 0.8, data)
        callbacks["enhancement"]("enhancement", 0.9, data)
        
        # Ensure document was enhanced
        enhanced_doc = self.context.get("document_content", "")
        self.assertNotEqual(enhanced_doc, doc_content)
        
        # Validation phase
        callbacks["validation"]("validation", 0.5, data)
        
        # Ensure validation was performed
        validation = self.context.get("document_structure", {}).get("validation", {})
        self.assertIsNotNone(validation)
```

## End-to-End Tests

Create a test file `test_enhanced_document_pipeline.py` with the following tests:

```python
import unittest
import os
import shutil
from enhanced_document_structure_system import EnhancedDocumentStructureService
from document_structure_system import ContextManager

class TestEnhancedDocumentPipeline(unittest.TestCase):
    """End-to-end tests for the enhanced document pipeline."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment."""
        # Create test directory
        os.makedirs("output/test_enhanced_pipeline", exist_ok=True)
        
    @classmethod
    def tearDownClass(cls):
        """Clean up test environment."""
        # Remove test directory
        if os.path.exists("output/test_enhanced_pipeline"):
            shutil.rmtree("output/test_enhanced_pipeline")
            
    def test_end_to_end_pipeline(self):
        """Test the complete document pipeline."""
        # Create service and context
        service = EnhancedDocumentStructureService(structure_template="comprehensive_report")
        context = ContextManager()
        service.initialize(context)
        
        # Set up test data
        context.update("topic", {
            "title": "Enhanced Pipeline Test",
            "research_questions": ["How effective is the enhanced pipeline?"]
        })
        
        context.update("metadata", {
            "authors": ["Test Author"],
            "date": "2025-09-12",
            "institution": "Test Institution"
        })
        
        # Create initial document with issues
        initial_doc = """# Enhanced Pipeline Test
        
        This is a test document with structural issues.
        
        # Some Results
        
        Here are some results without proper structure.
        
        # Partial Conclusion
        
        This conclusion is not properly structured.
        """
        
        context.update("document_content", initial_doc)
        
        # Save original document
        with open("output/test_enhanced_pipeline/original.md", "w") as f:
            f.write(initial_doc)
            
        # Process through pipeline phases
        
        # 1. Planning phase
        # Generate structure
        structure = service.template_manager.create_comprehensive_structure(
            "Enhanced Pipeline Test", ["How effective is the enhanced pipeline?"]
        )
        context.update("document_structure", {"structure": structure.to_dict(), "template": "comprehensive_report"})
        
        # 2. Enhancement phase
        # Format section headings
        doc_content = context.get("document_content", "")
        doc_content = service.format_section_headings(doc_content, "hierarchical")
        
        # Update section numbers
        doc_content = service.section_formatter.update_section_numbers(doc_content, True)
        
        # Add executive summary
        doc_content = service.executive_summary_manager.insert_or_create_executive_summary(
            doc_content, "Enhanced Pipeline Test", "comprehensive"
        )
        
        # Apply template structure
        doc_content = service.apply_template(doc_content)
        
        # Generate and insert TOC
        toc = service.generate_enhanced_toc(doc_content)
        doc_content = service.insert_enhanced_toc(doc_content, toc)
        
        # Update document
        context.update("document_content", doc_content)
        
        # 3. Validation phase
        # Validate final document
        validation = service.validate_structure(doc_content)
        context.update("document_structure", {"validation": validation})
        
        # Create validation report
        report = service.create_validation_report(doc_content, "output/test_enhanced_pipeline/validation_report.txt")
        
        # Create comparison report
        comparison = service.generate_structure_comparison(
            initial_doc, doc_content, "output/test_enhanced_pipeline/comparison_report.txt"
        )
        
        # Save enhanced document
        with open("output/test_enhanced_pipeline/enhanced.md", "w") as f:
            f.write(doc_content)
            
        # Verify results
        self.assertTrue(validation["valid"])
        self.assertTrue(os.path.exists("output/test_enhanced_pipeline/validation_report.txt"))
        self.assertTrue(os.path.exists("output/test_enhanced_pipeline/comparison_report.txt"))
        
        # Verify specific improvements
        self.assertIn("hierarchical_numbering", validation["section_formatting"])
        self.assertTrue(validation["section_formatting"]["has_hierarchical_numbering"])
        
        self.assertIn("executive_summary", validation)
        self.assertTrue(validation["executive_summary"]["has_summary_header"])
        self.assertTrue(validation["executive_summary"]["has_purpose"])
        
        self.assertIn("template", validation)
        self.assertTrue(validation["template"]["valid"])
        self.assertEqual(len(validation["template"]["missing_sections"]), 0)
```

## Test Execution Plan

1. Run unit tests first to verify individual components:
   ```
   python -m unittest test_section_formatter.py
   python -m unittest test_executive_summary_manager.py
   python -m unittest test_enhanced_structure_template_manager.py
   ```

2. Run integration tests to verify component interactions:
   ```
   python -m unittest test_enhanced_document_integration.py
   ```

3. Run end-to-end tests to verify the entire pipeline:
   ```
   python -m unittest test_enhanced_document_pipeline.py
   ```

4. Create a test runner script to execute all tests in sequence:
   ```python
   import unittest

   # Discover and run all tests
   test_suite = unittest.defaultTestLoader.discover('.', pattern='test_*.py')
   test_runner = unittest.TextTestRunner(verbosity=2)
   test_runner.run(test_suite)
   ```

## Expected Test Results

All tests should pass, demonstrating that:

1. Hierarchical section numbering is correctly applied and validated
2. Executive summaries are properly generated, inserted, and validated
3. The comprehensive report template is correctly applied to documents
4. Required sections are added to documents when missing
5. The pipeline integration properly enhances document structure
6. End-to-end processing produces valid documents with all required components

The test results should confirm that all the validation failures identified in the initial analysis have been addressed by our implementation.