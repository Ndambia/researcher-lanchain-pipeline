import unittest
from unittest.mock import MagicMock, patch
import json
import re
from datetime import datetime

from core import EnhancementOutput, StyleOutput
from grammar_style import GrammarStyleModule

class TestGrammarStyleModule(unittest.TestCase):
    """Tests for the Grammar and Style Module"""
    
    def setUp(self):
        """Set up test environment before each test"""
        self.module = GrammarStyleModule()
        
        # Create a mock EnhancementOutput for testing
        self.mock_enhancement_output = EnhancementOutput(
            improved_text="""
            This is an example text with several common issues. We've included contractions like can't and don't.
            
            The paragraph structure isn't ideal. This paragraph doesn't have a proper topic sentence.
            It's also written in first person which is often avoided in academic writing.
            
            Some sentences are written in passive voice. The rules were broken by the author.
            Clarity is impacted when passive constructions are overused.
            
            This final paragraph serves as a conclusion, but doesn't effectively summarize the key points.
            """,
            changes_log=[
                {"location": "P1", "original": "example", "improved": "sample", "reason": "More precise"}
            ],
            original_query="Testing grammar and style enforcement"
        )
    
    def test_load_style_rules(self):
        """Test loading style rules from templates"""
        # Test loading academic style
        academic_style = self.module.load_style_rules("academic")
        self.assertIn("paragraph_structure", academic_style)
        self.assertIn("grammar_rules", academic_style)
        self.assertTrue(academic_style["grammar_rules"].get("avoid_contractions", False))
        
        # Test loading business style
        business_style = self.module.load_style_rules("business")
        self.assertIn("paragraph_structure", business_style)
        self.assertFalse(business_style["grammar_rules"].get("avoid_first_person", True))
        
        # Test loading non-existent style (should return default)
        default_style = self.module.load_style_rules("nonexistent")
        self.assertEqual(default_style, self.module.style_templates["academic"])
    
    def test_check_paragraph_structure(self):
        """Test paragraph structure analysis"""
        text = """
        This is an introduction paragraph. It sets up the topic.
        
        This is the first body paragraph with some content.
        
        This is the second body paragraph with more details.
        
        This is a conclusion that summarizes the key points.
        """
        
        style_rules = self.module.load_style_rules("academic")
        structure_analysis = self.module.check_paragraph_structure(text, style_rules)
        
        self.assertEqual(structure_analysis["total_paragraphs"], 4)
        self.assertTrue(structure_analysis["has_intro"])
        self.assertTrue(structure_analysis["has_body"])
        self.assertTrue(structure_analysis["has_conclusion"])
        
        # Test with insufficient paragraphs
        short_text = "This is a single paragraph text without proper structure."
        short_analysis = self.module.check_paragraph_structure(short_text, style_rules)
        self.assertEqual(short_analysis["total_paragraphs"], 1)
        self.assertGreater(len(short_analysis["structure_issues"]), 0)
    
    def test_check_grammar(self):
        """Test grammar rule checking"""
        # Text with various grammar issues
        text = "I can't believe we don't use proper grammar. The rules are often broken by writers."
        
        # Test with academic style (avoid contractions, first person, allow passive)
        academic_rules = self.module.load_style_rules("academic")
        academic_issues = self.module.check_grammar(text, academic_rules)
        
        # Should find contractions and first person
        contraction_issues = [issue for issue in academic_issues if issue["type"] == "contraction"]
        first_person_issues = [issue for issue in academic_issues if issue["type"] == "first_person"]
        passive_issues = [issue for issue in academic_issues if issue["type"] == "passive_voice"]
        
        self.assertGreater(len(contraction_issues), 0)
        self.assertGreater(len(first_person_issues), 0)
        self.assertEqual(len(passive_issues), 0)  # Passive is allowed in academic
        
        # Test with business style (avoid passive)
        business_rules = self.module.load_style_rules("business")
        business_issues = self.module.check_grammar(text, business_rules)
        
        # Should find passive voice issues
        passive_issues = [issue for issue in business_issues if issue["type"] == "passive_voice"]
        self.assertGreater(len(passive_issues), 0)
    
    @patch('config_manager.get_llm')
    def test_process_method(self, mock_get_llm):
        """Test the full process method with a mock LLM"""
        # Mock the LLM predict method
        mock_llm = MagicMock()
        mock_llm.predict.return_value = """
        This is a properly structured academic text with clear paragraphs.
        
        The introduction establishes the topic and purpose. It provides necessary context for the reader.
        
        The body paragraph develops the main argument with evidence and analysis. The information is presented in a logical sequence to support the thesis statement.
        
        The conclusion summarizes the key findings and suggests implications for further research.
        """
        mock_get_llm.return_value = mock_llm
        
        # Process the mock enhancement output
        with patch('config_manager.config.max_output_tokens', 1000):
            with patch('config_manager.config.max_context_tokens', 4000):
                style_output = self.module.process(
                    self.mock_enhancement_output,
                    style="academic",
                    max_output_tokens=1000
                )
        
        # Verify output structure
        self.assertIsInstance(style_output, StyleOutput)
        self.assertTrue(hasattr(style_output, 'final_text'))
        self.assertTrue(hasattr(style_output, 'style_log'))
        self.assertTrue(hasattr(style_output, 'paragraph_structure'))
        self.assertTrue(hasattr(style_output, 'grammar_fixes'))
        self.assertEqual(style_output.original_query, self.mock_enhancement_output.original_query)
        
        # Verify the style log contains an entry
        self.assertGreater(len(style_output.style_log), 0)
        self.assertEqual(style_output.style_log[0]["style"], "academic")
    
    def test_validate_input(self):
        """Test input validation"""
        # Valid input
        self.assertTrue(self.module.validate_input(self.mock_enhancement_output))
        
        # Invalid input (not EnhancementOutput)
        invalid_input = "Not an EnhancementOutput"
        self.assertFalse(self.module.validate_input(invalid_input))
        
        # Missing original query
        incomplete_output = EnhancementOutput(
            improved_text="Some text",
            changes_log=[],
            original_query=""  # Empty query
        )
        self.assertFalse(self.module.validate_input(incomplete_output))
    
    @patch('config_manager.get_llm')
    def test_reflect_method(self, mock_get_llm):
        """Test the reflection method"""
        # Mock the LLM and process to get a StyleOutput
        mock_llm = MagicMock()
        mock_llm.predict.return_value = "Properly styled text."
        mock_get_llm.return_value = mock_llm
        
        with patch('config_manager.config.max_output_tokens', 1000):
            with patch('config_manager.config.max_context_tokens', 4000):
                style_output = StyleOutput(
                    final_text="This is the final text after style enforcement.",
                    style_log=[{"type": "style_application", "style": "academic"}],
                    paragraph_structure={"total_paragraphs": 3, "structure_issues": []},
                    grammar_fixes=[
                        {"type": "contraction", "original": "don't", "suggestion": "do not"},
                        {"type": "first_person", "original": "I", "suggestion": "The author"}
                    ],
                    original_query="Testing grammar and style enforcement"
                )
                
                reflection = self.module.reflect(style_output)
        
        # Check reflection output
        self.assertIsNotNone(reflection.score)
        self.assertGreater(len(reflection.strengths), 0)
        self.assertGreater(len(reflection.weaknesses), 0)
        
        # Score should be high with few issues
        self.assertGreater(reflection.score, 5)

if __name__ == '__main__':
    unittest.main()