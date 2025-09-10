import unittest
import os
from datetime import datetime
from unittest.mock import patch, MagicMock
from core import registry, Source, ResearchOutput, OutlineSection, PlanningOutput, WritingOutput, EnhancementOutput, ReflectionOutput
from config import config_manager # Import config_manager

class TestModuleIntegration(unittest.TestCase):
    """Integration tests for the complete module pipeline."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.registry = registry
        # Set up a default config for testing
        os.environ["DEFAULT_LLM_PROVIDER"] = "openai"
        os.environ["OPENAI_API_KEY"] = "test-api-key"
        os.environ["OPENAI_MODEL_NAME"] = "gpt-3.5-turbo"
        os.environ["OPENAI_MAX_OUTPUT_TOKENS"] = "500"
        os.environ["OPENAI_MAX_CONTEXT_TOKENS"] = "4096"
        os.environ["DEFAULT_SEARCH_PROVIDER"] = "duckduckgo"
        # DuckDuckGo doesn't need an API key
        config_manager._load_config() # Reload config with test env vars

        # Mock LLM and search client for predictable results
        self.mock_llm_patch = patch('config.ChatOpenAI')
        self.mock_llm_class = self.mock_llm_patch.start()
        self.mock_llm_instance = MagicMock()
        self.mock_llm_class.return_value = self.mock_llm_instance
        self.mock_llm_instance.predict.return_value = "Mocked LLM response."

        self.mock_search_patch = patch('config.DuckDuckGoSearchAPIWrapper')
        self.mock_search_class = self.mock_search_patch.start()
        self.mock_search_instance = MagicMock()
        self.mock_search_class.return_value = self.mock_search_instance
        self.mock_search_instance.results.return_value = [
            {'title': 'Mock Source 1', 'link': 'http://mock1.com', 'snippet': 'Snippet from mock source 1.'},
            {'title': 'Mock Source 2', 'link': 'http://mock2.com', 'snippet': 'Snippet from mock source 2.'}
        ]
        
    def tearDown(self):
        """Clean up test fixtures."""
        self.mock_llm_patch.stop()
        self.mock_search_patch.stop()
        # Clear environment variables set for testing
        for key in ["DEFAULT_LLM_PROVIDER", "OPENAI_API_KEY", "OPENAI_MODEL_NAME",
                    "OPENAI_MAX_OUTPUT_TOKENS", "OPENAI_MAX_CONTEXT_TOKENS",
                    "DEFAULT_SEARCH_PROVIDER"]:  # Removed SERPER_API_KEY as it's no longer used
            if key in os.environ:
                del os.environ[key]
        config_manager._load_config() # Reload original config
        
    def test_full_pipeline(self):
        """Test the complete pipeline from research to enhancement."""
        
        # Define module-specific token budgets
        module_budgets = {
            "research": 400,
            "planning": 300,
            "writing": 1000,
            "enhancement": 600,
            "reflection": 250
        }

        # Test Research Module
        research_module = self.registry.get_module("research")
        research_query = "Impact of artificial intelligence on healthcare"
        
        self.assertTrue(research_module.validate_input(research_query))
        research_output = research_module.process(research_query, max_output_tokens=module_budgets["research"])
        
        self.assertIsInstance(research_output, ResearchOutput)
        self.assertTrue(len(research_output.sources) > 0)
        self.assertTrue(len(research_output.research_summary) > 0)
        
        research_reflection = research_module.reflect(research_output)
        self.assertIsInstance(research_reflection, ReflectionOutput)
        
        # Test Planning Module
        planning_module = self.registry.get_module("planning")
        
        self.assertTrue(planning_module.validate_input(research_output))
        planning_output = planning_module.process(research_output, max_output_tokens=module_budgets["planning"])
        
        self.assertIsInstance(planning_output, PlanningOutput)
        self.assertTrue(len(planning_output.outline) > 0)
        self.assertTrue(len(planning_output.section_source_map) > 0)
        
        planning_reflection = planning_module.reflect(planning_output)
        self.assertIsInstance(planning_reflection, ReflectionOutput)
        
        # Test Writing Module
        writing_module = self.registry.get_module("writing")
        
        self.assertTrue(writing_module.validate_input(planning_output))
        writing_output = writing_module.process(planning_output, max_output_tokens=module_budgets["writing"])
        
        self.assertIsInstance(writing_output, WritingOutput)
        self.assertTrue(len(writing_output.draft_text) > 0)
        self.assertTrue(len(writing_output.claimed_facts) > 0)
        self.assertTrue(len(writing_output.citation_map) > 0)
        
        writing_reflection = writing_module.reflect(writing_output)
        self.assertIsInstance(writing_reflection, ReflectionOutput)
        
        # Test Enhancement Module
        enhancement_module = self.registry.get_module("enhancement")
        
        self.assertTrue(enhancement_module.validate_input(writing_output))
        enhancement_output = enhancement_module.process(writing_output, max_output_tokens=module_budgets["enhancement"])
        
        self.assertIsInstance(enhancement_output, EnhancementOutput)
        self.assertTrue(len(enhancement_output.improved_text) > 0)
        self.assertTrue(len(enhancement_output.changes_log) > 0)
        
        enhancement_reflection = enhancement_module.reflect(enhancement_output)
        self.assertIsInstance(enhancement_reflection, ReflectionOutput)
        
    def test_reflection_module(self):
        """Test reflection module with different input types."""
        reflection_module = self.registry.get_module("reflection")
        
        # Test with ResearchOutput
        research_output = ResearchOutput(
            sources=[
                Source(
                    source_id="S1",
                    title="Test Source",
                    url="https://example.com",
                    snippet="Test snippet",
                    extraction_notes="Test notes",
                    date=datetime.now(),
                    confidence_score=0.8
                )
            ],
            research_summary=["Test summary"]
        )
        
        reflection = reflection_module.process(research_output, max_output_tokens=250)
        self.assertIsInstance(reflection, ReflectionOutput)
        self.assertTrue(0 <= reflection.score <= 10)
        self.assertTrue(0 <= reflection.confidence <= 1)
        
        # Test meta-reflection
        meta_reflection = reflection_module.reflect(reflection)
        self.assertIsInstance(meta_reflection, ReflectionOutput)
        self.assertTrue(0 <= meta_reflection.score <= 10)
        self.assertTrue(0 <= meta_reflection.confidence <= 1)
        
    def test_error_handling(self):
        """Test error handling in the pipeline."""
        research_module = self.registry.get_module("research")
        
        # Test invalid input
        with self.assertRaises(ValueError):
            research_module.process(None)
            
        # Test invalid module name
        with self.assertRaises(KeyError):
            self.registry.get_module("nonexistent")

if __name__ == '__main__':
    unittest.main()