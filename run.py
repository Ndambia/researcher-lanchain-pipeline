import os
from datetime import datetime
from core import (
    registry, ResearchOutput, PlanningOutput, WritingOutput,
    EnhancementOutput, StyleOutput, ReflectionOutput,
    ensure_directory, sanitize_filename
)
import logging
from config import config_manager
from llm_server import server_manager
import argparse

# Explicitly import all modules to ensure they are registered
import research
import planning
import writing
import enhancement
import grammar_style
import reflection

# Create output directories
OUTPUT_DIR = "output"
RESEARCH_DIR = os.path.join(OUTPUT_DIR, "researches")
LOGS_DIR = os.path.join(OUTPUT_DIR, "logs")
FINAL_REPORT_DIR = os.path.join(OUTPUT_DIR, "Final Report")

# Ensure output directories exist
ensure_directory(RESEARCH_DIR)
ensure_directory(LOGS_DIR)
ensure_directory(FINAL_REPORT_DIR)

# Configure logging
current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
log_file = os.path.join(LOGS_DIR, f"pipeline_{current_time}.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()  # Keep console output
    ]
)
logger = logging.getLogger("content_pipeline")

def main():
    parser = argparse.ArgumentParser(description="Run the LangChain Content Generation System.")
    parser.add_argument("--query", type=str, default="Impact of artificial intelligence on healthcare",
                        help="The research query for the content generation.")
    parser.add_argument("--list-openai-models", action="store_true",
                        help="List available OpenAI models and exit.")
    parser.add_argument("--set-openai-model", type=str,
                        help="Set a specific OpenAI model to use (e.g., gpt-4o-mini).")
    parser.add_argument("--set-llm-provider", type=str, choices=["openai", "local", "ollama"],
                        help="Set the LLM provider (openai, local, or ollama).")
    parser.add_argument("--set-ollama-model", type=str,
                        help="Set a specific Ollama model to use (e.g., llama3.1:latest).")
    parser.add_argument("--pages", type=int, default=None,
                        help="Desired output length in pages.")
    parser.add_argument("--style", type=str, default="academic",
                        choices=["academic", "business", "technical"],
                        help="Style template to apply (academic, business, technical).")
    parser.add_argument("--output", type=str, default="output.md",
                        help="Path to save the final output content.")
    
    args = parser.parse_args()

    if args.list_openai_models:
        print("Fetching available OpenAI models...")
        models = config_manager.list_openai_models()
        if models:
            print("\nAvailable OpenAI Models:")
            for model_id, model_type in models:
                print(f"- {model_id} (Type: {model_type})")
        else:
            print("No OpenAI models found or API not configured correctly.")
        return

    if args.set_openai_model:
        print(f"Attempting to set OpenAI model to: {args.set_openai_model}")
        try:
            config_manager.update_config(provider="openai", model_name=args.set_openai_model)
            print(f"OpenAI model set to {config_manager.config.model_name}")
        except Exception as e:
            print(f"Failed to set OpenAI model: {e}")
        return

    if args.set_llm_provider:
        print(f"Attempting to set LLM provider to: {args.set_llm_provider}")
        try:
            config_manager.update_config(provider=args.set_llm_provider)
            print(f"LLM provider set to {config_manager.config.provider}")
        except Exception as e:
            print(f"Failed to set LLM provider: {e}")
        return
        
    if args.set_ollama_model:
        print(f"Attempting to set Ollama model to: {args.set_ollama_model}")
        try:
            # First make sure we're using the Ollama provider
            config_manager.update_config(provider="ollama", model_name=args.set_ollama_model)
            print(f"Ollama model set to {config_manager.config.model_name}")
        except Exception as e:
            print(f"Failed to set Ollama model: {e}")
        return

    # Ask user to select LLM provider
    print("\nSelect LLM provider:")
    print("1. Local LLM (Ollama)")
    print("2. OpenAI")
    while True:
        try:
            provider_choice = input("Enter your choice (1 or 2): ")
            if provider_choice == "1":
                # Configure for Ollama
                config_manager.update_config(
                    provider="ollama",
                    model_name="llama3.1:latest",
                    api_base=f"http://localhost:{os.getenv('OLLAMA_PORT', '11434')}",
                    additional_params={
                        "temperature": 0.7
                    }
                )
                break
            elif provider_choice == "2":
                # Configure for OpenAI
                try:
                    config_manager.update_config(
                        provider="openai",
                        model_name=os.getenv("OPENAI_MODEL_NAME", "gpt-3.5-turbo"),
                        api_key=os.getenv("OPENAI_API_KEY"),  # Explicitly include the API key
                        api_base=os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"),
                        additional_params={
                            "temperature": 0.7
                        }
                    )
                    print(f"LLM provider set to {config_manager.config.provider} with model: {config_manager.config.model_name}")
                except Exception as e:
                    print(f"Failed to set OpenAI provider: {e}")
                    continue  # Stay in the loop to let the user choose again
                break
            else:
                print("Please enter 1 or 2.")
        except ValueError:
            print("Invalid input. Please enter 1 or 2.")

    num_pages = args.pages
    if num_pages is None:
        while True:
            try:
                num_pages_input = input("Enter the desired output length in pages: ")
                num_pages = int(num_pages_input)
                if num_pages <= 0:
                    print("Please enter a positive number of pages.")
                else:
                    break
            except ValueError:
                print("Invalid input. Please enter a number.")
    
    print(f"Starting content generation for query: '{args.query}' with desired output length of {num_pages} pages.")
    print(f"Using LLM provider: {config_manager.config.provider} with model: {config_manager.config.model_name}")
    print(f"Max output tokens: {config_manager.config.max_output_tokens}, Max context tokens: {config_manager.config.max_context_tokens}")

    # --- Dynamic Token Budgets per Module ---
    # Scale token budgets based on the number of pages
    base_budgets = {
        "research": 1000,   # Base tokens for detailed research notes
        "planning": 500,    # Base for structured outline
        "writing": 4000,    # Base for generating long-form text
        "enhancement": 2000, # Base for refining a draft
        "grammar_style": 2000, # Base for grammar and style enforcement
        "reflection": 500   # Base for concise feedback
    }
    
    # Scale token budgets with page count
    module_budgets = {}
    for module, base_budget in base_budgets.items():
        # Scale research, writing, and enhancement modules with page count
        if module in ["research", "writing", "enhancement"]:
            module_budgets[module] = base_budget * num_pages
        else:
            # Planning and reflection scale less aggressively
            module_budgets[module] = int(base_budget + (base_budget * 0.2 * (num_pages - 1)))
            
    print(f"Token budgets adjusted for {num_pages} pages: {module_budgets}")

    try:
        # Initialize modules
        research_module = registry.get_module("research")
        planning_module = registry.get_module("planning")
        writing_module = registry.get_module("writing")
        enhancement_module = registry.get_module("enhancement")
        grammar_style_module = registry.get_module("grammar_style")
        reflection_module = registry.get_module("reflection")

        # --- Research Phase ---
        print("\n--- Research Phase ---")
        # Log the original query
        logger.info(f"Starting pipeline with original query: '{args.query}'")
        
        research_output: ResearchOutput = research_module.process(
            args.query,
            num_pages=num_pages,
            max_output_tokens=module_budgets["research"]
        )
        
        # Verify the original query was stored
        if not hasattr(research_output, 'original_query') or not research_output.original_query:
            logger.error("Original query was not stored in ResearchOutput")
            research_output.original_query = args.query
        
        logger.info(f"Research phase completed, maintaining topic: '{research_output.original_query}'")
        # Save research output immediately after research phase
        research_filename = f"{sanitize_filename(args.query)}.txt"
        research_path = os.path.join(RESEARCH_DIR, research_filename)
        logger.info(f"Saving research output to: {research_path}")
        try:
            with open(research_path, 'w', encoding='utf-8') as f:
                f.write(f"Research Query: {args.query}\n\n")
                f.write("Research Summary:\n")
                for point in research_output.research_summary:
                    f.write(f"- {point}\n")
                f.write("\nSources:\n")
                for source in research_output.sources:
                    f.write(f"\n{source.source_id}: {source.title}\n")
                    f.write(f"URL: {source.url}\n")
                    f.write(f"Confidence: {source.confidence_score}\n")
                    f.write(f"Snippet: {source.snippet}\n")
            print(f"Research output saved to: {os.path.abspath(research_path)}")
        except Exception as e:
            logger.error(f"Error saving research output: {e}")

        print("Research Summary:", research_output.research_summary)
        research_reflection: ReflectionOutput = research_module.reflect(research_output)
        print("Research Reflection:", research_reflection.suggested_actions)

        # --- Planning Phase ---
        print("\n--- Planning Phase ---")
        logger.info(f"Starting planning phase for topic: '{research_output.original_query}'")
        planning_output: PlanningOutput = planning_module.process(research_output, max_output_tokens=module_budgets["planning"])
        print("Outline Sections:", [s.title for s in planning_output.outline])
        planning_reflection: ReflectionOutput = planning_module.reflect(planning_output)
        print("Planning Reflection:", planning_reflection.suggested_actions)

        # --- Writing Phase ---
        print("\n--- Writing Phase ---")
        logger.info(f"Starting writing phase for topic: '{planning_output.original_query}'")
        writing_output: WritingOutput = writing_module.process(planning_output, max_output_tokens=module_budgets["writing"])
        print("Draft Text (first 500 chars):\n", writing_output.draft_text[:500] + "...")
        writing_reflection: ReflectionOutput = writing_module.reflect(writing_output)
        print("Writing Reflection:", writing_reflection.suggested_actions)

        # --- Enhancement Phase ---
        print("\n--- Enhancement Phase ---")
        logger.info(f"Starting enhancement phase for topic: '{writing_output.original_query}'")
        enhancement_output: EnhancementOutput = enhancement_module.process(writing_output, max_output_tokens=module_budgets["enhancement"])
        print("Improved Text (first 500 chars):\n", enhancement_output.improved_text[:500] + "...")
        enhancement_reflection: ReflectionOutput = enhancement_module.reflect(enhancement_output)
        print("Enhancement Reflection:", enhancement_reflection.suggested_actions)

        # --- Grammar and Style Phase ---
        print("\n--- Grammar and Style Phase ---")
        logger.info(f"Starting grammar and style phase for topic: '{enhancement_output.original_query}'")
        style_output: StyleOutput = grammar_style_module.process(
            enhancement_output,
            style=args.style,
            max_output_tokens=module_budgets["grammar_style"]
        )
        print("Final Text (first 500 chars):\n", style_output.final_text[:500] + "...")
        print("Grammar Fixes:", len(style_output.grammar_fixes))
        print("Paragraph Structure:", "Issues detected" if style_output.paragraph_structure.get("structure_issues") else "No issues")
        style_reflection: ReflectionOutput = grammar_style_module.reflect(style_output)
        print("Style Reflection:", style_reflection.suggested_actions)

        # --- Final Reflection ---
        print("\n--- Final Reflection ---")
        logger.info(f"Starting final reflection for topic: '{style_output.original_query}'")
        final_reflection: ReflectionOutput = reflection_module.process(style_output, max_output_tokens=module_budgets["reflection"])
        print("Final System Reflection Score:", final_reflection.score)
        print("Final Suggested Actions:", final_reflection.suggested_actions)
        
        # Save the final enhanced content to the Final Report directory with query name
        final_report_filename = f"{sanitize_filename(args.query)}.md"
        final_report_path = os.path.join(FINAL_REPORT_DIR, final_report_filename)
        
        # Override with custom path if specified and not the default
        output_path = args.output if args.output != "output.md" else final_report_path
        
        print(f"\n--- Saving Final Output ---")
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(style_output.final_text)
            print(f"Final content saved to: {os.path.abspath(output_path)}")
            
            # If using a custom path, also save to the standard Final Report directory
            if output_path != final_report_path:
                with open(final_report_path, 'w', encoding='utf-8') as f:
                    f.write(style_output.final_text)
                print(f"Final report also saved to: {os.path.abspath(final_report_path)}")
        except Exception as e:
            print(f"Error saving output file: {e}")
            logger.error(f"Error saving output file: {e}")
            
        # Final topic continuity validation
        logger.info(f"Validating final topic continuity for: '{args.query}'")
        
        # Simple validation to check if key terms from original query appear in final content
        original_query_terms = set(term.lower() for term in args.query.split() if len(term) > 3)
        final_content_lower = style_output.final_text.lower()
        matching_terms = [term for term in original_query_terms if term in final_content_lower]
        topic_match_ratio = len(matching_terms) / len(original_query_terms) if original_query_terms else 1.0
        
        if topic_match_ratio < 0.7:
            logger.warning(f"TOPIC DRIFT DETECTED in final output! Original query: '{args.query}'")
            logger.warning(f"Only {len(matching_terms)}/{len(original_query_terms)} key terms found in final content")
            print("\n⚠️ WARNING: Potential topic drift detected in final content!")
            print(f"Original query: '{args.query}'")
            print(f"Topic alignment score: {topic_match_ratio:.2f}")
        else:
            logger.info(f"Topic continuity maintained. Alignment score: {topic_match_ratio:.2f}")
            print(f"\n✅ Topic continuity successfully maintained (score: {topic_match_ratio:.2f})")

    except Exception as e:
        print(f"\nAn error occurred during the pipeline execution: {e}")
    finally:
        # Ensure local LLM server is stopped if it was started
        server_manager.stop_all()
        print("\nContent generation pipeline finished.")

if __name__ == "__main__":
    main()