import os
import sys
import unittest
from unittest.mock import patch, MagicMock
import tempfile
import shutil
from io import StringIO

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import config_manager, LLMConfig

class TestProviderConsistency(unittest.TestCase):
    def setUp(self):
        # Create a backup of the current config
        self.original_config = config_manager.config.__dict__.copy()
        # Create a temporary directory for test output
        self.test_dir = tempfile.mkdtemp()
        self.original_output_dir = "output"
        
    def tearDown(self):
        # Restore original config
        config_manager.config = LLMConfig(**self.original_config)
        # Remove the temporary directory
        shutil.rmtree(self.test_dir, ignore_errors=True)
        
    def test_openai_selection(self):
        """Test that selecting OpenAI properly updates the configuration"""
        # Mock environment variables
        with patch.dict('os.environ', {
            'OPENAI_API_KEY': 'test-key',
            'OPENAI_MODEL_NAME': 'gpt-3.5-turbo'
        }):
            # Update config to use OpenAI
            config_manager.update_config(
                provider="openai",
                model_name="gpt-3.5-turbo",
                api_key="test-key",
                api_base="https://api.openai.com/v1",
                additional_params={"temperature": 0.7}
            )
            
            # Verify the configuration was updated correctly
            self.assertEqual(config_manager.config.provider, "openai")
            self.assertEqual(config_manager.config.model_name, "gpt-3.5-turbo")
            self.assertEqual(config_manager.config.api_key, "test-key")
            self.assertEqual(config_manager.config.api_base, "https://api.openai.com/v1")
            
    def test_ollama_selection(self):
        """Test that selecting Ollama properly updates the configuration"""
        # Update config to use Ollama
        config_manager.update_config(
            provider="ollama",
            model_name="llama3.1:latest",
            api_base="http://localhost:11434",
            additional_params={"temperature": 0.7}
        )
        
        # Verify the configuration was updated correctly
        self.assertEqual(config_manager.config.provider, "ollama")
        self.assertEqual(config_manager.config.model_name, "llama3.1:latest")
        self.assertEqual(config_manager.config.api_base, "http://localhost:11434")
    
    def test_final_report_directory(self):
        """Test that final reports are saved to the correct directory"""
        from run import ensure_directory, FINAL_REPORT_DIR, sanitize_filename
        
        # Verify that the FINAL_REPORT_DIR constant is defined correctly
        self.assertEqual(FINAL_REPORT_DIR, os.path.join("output", "Final Report"))
        
        # Verify that the directory is created if it doesn't exist
        test_final_report_dir = os.path.join(self.test_dir, "Final Report")
        ensure_directory(test_final_report_dir)
        self.assertTrue(os.path.isdir(test_final_report_dir))
        
        # Test the sanitize_filename function
        test_query = "Test Topic: Special Characters?!"
        sanitized_filename = sanitize_filename(test_query)
        self.assertFalse(any(c in sanitized_filename for c in r'<>:"/\|?*'))
        
        # Verify final report path construction
        test_final_report_path = os.path.join(test_final_report_dir, f"{sanitized_filename}.md")
        self.assertTrue(test_final_report_path.endswith(".md"))
        self.assertTrue("Final Report" in test_final_report_path)

if __name__ == '__main__':
    unittest.main()