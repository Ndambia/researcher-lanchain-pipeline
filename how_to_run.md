# LangChain Research Pipeline - How to Run

This document explains how to run the LangChain research pipeline with different LLM providers and search options.

## Prerequisites

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure your environment variables in the `.env` file

## Environment Configuration

The system supports multiple LLM providers and search options. These are configured in the `.env` file:

### LLM Providers

1. **OpenAI** (Default)
   ```
   OPENAI_API_KEY=your-api-key
   OPENAI_MODEL_NAME=gpt-4o-2024-05-13
   OPENAI_API_BASE=https://api.openai.com/v1
   ```

2. **Local LLM Server** 
   ```
   LOCAL_LLM_URL=http://localhost:8000/v1
   LOCAL_LLM_MODEL=llama2-13b
   LOCAL_LLM_API_KEY=optional-api-key
   ```

3. **Ollama**
   ```
   OLLAMA_HOST=localhost
   OLLAMA_PORT=11434
   OLLAMA_MODEL=llama3.1:latest
   ```

### Search Providers

The system prioritizes free search options by default:

1. **DuckDuckGo** (Free, no API key required)
   ```
   DEFAULT_SEARCH_PROVIDER=duckduckgo
   ```

2. **Tavily** (Free tier with API key)
   ```
   TAVILY_API_KEY=your-tavily-api-key
   DEFAULT_SEARCH_PROVIDER=tavily
   ```

3. Other paid options: serper, serpapi, google (requires API keys)

## Running the Application

### Basic Usage

Run the application with a research query:

```bash
python run.py --query "Benefits of renewable energy"
```

### Specify Output Length

Control the length of the generated content:

```bash
python run.py --query "Benefits of renewable energy" --pages 3
```

### Select LLM Provider

You can specify which LLM provider to use:

```bash
python run.py --set-llm-provider openai
python run.py --set-llm-provider local
python run.py --set-llm-provider ollama
```

### Select Specific Model

For OpenAI:
```bash
python run.py --set-openai-model gpt-4o-2024-05-13
```

For Ollama:
```bash
python run.py --set-ollama-model llama3.1:latest
```

## Testing Different Components

### Test LLM Integration

Test OpenAI integration:
```bash
python test_llm_integration.py openai gpt-4o-2024-05-13
```

Test Ollama integration:
```bash
python test_llm_integration.py ollama llama3.1:latest
```

Test with current configuration:
```bash
python test_llm_integration.py
```

### Test Search Functionality

Test DuckDuckGo search:
```bash
python test_search.py duckduckgo
```

Test Tavily search:
```bash
python test_search.py tavily
```

Test research module integration with search:
```bash
python test_search.py research
```

Test all search options:
```bash
python test_search.py all
```

## Troubleshooting

### OpenAI Issues
- Make sure your API key is valid and not expired
- Check your model has access to the specified model
- Verify your account has sufficient credits

### Local LLM Issues
- Ensure the model file exists at the specified path
- Check that the server is running on the correct port
- Verify you have sufficient RAM for the model

### Ollama Issues
- Make sure Ollama is installed and running
- Verify the model is available (`ollama list`)
- Check the port configuration (default is 11434)

### Search Issues
- For free options, no configuration is needed (DuckDuckGo)
- For Tavily, make sure you have a valid API key
- If all search providers fail, the system will fall back to DuckDuckGo