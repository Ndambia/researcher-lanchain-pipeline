# How to Run the LangChain Content Generation System

This guide will walk you through setting up and running the modular content generation system.

## 1. Installation

First, clone the repository and install the necessary Python dependencies.

```bash
# Clone the repository
git clone https://github.com/yourusername/langchain-content-system.git
cd langchain-content-system

# Install dependencies
pip install -r requirements.txt
```

## 2. Configuration

The system uses a flexible configuration managed by [`config.py`](config.py), primarily through a `.env` file.

### 2.1. Set up your `.env` file

Create a file named `.env` in the root directory of the project. You can copy the contents from [`.env.example`](.env.example) and fill in your API keys and desired settings.

**Example `.env` content:**

```plaintext
# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL_NAME=gpt-4o-mini # Default model
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MAX_OUTPUT_TOKENS=2000
OPENAI_MAX_CONTEXT_TOKENS=8192

# Local LLM Configuration (via HTTP server, e.g., llama.cpp server)
# To use a local LLM, you need to have a compatible server running.
# For llama.cpp, you can start it like: python -m llama_cpp.server --model /path/to/your/model.gguf --port 8000
LOCAL_LLM_URL=http://localhost:8000/v1
LOCAL_LLM_MODEL=/path/to/your/llama2-13b-chat.gguf # Full path to your local GGUF model file
LOCAL_LLM_API_KEY=not-needed # Often not needed for local servers
LOCAL_LLM_MAX_OUTPUT_TOKENS=4000
LOCAL_LLM_MAX_CONTEXT_TOKENS=16384
LOCAL_LLM_N_CTX=16384
LOCAL_LLM_N_THREADS=8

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

### 2.2. Listing and Setting OpenAI Models

If you are using OpenAI, you can list available models and set a specific one.

**List available models:**

```bash
python run.py --list-openai-models
```

This will print a list of models accessible with your `OPENAI_API_KEY`.

**Set a different OpenAI model:**

```bash
python run.py --set-openai-model gpt-4o-mini
# Or, if you want to use a different model:
# python run.py --set-openai-model gpt-4-turbo
```

This command updates the `model_name` in your `llm_config.json` (or effectively for the current run if no `llm_config.json` exists and you're relying solely on `.env`).

### 2.3. Switching LLM Providers

You can switch between `openai` and `local` LLM providers using the `--set-llm-provider` argument.

**Switch to local LLM:**

```bash
python run.py --set-llm-provider local
```

**Switch to OpenAI LLM:**

```bash
python run.py --set-llm-provider openai
```

## 3. Running the Content Generation Pipeline

To run the full content generation pipeline with a specific query:

```bash
python run.py --query "The future of quantum computing in cybersecurity"
```

The system will execute the Research, Planning, Writing, Enhancement, and Reflection modules in sequence, printing progress and results to the console.

### Example Output (abbreviated)

```
Starting content generation for query: 'The future of quantum computing in cybersecurity'
Using LLM provider: openai with model: gpt-4o-mini
Max output tokens: 2000, Max context tokens: 8192

--- Research Phase ---
Research Summary: ['Quantum computing poses both threats and opportunities for cybersecurity.', 'Quantum-resistant cryptography is under development to counter future threats.', 'Governments and industries are investing in quantum cybersecurity research.']
Research Reflection: []

--- Planning Phase ---
Outline Sections: ['Introduction to Quantum Computing and Cybersecurity', 'Quantum Threats to Current Cryptography', 'Quantum-Resistant Cryptography (QRC)', 'Impact on Industries and Governments', 'Future Outlook and Recommendations']
Planning Reflection: []

--- Writing Phase ---
Draft Text (first 500 chars):
 Introduction

Quantum computing, once a theoretical concept, is rapidly advancing, promising to revolutionize various sectors, including cybersecurity. While offering unprecedented computational power, it also presents significant challenges to existing cryptographic standards. This document explores the dual impact of quantum computing on cybersecurity, examining both the threats it poses and the innovative solutions being developed to mitigate them. We will delve into the principles of quantum-resistant cryptography, assess the implications for industries and governments, and provide a future outlook on this evolving landscape.

Quantum Threats to Current Cryptography

Current encryption methods, such as RSA and Elliptic Curve Cryptography (ECC), rely on the computational difficulty of factoring large numbers or solving discrete logarithm problems. Quantum computers, with algorithms like Shor's, could efficiently break these widely used public-key cryptosystems [Source1]. This vulnerability threatens the security of sensitive data, financial transactions, and critical infrastructure globally. The transition to quantum-safe algorithms is therefore a pressing concern for national security and economic stability.

...
Writing Reflection: []

--- Enhancement Phase ---
Improved Text (first 500 chars):
 Introduction

Quantum computing, once a theoretical concept, is rapidly advancing, promising to revolutionize various sectors, including cybersecurity. While offering unprecedented computational power, it also presents significant challenges to existing cryptographic standards. This document explores the dual impact of quantum computing on cybersecurity, examining both the threats it poses and the innovative solutions being developed to mitigate them. We will delve into the principles of quantum-resistant cryptography, assess the implications for industries and governments, and provide a future outlook on this evolving landscape.

Quantum Threats to Current Cryptography

Current encryption methods, such as RSA and Elliptic Curve Cryptography (ECC), rely on the computational difficulty of factoring large numbers or solving discrete logarithm problems. Quantum computers, with algorithms like Shor's, could efficiently break these widely used public-key cryptosystems [Source1]. This vulnerability threatens the security of sensitive data, financial transactions, and critical infrastructure globally. The transition to quantum-safe algorithms is therefore a pressing concern for national security and economic stability.

...
Enhancement Reflection: []

--- Final Reflection ---
Final System Reflection Score: 8
Final Suggested Actions: []

Content generation pipeline finished.
```

## 4. Running Tests

To ensure all components are working correctly, you can run the unit and integration tests:

```bash
python -m unittest test_integration.py
python -m unittest test_llm.py