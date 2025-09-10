from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass, field
import json
import os
from dotenv import load_dotenv
from llm_server import server_manager
from langchain_community.chat_models import ChatOpenAI # Updated import
import openai # Import the openai library
from langchain_community.utilities import GoogleSerperAPIWrapper, SerpAPIWrapper, DuckDuckGoSearchAPIWrapper, TavilySearchAPIWrapper # Updated imports

# Load environment variables
load_dotenv()

@dataclass
class LLMConfig:
    """Configuration for LLM backends."""
    provider: str  # 'openai', 'local', etc.
    model_name: str
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    max_output_tokens: int = 2000  # Max tokens for LLM output
    max_context_tokens: int = 4096 # Total context window (input + output)
    additional_params: Dict[str, Any] = field(default_factory=dict)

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
            config_data["model_name"] = config_data.get("model_name", os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo"))
            config_data["api_key"] = config_data.get("api_key", os.getenv("OPENAI_API_KEY"))
            config_data["api_base"] = config_data.get("api_base", os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"))
            config_data["max_output_tokens"] = int(config_data.get("max_output_tokens", os.getenv("OPENAI_MAX_OUTPUT_TOKENS", "2000")))
            config_data["max_context_tokens"] = int(config_data.get("max_context_tokens", os.getenv("OPENAI_MAX_CONTEXT_TOKENS", "4096")))
            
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
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
        
        self.config = LLMConfig(**config_data)
    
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
                "additional_params": self.config.additional_params
            }
            
            with open(self.config_path, 'w') as f:
                json.dump(config_data, f, indent=2)
    
    def update_config(self, **kwargs) -> None:
        """Update configuration settings."""
        if self.config:
            for key, value in kwargs.items():
                if hasattr(self.config, key):
                    setattr(self.config, key, value)
                elif key == "additional_params" and isinstance(value, dict):
                    self.config.additional_params.update(value)
            self.save_config()
            
            # If updating provider or model, ensure server is restarted
            # Note: server_manager handles stopping/starting based on model_name
            # No need for explicit _local_server attribute here.
    
    def get_llm(self) -> ChatOpenAI:
        """Get configured LLM instance."""
        if not self.config:
            raise ValueError("Configuration not loaded")
            
        common_params = {
            "model_name": self.config.model_name,
            "temperature": self.config.additional_params.get("temperature", 0.7),
            "max_tokens": self.config.max_output_tokens, # This is max_output_tokens
            **self.config.additional_params
        }
        
        if self.config.provider == "openai":
            if not self.config.api_key:
                raise ValueError("OPENAI_API_KEY is not set for OpenAI provider.")
            return ChatOpenAI(
                openai_api_key=self.config.api_key,
                openai_api_base=self.config.api_base,
                **common_params
            )
            
        elif self.config.provider == "local":
            # For local LLM server, we use ChatOpenAI with custom api_base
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
                openai_api_key=self.config.api_key or "not-needed", # API key might not be needed for local servers
                openai_api_base=self.config.api_base,
                **common_params
            )
            
        else:
            raise ValueError(f"Unsupported LLM provider: {self.config.provider}")

    def get_search_client(self) -> Any:
        """Get configured search client based on environment settings."""
        provider = os.getenv("DEFAULT_SEARCH_PROVIDER", "serper")
        
        if provider == "serper":
            if not os.getenv("SERPER_API_KEY"):
                raise ValueError("SERPER_API_KEY is not set for Serper provider.")
            return GoogleSerperAPIWrapper(
                serper_api_key=os.getenv("SERPER_API_KEY")
            )
        elif provider == "serpapi":
            if not os.getenv("SERPAPI_API_KEY"):
                raise ValueError("SERPAPI_API_KEY is not set for SerpAPI provider.")
            return SerpAPIWrapper(
                serpapi_api_key=os.getenv("SERPAPI_API_KEY")
            )
        elif provider == "google":
            if not os.getenv("GOOGLE_API_KEY") or not os.getenv("GOOGLE_CSE_ID"):
                raise ValueError("GOOGLE_API_KEY and GOOGLE_CSE_ID must be set for Google Search provider.")
            from langchain.utilities import GoogleSearchAPIWrapper # This one is still from langchain
            return GoogleSearchAPIWrapper(
                google_api_key=os.getenv("GOOGLE_API_KEY"),
                google_cse_id=os.getenv("GOOGLE_CSE_ID")
            )
        elif provider == "duckduckgo":
            return DuckDuckGoSearchAPIWrapper()
        elif provider == "tavily":
            if not os.getenv("TAVILY_API_KEY"): # Tavily also needs an API key
                raise ValueError("TAVILY_API_KEY is not set for Tavily provider.")
            return TavilySearchAPIWrapper(
                tavily_api_key=os.getenv("TAVILY_API_KEY")
            )
        else:
            raise ValueError(f"Unsupported search provider: {provider}")

    def list_openai_models(self) -> List[Tuple[str, str]]:
        """Fetches and lists available OpenAI models."""
        if not self.config or self.config.provider != "openai" or not self.config.api_key:
            print("OpenAI provider not configured or API key missing. Cannot list models.")
            return []

        try:
            openai.api_key = self.config.api_key
            openai.api_base = self.config.api_base if self.config.api_base else "https://api.openai.com/v1"
            
            models = openai.models.list()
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
    
    def __del__(self):
        """Cleanup when config manager is destroyed."""
        # server_manager is a singleton and handles stopping all servers
        # when the program exits, so no explicit stop here.
        pass

# Global config manager instance
config_manager = ConfigManager()