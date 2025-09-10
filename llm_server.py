import subprocess
import requests
import time
from typing import Optional, Dict, Any
import os
from pathlib import Path

class LLMServer:
    """Manages a local LLM server instance."""
    
    def __init__(
        self,
        model_path: str,
        host: str = "localhost",
        port: int = 8000,
        n_ctx: int = 2048,
        n_threads: int = 4
    ):
        self.model_path = model_path
        self.host = host
        self.port = port
        self.n_ctx = n_ctx
        self.n_threads = n_threads
        self.process: Optional[subprocess.Popen] = None
        self.server_url = f"http://{host}:{port}/v1"
        
    def start(self) -> bool:
        """Start the LLM server."""
        if self.is_running():
            print("Server is already running")
            return True
            
        try:
            # Command to start server (adjust based on your server implementation)
            cmd = [
                "python", "-m", "llama_cpp.server",
                "--model", self.model_path,
                "--host", self.host,
                "--port", str(self.port),
                "--n_ctx", str(self.n_ctx),
                "--n_threads", str(self.n_threads)
            ]
            
            # Start server process
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for server to start
            max_retries = 10
            retries = 0
            while retries < max_retries:
                if self.is_running():
                    print(f"LLM server started at {self.server_url}")
                    return True
                time.sleep(1)
                retries += 1
                
            raise TimeoutError("Server failed to start within timeout")
            
        except Exception as e:
            print(f"Failed to start server: {e}")
            return False
    
    def stop(self) -> bool:
        """Stop the LLM server."""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
                self.process = None
                print("LLM server stopped")
                return True
            except Exception as e:
                print(f"Failed to stop server: {e}")
                return False
        return True
    
    def is_running(self) -> bool:
        """Check if the server is running."""
        try:
            response = requests.get(f"{self.server_url}/health")
            return response.status_code == 200
        except:
            return False
    
    def query(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> Dict[str, Any]:
        """Send a query to the server."""
        if not self.is_running():
            raise RuntimeError("Server is not running")
            
        try:
            response = requests.post(
                f"{self.server_url}/completions",
                json={
                    "prompt": prompt,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    **kwargs
                }
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            raise RuntimeError(f"Query failed: {e}")

class LLMServerManager:
    """Singleton manager for LLM server instances."""
    
    _instance = None
    _servers: Dict[str, LLMServer] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def get_server(
        self,
        model_name: str,
        host: str = "localhost",
        port: int = 8000,
        **kwargs
    ) -> LLMServer:
        """Get or create a server instance for a model."""
        if model_name not in self._servers:
            # Resolve model path
            model_path = self._resolve_model_path(model_name)
            
            # Create new server instance
            server = LLMServer(
                model_path=model_path,
                host=host,
                port=port,
                **kwargs
            )
            self._servers[model_name] = server
            
        return self._servers[model_name]
    
    def _resolve_model_path(self, model_name: str) -> str:
        """Resolve the full path to a model file."""
        # Check if model_name is already a full path
        if os.path.isfile(model_name):
            return model_name
            
        # Check common model locations
        locations = [
            Path.home() / ".cache" / "huggingface" / "models",
            Path.home() / ".local" / "share" / "llama-cpp",
            Path("/usr/local/share/llama-cpp"),
            Path.cwd() / "models"
        ]
        
        for location in locations:
            model_path = location / model_name
            if model_path.is_file():
                return str(model_path)
                
        raise FileNotFoundError(f"Model not found: {model_name}")
    
    def stop_all(self) -> None:
        """Stop all running servers."""
        for server in self._servers.values():
            server.stop()
        self._servers.clear()

# Global server manager instance
server_manager = LLMServerManager()