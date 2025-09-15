from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass, field
import json
import os
from dotenv import load_dotenv
from llm_server import server_manager
from langchain_openai import ChatOpenAI # Updated import
import openai # Import the openai library
from langchain_community.utilities import GoogleSerperAPIWrapper, SerpAPIWrapper, DuckDuckGoSearchAPIWrapper
from langchain_community.utilities.tavily_search import TavilySearchAPIWrapper # Correct import path for Tavily

# Try to import Ollama support, but make it optional
OLLAMA_AVAILABLE = False
try:
    from langchain_ollama import ChatOllama
    OLLAMA_AVAILABLE = True
except ImportError:
    # Ollama support is not available
    pass

# Load environment variables
load_dotenv()

@dataclass
class DocumentStructureConfig:
    """Configuration for document structure features."""
    enabled: bool = True
    template: str = "comprehensive_report"
    features: Dict[str, Any] = field(default_factory=lambda: {
        "title_page": True,
        "executive_summary": True,
        "enhanced_toc": True,
        "section_numbering": "hierarchical",
        "validation": True
    })
    required_sections: List[str] = field(default_factory=lambda: [
        "Introduction",
        "Literature Review",
        "Methodology",
        "Results",
        "Discussion",
        "Conclusion"
    ])
    formatting: Dict[str, Any] = field(default_factory=lambda: {
        "heading_style": "markdown",
        "toc_depth": 3,
        "page_numbers": True
    })

@dataclass
class LLMConfig:
    """Configuration for LLM backends."""
    provider: str  # 'openai', 'local', 'ollama', etc.
    model_name: str
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    max_output_tokens: int = 2000  # Max tokens for LLM output
    max_context_tokens: int = 4096 # Total context window (input + output)
    additional_params: Dict[str, Any] = field(default_factory=dict)
    document_structure: DocumentStructureConfig = field(default_factory=DocumentStructureConfig)
    
    def validate(self) -> bool:
        """Validate the configuration based on provider type."""
        if self.provider == "openai":
            return self._validate_openai()
        elif self.provider == "local":
            return self._validate_local()
        elif self.provider == "ollama":
            return self._validate_ollama()
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    def _validate_openai(self) -> bool:
        """Validate OpenAI configuration."""
        if not self.api_key:
            raise ValueError("API key is required for OpenAI provider")
        if not self.model_name:
            raise ValueError("Model name is required for OpenAI provider")
        return True
        
    def _validate_local(self) -> bool:
        """Validate local LLM configuration."""
        if not self.model_name:
            raise ValueError("Model path is required for local LLM provider")
        if not self.api_base:
            raise ValueError("API base URL is required for local LLM provider")
        return True
        
    def _validate_ollama(self) -> bool:
        """Validate Ollama configuration."""
        if not self.model_name:
            raise ValueError("Model name is required for Ollama provider")
        if not self.api_base:
            raise ValueError("API base URL is required for Ollama provider")
        return True

