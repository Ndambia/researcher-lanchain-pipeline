import os
from core import registry, ResearchOutput, PlanningOutput, WritingOutput, EnhancementOutput, ReflectionOutput
from config import config_manager
from llm_server import server_manager
import argparse

# Explicitly import all modules to ensure they are registered
import research
import planning
import writing
import enhancement
import reflection

def main():
    parser = argparse.ArgumentParser(description="Run the LangChain Content Generation System.")
    parser.add_argument("--query", type=str, default="Impact of artificial intelligence on healthcare",
                        help="The research query for the content generation.")
    parser.add_argument("--list-openai-models", action="store_true",
                        help="List available OpenAI models and exit.")
    parser.add_argument("--set-openai-model", type=str,
                        help="Set a specific OpenAI model to use (e.g., gpt-4o-mini).")
    parser.add_argument("--set-llm-provider", type=str, choices=["openai", "local"],
                        help="Set the LLM provider (openai or local).")
    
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

    print(f"Starting content generation for query: '{args.query}'")
    print(f"Using LLM provider: {config_manager.config.provider} with model: {config_manager.config.model_name}")
    print(f"Max output tokens: {config_manager.config.max_output_tokens}, Max context tokens: {config_manager.config.max_context_tokens}")

    # --- Dynamic Token Budgets per Module ---
    # These can be adjusted based on the task's needs
    module_budgets = {
        "research": 1000,   # More tokens for detailed research notes
        "planning": 500,    # Less for structured outline
        "writing": 4000,    # More for generating long-form text
        "enhancement": 2000, # Sufficient for refining a draft
        "reflection": 500   # Enough for concise feedback
    }

    try:
        # Initialize modules
        research_module = registry.get_module("research")
        planning_module = registry.get_module("planning")
        writing_module = registry.get_module("writing")
        enhancement_module = registry.get_module("enhancement")
        reflection_module = registry.get_module("reflection")

        # --- Research Phase ---
        print("\n--- Research Phase ---")
        research_output: ResearchOutput = research_module.process(args.query, max_output_tokens=module_budgets["research"])
        print("Research Summary:", research_output.research_summary)
        research_reflection: ReflectionOutput = research_module.reflect(research_output)
        print("Research Reflection:", research_reflection.suggested_actions)

        # --- Planning Phase ---
        print("\n--- Planning Phase ---")
        planning_output: PlanningOutput = planning_module.process(research_output, max_output_tokens=module_budgets["planning"])
        print("Outline Sections:", [s.title for s in planning_output.outline])
        planning_reflection: ReflectionOutput = planning_module.reflect(planning_output)
        print("Planning Reflection:", planning_reflection.suggested_actions)

        # --- Writing Phase ---
        print("\n--- Writing Phase ---")
        writing_output: WritingOutput = writing_module.process(planning_output, max_output_tokens=module_budgets["writing"])
        print("Draft Text (first 500 chars):\n", writing_output.draft_text[:500] + "...")
        writing_reflection: ReflectionOutput = writing_module.reflect(writing_output)
        print("Writing Reflection:", writing_reflection.suggested_actions)

        # --- Enhancement Phase ---
        print("\n--- Enhancement Phase ---")
        enhancement_output: EnhancementOutput = enhancement_module.process(writing_output, max_output_tokens=module_budgets["enhancement"])
        print("Improved Text (first 500 chars):\n", enhancement_output.improved_text[:500] + "...")
        enhancement_reflection: ReflectionOutput = enhancement_module.reflect(enhancement_output)
        print("Enhancement Reflection:", enhancement_reflection.suggested_actions)

        # --- Final Reflection ---
        print("\n--- Final Reflection ---")
        final_reflection: ReflectionOutput = reflection_module.process(enhancement_output, max_output_tokens=module_budgets["reflection"])
        print("Final System Reflection Score:", final_reflection.score)
        print("Final Suggested Actions:", final_reflection.suggested_actions)

    except Exception as e:
        print(f"\nAn error occurred during the pipeline execution: {e}")
    finally:
        # Ensure local LLM server is stopped if it was started
        server_manager.stop_all()
        print("\nContent generation pipeline finished.")

if __name__ == "__main__":
    main()