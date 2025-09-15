# LangChain Content Generation System

A modular system for automated content generation using LangChain, featuring research, planning, writing, enhancement, and reflection capabilities.

## Architecture

The system consists of several specialized modules that work together in a pipeline:

- **Research Module**: Gathers and analyzes source material
- **Planning Module**: Converts research into structured content outlines
- **Writing Module**: Generates content based on outlines and sources
- **Enhancement Module**: Improves and polishes the content
- **Reflection Module**: Assesses quality and suggests improvements

Each module implements a common interface defined in [`core.py`](core.py):
- `validate_input()`: Validates input data
- `process(input_data, max_output_tokens=None)`: Processes input and returns output, respecting `max_output_tokens`.
- `reflect()`: Performs self-assessment

## Getting Started

For detailed instructions on installation, configuration, and running the system, please refer to the [How to Run Guide](how_to_run.md).

## LLM Configuration

The system supports multiple LLM backends through the configuration system in [`config.py`](config.py). You can configure the LLM either through a JSON file (`llm_config.json`) or environment variables. Environment variables take precedence.

### Configuration via `.env` file (Recommended for API Keys)

Create a `.env` file in the root directory of your project. You can use [`.env.example`](.env.example) as a template. This is the recommended approach for configuring API keys and other sensitive information as the `.env` file is excluded from git by default.

```plaintext
# OpenAI Configuration (REQUIRED for OpenAI provider)
OPENAI_API_KEY=your-openai-api-key-here  # REQUIRED - keep this secret!
OPENAI_MODEL_NAME=gpt-4o-mini # Default model
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MAX_OUTPUT_TOKENS=2000
OPENAI_MAX_CONTEXT_TOKENS=8192 # Total context window for the model

# Local LLM Configuration (via HTTP server, e.g., llama.cpp server)
# To use a local LLM, you need to have a compatible server running.
# For llama.cpp, you can start it like: python -m llama_cpp.server --model /path/to/your/model.gguf --port 8000
LOCAL_LLM_URL=http://localhost:8000/v1
LOCAL_LLM_MODEL=/path/to/your/llama2-13b-chat.gguf # Full path to your local GGUF model file
LOCAL_LLM_API_KEY=not-needed # Often not needed for local servers
LOCAL_LLM_MAX_OUTPUT_TOKENS=4000
LOCAL_LLM_MAX_CONTEXT_TOKENS=16384 # Adjust based on your local model's context window
LOCAL_LLM_N_CTX=16384 # Specific to llama.cpp server
LOCAL_LLM_N_THREADS=8 # Specific to llama.cpp server

# Search API Configuration (Choose one and provide key)
# For Serper: https://serper.dev/
SERPER_API_KEY=your-serper-api-key-here
# For SerpAPI: https://serpapi.com/
SERPAPI_API_KEY=your-serpapi-api-key-here
# For Google Custom Search: https://developers.google.com/custom-search/v1/overview
GOOGLE_CSE_ID=your-google-cse-id-here
GOOGLE_API_KEY=your-google-api-key-here

# Default Configuration
DEFAULT_LLM_PROVIDER=openai # Set to 'openai' or 'local'
DEFAULT_SEARCH_PROVIDER=serper # Set to 'serper', 'serpapi', or 'google'
```

### Configuration via `llm_config.json` (Optional)

You can also create a `llm_config.json` file for more detailed configuration. This file will be read first, and then environment variables will override its settings.

> ⚠️ **Security Warning**: Do not include API keys or other sensitive credentials in your `llm_config.json` file, especially if your repository is public. Always use environment variables (`.env` file) for sensitive information.

```json
{
    "provider": "openai",
    "model_name": "gpt-4o-mini",
    "api_base": "https://api.openai.com/v1",
    "max_output_tokens": 2000,
    "max_context_tokens": 8192,
    "additional_params": {
        "temperature": 0.7,
        "top_p": 0.9
    }
}
```

The system will automatically look for API keys in your environment variables when not found in the configuration file.

### Local LLM Server Management

The system includes utilities in [`llm_server.py`](llm_server.py) to manage a local LLM server (e.g., `llama_cpp.server`). When `DEFAULT_LLM_PROVIDER` is set to `local`, the `ConfigManager` will attempt to start the server if it's not already running, using the `LOCAL_LLM_MODEL`, `LOCAL_LLM_URL`, and other `LOCAL_LLM_` parameters from your `.env` or `llm_config.json`.

## Module Details

### Research Module ([`research.py`](research.py))

Gathers credible sources using configured search clients (Serper, SerpAPI, Google Custom Search) and generates a summary. It now dynamically manages input and output token lengths.

```python
# Example of research module usage
research_output = research_module.process("AI in healthcare", max_output_tokens=1000)
print(f"Found {len(research_output.sources)} sources")
print("Summary:", research_output.research_summary)
```

### Planning Module ([`planning.py`](planning.py))

Converts research findings into a structured outline, also managing token lengths dynamically.

```python
# Example of planning module usage
planning_output = planning_module.process(research_output, max_output_tokens=500)
for section in planning_output.outline:
    print(f"\nSection: {section.title}")
    print("Goals:", section.content_goals)
    print("Sources:", section.source_refs)
```

### Writing Module ([`writing.py`](writing.py))

Generates content with inline citations based on the outline, respecting dynamic `max_output_tokens`.

```python
# Example of writing module usage
writing_output = writing_module.process(planning_output, max_output_tokens=4000)
print(writing_output.draft_text[:500] + "...") # Print first 500 chars
print("\nClaimed Facts:")
for fact in writing_output.claimed_facts:
    print(f"- {fact['fact']}")
    print(f"  Sources: {fact['supporting_sources']}")
```

### Enhancement Module ([`enhancement.py`](enhancement.py))

Refines the draft for clarity, accuracy, and polish, with dynamic token management.

```python
# Example of enhancement module usage
enhancement_output = enhancement_module.process(writing_output, max_output_tokens=2000)
print(enhancement_output.improved_text[:500] + "...") # Print first 500 chars
print("\nChanges Made:")
for change in enhancement_output.changes_log:
    print(f"- {change['location']}: {change['reason']}")
```

### Reflection Module ([`reflection.py`](reflection.py))

Evaluates the output of previous modules, identifies flaws, and suggests improvements, also with dynamic token management.

```python
# Example of reflection module usage
reflection_output = reflection_module.process(enhancement_output, max_output_tokens=500)
print(f"Quality Score: {reflection_output.score}/10")
print("Strengths:", reflection_output.strengths)
print("Suggested Actions:", reflection_output.suggested_actions)
```

## Testing

Run the integration and LLM-specific tests to verify the system:

```bash
python -m unittest test_integration.py
python -m unittest test_llm.py
```

## Data Structures

The system uses several dataclasses to structure information:

- `Source`: Represents a source document
- `ResearchOutput`: Contains sources and research summary
- `OutlineSection`: Represents a section in the content outline
- `PlanningOutput`: Contains outline and source mapping
- `WritingOutput`: Contains draft text and citations
- `EnhancementOutput`: Contains improved text and change log
- `ReflectionOutput`: Contains quality assessment and suggestions
- `LLMConfig`: Configuration for LLM backends

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run the tests
5. Submit a pull request

## License

MIT License - feel free to use this code for your own projects.