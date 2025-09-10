"""
Test script to verify OpenAI and local LLM integration.
This script tests both OpenAI (including GPT-4o) and local LLM configurations.
"""

import os
from dotenv import load_dotenv
from config import config_manager
from llm_server import server_manager
import sys

def main():
    # Load environment variables
    load_dotenv()
    
    # Display current configuration
    print("Current LLM Configuration:")
    print(f"- Provider: {config_manager.config.provider}")
    print(f"- Model: {config_manager.config.model_name}")
    print(f"- API Base: {config_manager.config.api_base}")
    print(f"- Max Output Tokens: {config_manager.config.max_output_tokens}")
    print(f"- Max Context Tokens: {config_manager.config.max_context_tokens}")
    
    # Test command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "openai":
            # Test with OpenAI configuration
            model_name = sys.argv[2] if len(sys.argv) > 2 else "gpt-3.5-turbo"
            test_openai_config(model_name)
        elif sys.argv[1] == "local":
            # Test with local LLM configuration
            test_local_config()
        elif sys.argv[1] == "ollama":
            # Test with Ollama configuration
            model_name = sys.argv[2] if len(sys.argv) > 2 else "llama3.1:latest"
            test_ollama_config(model_name)
        else:
            print(f"Unknown command: {sys.argv[1]}")
            print("Usage: python test_llm_integration.py [openai|local|ollama] [model_name]")
    else:
        # Test current configuration
        test_current_config()

def test_current_config():
    """Test the current configuration."""
    print("\n=== Testing Current Configuration ===")
    
    try:
        # Get LLM instance
        llm = config_manager.get_llm()
        print(f"Successfully created LLM instance with {config_manager.config.provider} provider")
        
        # Test a simple prompt
        response = llm.invoke("Explain what GPT-4o is in one sentence.")
        print("\nResponse:")
        print(response.content)
        
        print("\nTest completed successfully!")
    except Exception as e:
        print(f"\nError during test: {e}")
    finally:
        # Clean up resources
        if config_manager.config.provider == "local":
            server_manager.stop_all()

def test_openai_config(model_name="gpt-3.5-turbo"):
    """Test OpenAI configuration with specified model."""
    print(f"\n=== Testing OpenAI Configuration with model: {model_name} ===")
    
    # Save original configuration
    original_provider = config_manager.config.provider
    original_model = config_manager.config.model_name
    
    try:
        # Update configuration to use OpenAI
        config_manager.update_config(provider="openai", model_name=model_name)
        print(f"Switched to OpenAI provider with model: {model_name}")
        
        # Get LLM instance
        llm = config_manager.get_llm()
        print("Successfully created OpenAI LLM instance")
        
        # Test a simple prompt
        response = llm.invoke("Explain what GPT-4o is in one sentence.")
        print("\nResponse:")
        print(response.content)
        
        # List available models
        print("\nAvailable OpenAI models:")
        models = config_manager.list_openai_models()
        for model_id, model_type in models[:10]:  # Show first 10 models
            print(f"- {model_id} (Type: {model_type})")
        
        print("\nTest completed successfully!")
    except Exception as e:
        print(f"\nError during test: {e}")
    finally:
        # Restore original configuration
        config_manager.update_config(provider=original_provider, model_name=original_model)
        print(f"Restored original configuration: {original_provider} with model: {original_model}")

def test_local_config():
    """Test local LLM configuration."""
    print("\n=== Testing Local LLM Configuration ===")
    
    # Save original configuration
    original_provider = config_manager.config.provider
    original_model = config_manager.config.model_name
    
    try:
        # Update configuration to use local LLM
        config_manager.update_config(provider="local")
        print(f"Switched to local provider with model: {config_manager.config.model_name}")
        
        # Get LLM instance
        print("Attempting to create local LLM instance...")
        print("Note: This will start the local server if it's not running")
        llm = config_manager.get_llm()
        print("Successfully created local LLM instance")
        
        # Test a simple prompt
        response = llm.invoke("Explain what an LLM is in one sentence.")
        print("\nResponse:")
        print(response.content)
        
        print("\nTest completed successfully!")
    except Exception as e:
        print(f"\nError during test: {e}")
    finally:
        # Clean up resources
        server_manager.stop_all()
        
        # Restore original configuration
        config_manager.update_config(provider=original_provider, model_name=original_model)
        print(f"Restored original configuration: {original_provider} with model: {original_model}")

def test_ollama_config(model_name="llama3.1:latest"):
    """Test Ollama configuration with specified model."""
    print(f"\n=== Testing Ollama Configuration with model: {model_name} ===")
    
    # Save original configuration
    original_provider = config_manager.config.provider
    original_model = config_manager.config.model_name
    
    try:
        # Update configuration to use Ollama
        config_manager.update_config(provider="ollama", model_name=model_name)
        print(f"Switched to Ollama provider with model: {model_name}")
        print(f"Using Ollama API at: {config_manager.config.api_base}")
        
        # Get LLM instance
        print("Attempting to create Ollama LLM instance...")
        llm = config_manager.get_llm()
        print("Successfully created Ollama LLM instance")
        
        # Test a simple prompt
        print("\nSending test prompt to Ollama...")
        response = llm.invoke("Explain what a large language model is in one sentence.")
        print("\nResponse:")
        print(response.content)
        
        print("\nTest completed successfully!")
    except Exception as e:
        print(f"\nError during test: {e}")
    finally:
        # Restore original configuration
        config_manager.update_config(provider=original_provider, model_name=original_model)
        print(f"Restored original configuration: {original_provider} with model: {original_model}")

if __name__ == "__main__":
    main()