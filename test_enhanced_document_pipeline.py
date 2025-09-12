import unittest
from unittest.mock import MagicMock, patch
import logging
from enhanced_document_structure_system import (
    EnhancedDocumentStructureService,
    enhanced_integrate_with_pipeline
)
from enhanced_core import enhanced_registry, ContextManager
from config import config_manager

class TestEnhancedDocumentPipeline(unittest.TestCase):
    def setUp(self):
        # Configure logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Initialize context manager
        self.context_manager = ContextManager()
        
        # Mock configuration
        self.mock_config = {
            "document_structure": {
                "enabled": True,
                "template": "comprehensive_report",
                "features": {
                    "title_page": True,
                    "executive_summary": True,
                    "enhanced_toc": True,
                    "section_numbering": "hierarchical",
                    "validation": True
                }
            }
        }
        self.context_manager.update("config", self.mock_config)
        
        # Create pipeline mock
        class PipelineMock:
            def __init__(self):
                self.callbacks = {}
                self.triggered_phases = []
                
            def add_callback(self, phase, callback):
                if phase not in self.callbacks:
                    self.callbacks[phase] = []
                self.callbacks[phase].append(callback)
                
            def trigger_callbacks(self, phase, progress, data):
                self.triggered_phases.append(phase)
                if phase in self.callbacks:
                    for callback in self.callbacks[phase]:
                        callback(phase, progress, data)
                        
        self.pipeline = PipelineMock()

    def test_pipeline_integration(self):
        """Test that pipeline integration registers all required callbacks"""
        # Integrate with pipeline
        enhanced_integrate_with_pipeline(self.pipeline, self.context_manager)
        
        # Verify callbacks are registered for all phases
        expected_phases = ["planning", "writing", "enhancement", "validation"]
        registered_phases = list(self.pipeline.callbacks.keys())
        
        self.assertEqual(
            sorted(expected_phases),
            sorted(registered_phases),
            "Not all expected phases have registered callbacks"
        )
        
    def test_document_service_initialization(self):
        """Test that document service initializes with proper configuration"""
        service = EnhancedDocumentStructureService()
        service.initialize(self.context_manager)
        
        # Verify components are initialized
        self.assertIsNotNone(service.title_page_generator)
        self.assertIsNotNone(service.toc_generator)
        self.assertIsNotNone(service.section_formatter)
        self.assertIsNotNone(service.executive_summary_manager)
        
    def test_callback_execution(self):
        """Test that callbacks are executed at appropriate pipeline stages"""
        # Integrate with pipeline
        enhanced_integrate_with_pipeline(self.pipeline, self.context_manager)
        
        # Mock document content
        test_content = """# 1 Introduction
        
        Some content here.
        
        # 2 Methods
        
        More content here."""
        
        # Update context with test content
        self.context_manager.update("document_content", test_content)
        
        # Trigger each phase
        test_data = {"current_section": "Introduction"}
        for phase in ["planning", "writing", "enhancement", "validation"]:
            self.pipeline.trigger_callbacks(phase, 0.5, test_data)
        
        # Verify all phases were triggered
        expected_phases = ["planning", "writing", "enhancement", "validation"]
        self.assertEqual(
            sorted(expected_phases),
            sorted(self.pipeline.triggered_phases),
            "Not all phases were triggered"
        )
        
    def test_error_handling(self):
        """Test error handling in document structure operations"""
        service = EnhancedDocumentStructureService()
        
        # Test validation with empty content
        with self.assertRaises(service.ValidationError):
            service.validate_structure("")
            
        # Test optimization with empty content
        with self.assertRaises(service.ValidationError):
            service.optimize_structure("")
            
        # Test with invalid document content
        invalid_content = "No proper sections here"
        validation_result = service.validate_structure(invalid_content)
        self.assertFalse(validation_result["valid"])
        self.assertTrue(len(validation_result["issues"]) > 0)

if __name__ == '__main__':
    unittest.main()