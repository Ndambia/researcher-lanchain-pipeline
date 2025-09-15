"""
Test module for the page management system.

This module provides simple tests to validate that the page management system
is functioning correctly by creating instances of the components and demonstrating
typical usage patterns.
"""

import unittest
from typing import Dict, List, Any
from page_management_system import (
    PageManagementService, LengthEstimator, BudgetAllocator,
    LengthConstraintEnforcer, ContentAdjuster, TokenService,
    ContextManager, integrate_with_pipeline
)


class MockPipeline:
    """Mock pipeline for testing integration."""
    
    def __init__(self):
        self.callbacks = {}
    
    def add_callback(self, phase: str, callback_fn: callable) -> None:
        """Add a callback for a pipeline phase."""
        if phase not in self.callbacks:
            self.callbacks[phase] = []
        self.callbacks[phase].append(callback_fn)
    
    def trigger_phase(self, phase: str, progress: float, data: Dict[str, Any]) -> None:
        """Trigger callbacks for a specific phase."""
        if phase in self.callbacks:
            for callback in self.callbacks[phase]:
                callback(phase, progress, data)


class TestPageManagementSystem(unittest.TestCase):
    """Test cases for the page management system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.context_manager = ContextManager()
        self.context_manager.update("config", {
            "document": {
                "target_pages": 10.0,
                "words_per_page": 350
            }
        })
        
        self.page_service = PageManagementService(
            words_per_page=350,
            format_settings={
                "font_size": 12,
                "line_spacing": 1.5
            }
        )
        self.page_service.initialize(self.context_manager)
        
        self.test_content_short = "This is a short paragraph for testing."
        self.test_content_medium = """
        # Test Document
        
        This is a test document with multiple paragraphs.
        
        ## Section 1
        
        Lorem ipsum dolor sit amet, consectetur adipiscing elit. Morbi 
        condimentum, ipsum sed pharetra condimentum, nibh nunc hendrerit 
        lorem, vitae elementum est nunc in nulla. Phasellus non posuere 
        risus, eu facilisis massa. Nunc ut molestie nulla, ac maximus leo. 
        Morbi finibus non dui vel maximus.
        
        ## Section 2
        
        Donec at tempus purus. Curabitur aliquam, nisl vitae laoreet 
        ultricies, tellus mauris efficitur arcu, vel imperdiet velit 
        nisl eu mauris. Ut eleifend dui at nisl tempus lobortis.
        """
        
        # Test outline
        self.test_outline = [
            {"title": "Introduction", "content_goals": ["Explain the topic", "Provide context"]},
            {"title": "Background", "content_goals": ["Discuss history", "Review literature"]},
            {"title": "Methodology", "content_goals": ["Describe approach", "Detail methods"]},
            {"title": "Results", "content_goals": ["Present findings", "Show data"]},
            {"title": "Discussion", "content_goals": ["Interpret results", "Compare to prior work"]},
            {"title": "Conclusion", "content_goals": ["Summarize", "Future directions"]}
        ]
    
    def test_length_estimation(self):
        """Test page length estimation functionality."""
        # Test with short content
        short_pages = self.page_service.estimate_length(self.test_content_short)
        self.assertLess(short_pages, 0.1, "Short content should be less than 0.1 pages")
        
        # Test with medium content
        medium_pages = self.page_service.estimate_length(self.test_content_medium)
        self.assertGreater(medium_pages, 0.2, "Medium content should be more than 0.2 pages")
        
        # Test word count
        word_count = self.page_service.length_estimator.count_words(self.test_content_medium)
        self.assertGreater(word_count, 100, "Medium content should have more than 100 words")
    
    def test_budget_allocation(self):
        """Test page budget allocation functionality."""
        # Allocate budgets for outline with 10 pages total
        allocations = self.page_service.allocate_budgets(self.test_outline, 10.0)
        
        # Check all sections have allocations
        self.assertEqual(len(allocations), len(self.test_outline), 
                         "Each section should have a page allocation")
        
        # Check total allocation is correct
        total_allocated = sum(allocations.values())
        self.assertAlmostEqual(total_allocated, 10.0, places=1, 
                             msg="Total allocation should be 10 pages")
        
        # Check introduction and conclusion are smaller than methodology and results
        intro_allocation = allocations.get("introduction", 0)
        conclusion_allocation = allocations.get("conclusion", 0)
        methodology_allocation = allocations.get("methodology", 0)
        results_allocation = allocations.get("results", 0)
        
        self.assertLess(intro_allocation, results_allocation, 
                        "Introduction should have fewer pages than Results")
        self.assertLess(conclusion_allocation, methodology_allocation, 
                        "Conclusion should have fewer pages than Methodology")
    
    def test_constraints_enforcement(self):
        """Test length constraint enforcement."""
        # Test content that's too short
        constraints = self.page_service.enforce_constraints(
            self.test_content_short, 
            allocated_pages=1.0, 
            tolerance=0.1
        )
        
        self.assertFalse(constraints["within_bounds"], 
                       "Short content should not meet constraints for 1 page")
        self.assertEqual(constraints["recommended_action"], "expand", 
                       "Short content should recommend expansion")
        
        # Generate constraints for a section
        prompt_constraints = self.page_service.generate_constraints("Introduction", 1.0)
        self.assertIn("constraint_text", prompt_constraints, 
                    "Should generate constraint text for prompts")
        self.assertIn("word_count", prompt_constraints, 
                    "Should include word count in constraints")
    
    def test_pipeline_integration(self):
        """Test integration with the pipeline."""
        # Create mock pipeline
        pipeline = MockPipeline()
        
        # Integrate page management
        integrate_with_pipeline(pipeline, self.context_manager)
        
        # Check callbacks were registered
        self.assertIn("planning", pipeline.callbacks, "Should register planning callback")
        self.assertIn("writing", pipeline.callbacks, "Should register writing callback")
        self.assertIn("enhancement", pipeline.callbacks, "Should register enhancement callback")
        
        # Set up outline in context
        self.context_manager.update("outline", self.test_outline)
        
        # Trigger planning phase
        pipeline.trigger_phase("planning", 0.8, {})
        
        # Check allocations were created
        page_mgmt = self.context_manager.get("page_management", {})
        self.assertIn("section_allocations", page_mgmt, 
                    "Should create section allocations during planning")
        
        # Trigger writing phase with a section
        writing_data = {
            "current_section": "Introduction",
            "llm_params": {}
        }
        pipeline.trigger_phase("writing", 0.5, writing_data)
        
        # Check constraints were added
        self.assertIn("constraints", writing_data["llm_params"], 
                    "Should add length constraints to LLM params")
    
    def test_content_adjustment(self):
        """Test content length adjustment."""
        # Test auto adjustment of content that's too short
        adjustment = self.page_service.adjust_content(
            self.test_content_short,
            target_pages=1.0
        )
        
        self.assertEqual(adjustment["action"], "expand", 
                       "Short content should trigger expand action")
        
        # Test document growth tracking
        document_parts = {
            "introduction": self.test_content_short,
            "body": self.test_content_medium
        }
        
        metrics = self.page_service.track_document_growth(document_parts)
        self.assertIn("total", metrics, "Should include total metrics")
        self.assertGreater(metrics["total"]["pages"], 0, 
                         "Total pages should be greater than 0")
        
        # Test length report generation
        report = self.page_service.generate_length_report(document_parts, 5.0)
        self.assertIn("recommendations", report, "Should include recommendations")
        self.assertIn("deviation", report, "Should include deviation from target")


if __name__ == "__main__":
    unittest.main()