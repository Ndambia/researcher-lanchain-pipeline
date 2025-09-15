import unittest
from unittest.mock import Mock, patch, MagicMock
import json
from enhanced_core import (
    validate_content_length,
    estimate_tokens,
    EnhancedModuleRegistry,
    finalize_enhanced_document
)

class TestDocumentLength(unittest.TestCase):
    def setUp(self):
        self.config = {
            "additional_params": {
                "length_validation": {
                    "enabled": True,
                    "target_pages": 33,
                    "min_tokens_per_page": 650,
                    "max_tokens_per_page": 750
                }
            },
            "document_structure": {
                "formatting": {
                    "page_size": {
                        "words_per_page": 500,
                        "tokens_per_word": 1.3
                    }
                }
            },
            "max_output_tokens": 8000
        }

    def test_validate_content_length(self):
        # Test content that meets requirements (33 pages)
        content = " ".join(["word"] * (500 * 33))  # 33 pages worth of content
        is_valid, metrics = validate_content_length(content, self.config)
        self.assertTrue(is_valid)
        self.assertAlmostEqual(metrics["estimated_pages"], 33, delta=0.5)

        # Test content that's too short
        content = " ".join(["word"] * (500 * 20))  # Only 20 pages
        is_valid, metrics = validate_content_length(content, self.config)
        self.assertFalse(is_valid)
        self.assertLess(metrics["estimated_pages"], 33)

    def test_estimate_tokens(self):
        # Test token estimation
        content = "This is a test sentence with ten words total."
        tokens = estimate_tokens(content)
        self.assertAlmostEqual(tokens, 10 * 1.3, delta=1)  # 10 words * 1.3 tokens/word

    @patch('enhanced_core.Module')
    def test_pipeline_length_preservation(self, MockModule):
        registry = EnhancedModuleRegistry()
        
        # Mock module that initially returns short content then correct length
        mock_module = MockModule()
        short_output = Mock()
        short_output.draft_text = " ".join(["word"] * (500 * 20))  # 20 pages
        
        full_output = Mock()
        full_output.draft_text = " ".join(["word"] * (500 * 33))  # 33 pages
        
        mock_module.process.side_effect = [short_output, full_output]
        mock_module.validate_input.return_value = True
        mock_module.reflect.return_value = {}
        
        # Mock the registry's get_module to return our mock
        registry.get_module = Mock(return_value=mock_module)
        
        # Execute pipeline with test input
        test_input = "Test research topic"
        module_budgets = {
            "research": 5000,
            "planning": 6000,
            "writing": 8000,
            "enhancement": 7000,
            "grammar_style": 6000
        }
        
        # Patch file operations
        with patch('builtins.open', MagicMock()):
            with patch('json.load', return_value=self.config):
                results = registry.execute_enhanced_pipeline(test_input, module_budgets)
        
        # Verify module was called multiple times due to length checks
        self.assertTrue(mock_module.process.call_count >= 2)

    def test_finalize_document_length(self):
        # Mock context manager
        context_manager = Mock()
        context_manager.get.side_effect = lambda key, default=None: {
            "document_content": " ".join(["word"] * (500 * 33)),  # 33 pages
            "document_structure": {"title": "Test Document"}
        }.get(key, default)
        
        # Mock document service
        mock_service = Mock()
        mock_service.generate_complete_document.return_value = " ".join(["word"] * (500 * 33))
        context_manager.get_document_structure_service.return_value = mock_service
        
        # Test finalization with correct length
        with patch('builtins.open', MagicMock()):
            with patch('json.load', return_value=self.config):
                result = finalize_enhanced_document({}, context_manager)
        
        self.assertTrue(result["validation_passed"])
        self.assertAlmostEqual(result["metrics"]["estimated_pages"], 33, delta=0.5)

if __name__ == '__main__':
    unittest.main()