class ConfigManager:
    """Manages LLM configuration settings."""
    
    def __init__(self, config_path: str = "llm_config.json"):
        self.config_path = config_path
        self.config: Optional[LLMConfig] = None
        self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from file or environment variables."""
        config_data = {}
        # Try loading from file first
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                config_data = json.load(f)
        
        # Fall back to environment variables if not in file or to override
        provider = config_data.get("provider", os.getenv("DEFAULT_LLM_PROVIDER", "openai"))
        
        if provider == "openai":
            config_data["provider"] = "openai"
            # Prioritize config file values over environment variables
            if "model_name" not in config_data:
                config_data["model_name"] = os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo")
            if "api_key" not in config_data:
                config_data["api_key"] = os.getenv("OPENAI_API_KEY")
            if "api_base" not in config_data:
                config_data["api_base"] = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
            if "max_output_tokens" not in config_data:
                config_data["max_output_tokens"] = int(os.getenv("OPENAI_MAX_OUTPUT_TOKENS", "2000"))
            
            # Handle larger context windows for newer models
            default_context_tokens = "4096"
            model_name = config_data["model_name"].lower()
            if "gpt-4" in model_name:
                if "o" in model_name:  # GPT-4o models
                    default_context_tokens = "128000"
                else:  # Regular GPT-4 models
                    default_context_tokens = "8192"
            
            if "max_context_tokens" not in config_data:
                config_data["max_context_tokens"] = int(os.getenv("OPENAI_MAX_CONTEXT_TOKENS", default_context_tokens))
            
            # Additional params from env, overriding file if present
            config_data["additional_params"] = config_data.get("additional_params", {})
            if os.getenv("OPENAI_TEMPERATURE"):
                config_data["additional_params"]["temperature"] = float(os.getenv("OPENAI_TEMPERATURE"))
            if os.getenv("OPENAI_TOP_P"):
                config_data["additional_params"]["top_p"] = float(os.getenv("OPENAI_TOP_P"))

        elif provider == "local":
            config_data["provider"] = "local"
            config_data["model_name"] = config_data.get("model_name", os.getenv("LOCAL_LLM_MODEL", "llama2-13b"))
            config_data["api_key"] = config_data.get("api_key", os.getenv("LOCAL_LLM_API_KEY"))
            config_data["api_base"] = config_data.get("api_base", os.getenv("LOCAL_LLM_URL", "http://localhost:8000/v1"))
            config_data["max_output_tokens"] = int(config_data.get("max_output_tokens", os.getenv("LOCAL_LLM_MAX_OUTPUT_TOKENS", "2000")))
            config_data["max_context_tokens"] = int(config_data.get("max_context_tokens", os.getenv("LOCAL_LLM_MAX_CONTEXT_TOKENS", "8192"))) # Bumped default
            
            # Additional params from env, overriding file if present
            config_data["additional_params"] = config_data.get("additional_params", {})
            if os.getenv("LOCAL_LLM_TEMPERATURE"):
                config_data["additional_params"]["temperature"] = float(os.getenv("LOCAL_LLM_TEMPERATURE"))
            if os.getenv("LOCAL_LLM_N_CTX"):
                config_data["additional_params"]["n_ctx"] = int(os.getenv("LOCAL_LLM_N_CTX"))
            if os.getenv("LOCAL_LLM_N_THREADS"):
                config_data["additional_params"]["n_threads"] = int(os.getenv("LOCAL_LLM_N_THREADS"))
                
        elif provider == "ollama":
            config_data["provider"] = "ollama"
            config_data["model_name"] = config_data.get("model_name", os.getenv("OLLAMA_MODEL", "llama3.1:latest"))
            config_data["api_key"] = config_data.get("api_key", None)  # Ollama typically doesn't need an API key
            
            # Build the API base URL from host and port
            host = os.getenv("OLLAMA_HOST", "localhost")
            port = os.getenv("OLLAMA_PORT", "11434")
            config_data["api_base"] = config_data.get("api_base", f"http://{host}:{port}")
            
            config_data["max_output_tokens"] = int(config_data.get("max_output_tokens", os.getenv("OLLAMA_MAX_OUTPUT_TOKENS", "2000")))
            config_data["max_context_tokens"] = int(config_data.get("max_context_tokens", os.getenv("OLLAMA_MAX_CONTEXT_TOKENS", "16384")))
            
            # Additional params from env, overriding file if present
            config_data["additional_params"] = config_data.get("additional_params", {})
            if os.getenv("OLLAMA_TEMPERATURE"):
                config_data["additional_params"]["temperature"] = float(os.getenv("OLLAMA_TEMPERATURE"))
            if os.getenv("OLLAMA_TOP_K"):
                config_data["additional_params"]["top_k"] = int(os.getenv("OLLAMA_TOP_K"))
            if os.getenv("OLLAMA_TOP_P"):
                config_data["additional_params"]["top_p"] = float(os.getenv("OLLAMA_TOP_P"))
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
        
        # Handle document structure configuration
        doc_structure_data = config_data.pop("document_structure", {})
        if doc_structure_data:
            doc_structure_config = DocumentStructureConfig(**doc_structure_data)
            config_data["document_structure"] = doc_structure_config
            
        self.config = LLMConfig(**config_data)
        
        # Validate the configuration
        self.config.validate()
    
    def save_config(self) -> None:
        """Save current configuration to file."""
        if self.config:
            config_data = {
                "provider": self.config.provider,
                "model_name": self.config.model_name,
                "api_key": self.config.api_key,
                "api_base": self.config.api_base,
                "max_output_tokens": self.config.max_output_tokens,
                "max_context_tokens": self.config.max_context_tokens,
                "additional_params": self.config.additional_params,
                "document_structure": {
                    "enabled": self.config.document_structure.enabled,
                    "template": self.config.document_structure.template,
                    "features": self.config.document_structure.features,
                    "required_sections": self.config.document_structure.required_sections,
                    "formatting": self.config.document_structure.formatting
                }
            }
            
            with open(self.config_path, 'w') as f:
                json.dump(config_data, f, indent=2)
    
    def update_config(self, **kwargs) -> None:
        """Update configuration settings with provider-specific defaults."""
        if not self.config:
            self._load_config()
            
        # If provider is changing, set provider-specific defaults
        if 'provider' in kwargs and kwargs['provider'] != self.config.provider:
            provider = kwargs['provider']
            # Reset config with provider-specific defaults
            if provider == "openai":
                self._set_openai_defaults(kwargs)
            elif provider == "local":
                self._set_local_defaults(kwargs)
            elif provider == "ollama":
                self._set_ollama_defaults(kwargs)
            else:
                raise ValueError(f"Unsupported LLM provider: {provider}")
        else:
            # Just update the specified parameters
            for key, value in kwargs.items():
                if hasattr(self.config, key):
                    setattr(self.config, key, value)
                elif key == "additional_params" and isinstance(value, dict):
                    self.config.additional_params.update(value)
        
        # Validate the updated configuration
        self.config.validate()
        
        # Save the configuration
        self.save_config()
    
    def _set_openai_defaults(self, kwargs):
        """Set OpenAI-specific default configuration values."""
        # Start with existing config values
        config_data = {
            "provider": "openai",
            "model_name": kwargs.get("model_name", os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo")),
            "api_key": kwargs.get("api_key", os.getenv("OPENAI_API_KEY")),
            "api_base": kwargs.get("api_base", os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")),
            "max_output_tokens": kwargs.get("max_output_tokens", int(os.getenv("OPENAI_MAX_OUTPUT_TOKENS", "2000"))),
            "additional_params": kwargs.get("additional_params", {})
        }
        
        # Handle larger context windows for newer models
        model_name = config_data["model_name"].lower()
        if "gpt-4" in model_name:
            if "o" in model_name:  # GPT-4o models
                default_context_tokens = 128000
            else:  # Regular GPT-4 models
                default_context_tokens = 8192
        else:
            default_context_tokens = 4096
            
        config_data["max_context_tokens"] = kwargs.get(
            "max_context_tokens",
            int(os.getenv("OPENAI_MAX_CONTEXT_TOKENS", str(default_context_tokens)))
        )
        
        # Update temperature if specified in environment
        if os.getenv("OPENAI_TEMPERATURE") and "temperature" not in config_data["additional_params"]:
            config_data["additional_params"]["temperature"] = float(os.getenv("OPENAI_TEMPERATURE"))
            
        # Create new LLMConfig with these values
        self.config = LLMConfig(**config_data)
    
    def _set_local_defaults(self, kwargs):
        """Set local LLM-specific default configuration values."""
        config_data = {
            "provider": "local",
            "model_name": kwargs.get("model_name", os.getenv("LOCAL_LLM_MODEL", "llama2-13b")),
            "api_key": kwargs.get("api_key", os.getenv("LOCAL_LLM_API_KEY")),
            "api_base": kwargs.get("api_base", os.getenv("LOCAL_LLM_URL", "http://localhost:8000/v1")),
            "max_output_tokens": kwargs.get("max_output_tokens", int(os.getenv("LOCAL_LLM_MAX_OUTPUT_TOKENS", "2000"))),
            "max_context_tokens": kwargs.get("max_context_tokens", int(os.getenv("LOCAL_LLM_MAX_CONTEXT_TOKENS", "8192"))),
            "additional_params": kwargs.get("additional_params", {})
        }
        
        # Additional params from env, if not overridden in kwargs
        additional_params = config_data["additional_params"]
        if os.getenv("LOCAL_LLM_TEMPERATURE") and "temperature" not in additional_params:
            additional_params["temperature"] = float(os.getenv("LOCAL_LLM_TEMPERATURE"))
        if os.getenv("LOCAL_LLM_N_CTX") and "n_ctx" not in additional_params:
            additional_params["n_ctx"] = int(os.getenv("LOCAL_LLM_N_CTX"))
        if os.getenv("LOCAL_LLM_N_THREADS") and "n_threads" not in additional_params:
            additional_params["n_threads"] = int(os.getenv("LOCAL_LLM_N_THREADS"))
            
        # Create new LLMConfig with these values
        self.config = LLMConfig(**config_data)
    
    def _set_ollama_defaults(self, kwargs):
        """Set Ollama-specific default configuration values."""
        # Build the API base URL from host and port if not provided
        api_base = kwargs.get("api_base")
        if not api_base:
            host = os.getenv("OLLAMA_HOST", "localhost")
            port = os.getenv("OLLAMA_PORT", "11434")
            api_base = f"http://{host}:{port}"
            
        config_data = {
            "provider": "ollama",
            "model_name": kwargs.get("model_name", os.getenv("OLLAMA_MODEL", "llama3.1:latest")),
            "api_key": kwargs.get("api_key", None),  # Ollama typically doesn't need an API key
            "api_base": api_base,
            "max_output_tokens": kwargs.get("max_output_tokens", int(os.getenv("OLLAMA_MAX_OUTPUT_TOKENS", "2000"))),
            "max_context_tokens": kwargs.get("max_context_tokens", int(os.getenv("OLLAMA_MAX_CONTEXT_TOKENS", "16384"))),
            "additional_params": kwargs.get("additional_params", {})
        }
        
        # Additional params from env, if not overridden in kwargs
        additional_params = config_data["additional_params"]
        if os.getenv("OLLAMA_TEMPERATURE") and "temperature" not in additional_params:
            additional_params["temperature"] = float(os.getenv("OLLAMA_TEMPERATURE"))
        if os.getenv("OLLAMA_TOP_K") and "top_k" not in additional_params:
            additional_params["top_k"] = int(os.getenv("OLLAMA_TOP_K"))
        if os.getenv("OLLAMA_TOP_P") and "top_p" not in additional_params:
            additional_params["top_p"] = float(os.getenv("OLLAMA_TOP_P"))
            
        # Create new LLMConfig with these values
        self.config = LLMConfig(**config_data)
    
    def get_llm(self):
        """Get configured LLM instance."""
        if not self.config:
            raise ValueError("Configuration not loaded")
            
        # Create base params common to both providers
        common_params = {
            "temperature": self.config.additional_params.get("temperature", 0.7),
            "max_tokens": self.config.max_output_tokens,
        }
        
        # Add any additional parameters from config
        for key, value in self.config.additional_params.items():
            if key not in ["temperature", "max_tokens"]:  # Skip these as they're already handled
                common_params[key] = value
        
        if self.config.provider == "openai":
            if not self.config.api_key:
                raise ValueError("OPENAI_API_KEY is not set for OpenAI provider.")
                
            # For OpenAI, we use the model name directly
            return ChatOpenAI(
                model=self.config.model_name,  # Use model instead of model_name
                api_key=self.config.api_key,   # Updated param name
                base_url=self.config.api_base, # Updated param name
                **common_params
            )
            
        elif self.config.provider == "local":
            # For local LLM server, we use ChatOpenAI with custom base_url
            # The local server (e.g., llama_cpp.server) should be OpenAI-compatible
            server_params = {
                "model_path": self.config.model_name,
                "host": self.config.api_base.split("://")[1].split(":")[0],
                "port": int(self.config.api_base.split(":")[-1].split("/")[0]),
                "n_ctx": self.config.additional_params.get("n_ctx", 8192),
                "n_threads": self.config.additional_params.get("n_threads", 4)
            }
            
            # Get or create local server instance
            server = server_manager.get_server(**server_params)
            
            # Ensure server is running
            if not server.is_running():
                print(f"Starting local LLM server for model: {self.config.model_name}...")
                server.start()
            
            return ChatOpenAI(
                model="local-model",  # The actual model is handled by the server
                api_key=self.config.api_key or "not-needed", # API key might not be needed for local servers
                base_url=self.config.api_base,
                **common_params
            )
            
        elif self.config.provider == "ollama":
            # Check if Ollama support is available
            if not OLLAMA_AVAILABLE:
                raise ImportError(
                    "Ollama support is not available. Please install langchain-ollama package "
                    "manually with 'pip install langchain-ollama' to use Ollama as a provider."
                )
                
            # For Ollama, we use the ChatOllama class
            # Extract host and port from api_base
            url_parts = self.config.api_base.split("://")[1].split(":")
            host = url_parts[0]
            port = url_parts[1]
            
            # Create specific Ollama params
            ollama_params = {
                "model": self.config.model_name,
                "base_url": self.config.api_base,
                "temperature": common_params.get("temperature", 0.7),
            }
            
            # Add additional parameters that are supported by Ollama
            for key in ["top_k", "top_p", "num_ctx"]:
                if key in self.config.additional_params:
                    ollama_params[key] = self.config.additional_params[key]
            
            print(f"Using Ollama with model: {self.config.model_name} at {self.config.api_base}")
            return ChatOllama(**ollama_params)
            
        else:
            raise ValueError(f"Unsupported LLM provider: {self.config.provider}")

    def get_search_client(self) -> Any:
        """
        Get configured search client based on environment settings.
        
        Prioritizes free options (DuckDuckGo, Tavily) before falling back to paid services.
        DuckDuckGo is completely free with no API key required.
        Tavily offers a free tier but requires an API key.
        """
        # Get the provider from environment, defaulting to duckduckgo (free)
        provider = os.getenv("DEFAULT_SEARCH_PROVIDER", "duckduckgo")
        
        # Try to use the specified provider
        if provider == "duckduckgo":
            # DuckDuckGo is completely free and requires no API key
            return DuckDuckGoSearchAPIWrapper()
            
        elif provider == "tavily":
            # Tavily offers a free tier but requires an API key
            if not os.getenv("TAVILY_API_KEY"):
                # Fall back to DuckDuckGo if Tavily API key is not set
                print("Warning: TAVILY_API_KEY not set, falling back to DuckDuckGo")
                return DuckDuckGoSearchAPIWrapper()
            return TavilySearchAPIWrapper(
                tavily_api_key=os.getenv("TAVILY_API_KEY")
            )
            
        # Paid options below
        elif provider == "serper":
            if not os.getenv("SERPER_API_KEY"):
                # Fall back to free options if API key is not set
                print("Warning: SERPER_API_KEY not set, falling back to DuckDuckGo")
                return DuckDuckGoSearchAPIWrapper()
            return GoogleSerperAPIWrapper(
                serper_api_key=os.getenv("SERPER_API_KEY")
            )
            
        elif provider == "serpapi":
            if not os.getenv("SERPAPI_API_KEY"):
                # Fall back to free options if API key is not set
                print("Warning: SERPAPI_API_KEY not set, falling back to DuckDuckGo")
                return DuckDuckGoSearchAPIWrapper()
            return SerpAPIWrapper(
                serpapi_api_key=os.getenv("SERPAPI_API_KEY")
            )
            
        elif provider == "google":
            if not os.getenv("GOOGLE_API_KEY") or not os.getenv("GOOGLE_CSE_ID"):
                # Fall back to free options if API keys are not set
                print("Warning: GOOGLE_API_KEY or GOOGLE_CSE_ID not set, falling back to DuckDuckGo")
                return DuckDuckGoSearchAPIWrapper()
            from langchain_community.utilities import GoogleSearchAPIWrapper # Updated import
            return GoogleSearchAPIWrapper(
                google_api_key=os.getenv("GOOGLE_API_KEY"),
                google_cse_id=os.getenv("GOOGLE_CSE_ID")
            )
            
        else:
            # For unsupported providers, fall back to DuckDuckGo
            print(f"Warning: Unsupported search provider '{provider}', falling back to DuckDuckGo")
            return DuckDuckGoSearchAPIWrapper()

    def list_openai_models(self) -> List[Tuple[str, str]]:
        """Fetches and lists available OpenAI models."""
        if not self.config or self.config.provider != "openai" or not self.config.api_key:
            print("OpenAI provider not configured or API key missing. Cannot list models.")
            return []

        try:
            # Create a client instance with configured credentials
            client = openai.OpenAI(
                api_key=self.config.api_key,
                base_url=self.config.api_base if self.config.api_base else "https://api.openai.com/v1"
            )
            
            # List available models
            models = client.models.list()
            available_models = []
            for model in models.data:
                # Filter for chat completion models if possible, or just list all
                if "gpt" in model.id or "text-davinci" in model.id: # Basic filtering
                    available_models.append((model.id, model.object))
            
            return sorted(list(set(available_models))) # Remove duplicates and sort
        except openai.APIConnectionError as e:
            print(f"Could not connect to OpenAI API: {e}")
            return []
        except openai.APIStatusError as e:
            print(f"OpenAI API error: {e.status_code} - {e.response}")
            return []
        except Exception as e:
            print(f"An unexpected error occurred while listing OpenAI models: {e}")
            return []
    
    def get_current_model_name(self) -> str:
        """Get the name of the currently configured model."""
        if not self.config:
            raise ValueError("Configuration not loaded")
        return self.config.model_name
    
    def __del__(self):
        """Cleanup when config manager is destroyed."""
        # server_manager is a singleton and handles stopping all servers
        # when the program exits, so no explicit stop here.
        pass

# Global config manager instance
config_manager = ConfigManager()