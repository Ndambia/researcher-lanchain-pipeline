# Running the Enhanced Document Pipeline

## Configuration Requirements

### 1. Environment Variables
The system supports multiple LLM providers. Set up the required environment variables based on your chosen provider:

#### OpenAI Configuration
```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL_NAME=gpt-3.5-turbo  # or other models like gpt-4
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MAX_OUTPUT_TOKENS=2000  # optional
OPENAI_MAX_CONTEXT_TOKENS=4096  # optional
OPENAI_TEMPERATURE=0.7  # optional
```

#### Local LLM Configuration (if using local models)
```env
LOCAL_LLM_MODEL=llama2-13b
LOCAL_LLM_URL=http://localhost:8000/v1
LOCAL_LLM_MAX_OUTPUT_TOKENS=2000  # optional
LOCAL_LLM_MAX_CONTEXT_TOKENS=8192  # optional
LOCAL_LLM_TEMPERATURE=0.7  # optional
```

#### Ollama Configuration (if using Ollama)
```env
OLLAMA_MODEL=llama3.1:latest
OLLAMA_HOST=localhost
OLLAMA_PORT=11434
OLLAMA_MAX_OUTPUT_TOKENS=2000  # optional
OLLAMA_MAX_CONTEXT_TOKENS=16384  # optional
OLLAMA_TEMPERATURE=0.7  # optional
```

### 2. Search Provider Configuration (Optional)
The system supports multiple search providers, with DuckDuckGo as the default (no API key required):

```env
DEFAULT_SEARCH_PROVIDER=duckduckgo  # Options: duckduckgo, tavily, serper, serpapi, google
TAVILY_API_KEY=your_key  # If using Tavily
SERPER_API_KEY=your_key  # If using Serper
SERPAPI_API_KEY=your_key  # If using SerpAPI
GOOGLE_API_KEY=your_key  # If using Google
GOOGLE_CSE_ID=your_cse_id  # If using Google
```

### 3. Dependencies
Install required packages:
```bash
pip install -r requirements.txt
```

## Command Line Arguments

The script supports the following command-line arguments:

```bash
python run.py [arguments]
```

Arguments:
- `--query`: Research query for content generation (default: "Impact of artificial intelligence on healthcare")
- `--pages`: Desired output length in pages
- `--style`: Style template to apply (choices: academic, business, technical; default: academic)
- `--output`: Path to save the final output content (default: output.md)

LLM Configuration Arguments:
- `--list-openai-models`: List available OpenAI models and exit
- `--set-openai-model`: Set a specific OpenAI model (e.g., gpt-4o-mini)
- `--set-llm-provider`: Set the LLM provider (choices: openai, local, ollama)
- `--set-ollama-model`: Set a specific Ollama model (e.g., llama3.1:latest)

## Expected Output

The pipeline generates several outputs in the `output` directory:

1. Research Output:
   - Location: `output/researches/`
   - Contains: Research summaries and source information

2. Final Report:
   - Location: `output/Final Report/`
   - Contains: Final generated document with applied style and formatting

3. Evaluation Results:
   - Location: `output/`
   - Format: JSON file containing quality scores and improvement suggestions

4. Logs:
   - Location: `output/logs/`
   - Contains: Detailed pipeline execution logs

## Example Usage

1. Basic usage with default settings:
```bash
python run.py --query "Impact of artificial intelligence on healthcare" --pages 5
```

2. Specify output style and location:
```bash
python run.py --query "Renewable energy sources" --pages 3 --style technical --output custom_output.md
```

3. Use a specific OpenAI model:
```bash
python run.py --set-openai-model gpt-4 --query "Climate change effects" --pages 4
```

4. Use Ollama as the LLM provider:
```bash
python run.py --set-llm-provider ollama --set-ollama-model llama3.1:latest --query "Space exploration" --pages 3
```

## Example Run Results

Here's an example of running the pipeline with a query about renewable energy:

```bash
python run.py --query "Renewable energy sources and sustainability" --pages 3 --style academic
```

The pipeline executes through several phases:

1. Research Phase:
   - Gathers and analyzes information from multiple sources
   - Generates research summaries and source documentation
   - Output saved to: `output/researches/renewable_energy_sources_and_sustainability.txt`

2. Planning Phase:
   - Creates structured outline
   - Quality Score: 0.88
   - Strong in structural organization (1.00)

3. Writing Phase:
   - Generates initial draft
   - Quality Score: 0.89
   - Strong in structural organization (1.00)

4. Enhancement Phase:
   - Improves content quality
   - Quality Score: 0.90
   - Enhances readability and coherence

5. Grammar and Style Phase:
   - Applies academic style formatting
   - Makes 41 grammar fixes
   - Maintains consistent paragraph structure

Final Output Quality Metrics:
- Overall Score: 0.90
- Dimension Scores:
  * Quality: 0.76
  * Citations: 0.90
  * Structure: 1.00
  * Consistency: 1.00
  * Readability: 1.00
  * Factual Integrity: 0.73

The pipeline generates:

1. A comprehensive research document in `output/Final Report/renewable_energy_sources_and_sustainability.md`
2. Detailed evaluation results in `output/renewable_energy_sources_and_sustainability_evaluation.json`
3. Complete execution logs in `output/logs/pipeline_[timestamp].log`

The final document maintains high topic continuity (score: 0.90) and demonstrates strong academic structure and formatting. The evaluation system suggests some improvements, primarily in factual verification and citation density.