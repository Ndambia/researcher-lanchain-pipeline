import os
from datetime import datetime
from enhanced_core import (
    enhanced_registry, ResearchOutput, PlanningOutput, WritingOutput,
    EnhancementOutput, StyleOutput, ReflectionOutput,
    ensure_directory, sanitize_filename
)
from enhanced_document_structure_system import enhanced_integrate_with_pipeline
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
import evaluation_framework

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
                    # Use existing config, only update if needed
                    if config_manager.config.provider != "openai":
                        config_manager.update_config(provider="openai")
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
    # Get max context tokens from config
    max_context_tokens = config_manager.config.max_context_tokens
    # Cap output tokens at 15K to stay well within model limits
    max_output_tokens = min(15000, config_manager.config.max_output_tokens)

    # Base budgets as percentages of max output tokens
    base_budgets = {
        "research": max_output_tokens,      # Full output tokens for research
        "planning": max_output_tokens // 4, # 25% for outline
        "writing": max_output_tokens,       # Full output tokens for content
        "enhancement": max_output_tokens,   # Full output tokens for refinement
        "grammar_style": max_output_tokens // 2, # 50% for style fixes
        "evaluation": max_output_tokens // 3,    # 33% for evaluation
        "reflection": max_output_tokens // 4     # 25% for feedback
    }
    
    # Scale budgets with page count but respect token limits
    module_budgets = {}
    for module, base_budget in base_budgets.items():
        # Scale research, writing, and enhancement modules with page count
        if module in ["research", "writing", "enhancement"]:
            # Scale but cap at max_output_tokens
            # Scale budget based on pages but cap at max_output_tokens
            module_budgets[module] = min(base_budget * num_pages // 33, max_output_tokens)
        else:
            # Other modules scale less aggressively and are capped
            # Scale other modules but keep within limits
            scaled_budget = int(base_budget + (base_budget * 0.2 * (num_pages - 1)))
            module_budgets[module] = min(scaled_budget, max_output_tokens)  # Same cap for consistency
            
    print(f"Token budgets adjusted for {num_pages} pages: {module_budgets}")

    try:
        # Initialize modules from enhanced registry
        research_module = enhanced_registry.get_module("research")
        planning_module = enhanced_registry.get_module("planning")
        writing_module = enhanced_registry.get_module("writing")
        enhancement_module = enhanced_registry.get_module("enhancement")
        grammar_style_module = enhanced_registry.get_module("grammar_style")
        reflection_module = enhanced_registry.get_module("reflection")
        evaluation_module = enhanced_registry.get_module("evaluation")

        # Create pipeline for document structure integration
        class Pipeline:
            def __init__(self):
                self.callbacks = {}
                self.context = enhanced_registry.context_manager
                logger.info("Pipeline initialized with enhanced registry context")
                
            def add_callback(self, phase: str, callback) -> None:
                """Register a callback for a specific pipeline phase."""
                if phase not in self.callbacks:
                    self.callbacks[phase] = []
                self.callbacks[phase].append(callback)
                logger.info(f"Callback registered for phase: {phase}")
                
            def trigger_callbacks(self, phase: str, progress: float, data: dict) -> None:
                """Trigger all callbacks registered for a specific phase."""
                if phase in self.callbacks:
                    logger.info(f"Triggering {len(self.callbacks[phase])} callbacks for phase: {phase}")
                    for callback in self.callbacks[phase]:
                        try:
                            callback(phase, progress, data)
                        except Exception as e:
                            logger.error(f"Error in {phase} callback: {str(e)}")
                            
            def get_context(self) -> dict:
                """Get the current pipeline context."""
                return self.context.context

        pipeline = Pipeline()
        
        # Load document structure configuration
        doc_config = config_manager.config.document_structure
        if not doc_config.enabled:
            logger.warning("Document structure features are disabled in configuration")
        else:
            logger.info("Initializing enhanced document structure integration")
            enhanced_integrate_with_pipeline(pipeline, enhanced_registry.context_manager)
        
        # Initialize connections between modules (for evaluation framework)
        try:
            # Create connections between modules if they support the required interfaces
            if hasattr(evaluation_module, "framework"):
                if hasattr(grammar_style_module, "get_interface"):
                    evaluation_module.framework.connect_component("paragraph_grammar", grammar_style_module.get_interface())
                if hasattr(research_module, "get_citation_interface"):
                    evaluation_module.framework.connect_component("citation", research_module.get_citation_interface())
            logger.info("Evaluation framework connections established")
        except Exception as e:
            logger.warning(f"Failed to establish some evaluation framework connections: {e}")

        # --- Research Phase ---
        print("\n--- Research Phase ---")
        # Log the original query
        logger.info(f"Starting pipeline with original query: '{args.query}'")
        
        # Initialize research phase with pipeline integration
        try:
            research_output: ResearchOutput = research_module.process(
                args.query,
                num_pages=num_pages,
                max_output_tokens=module_budgets["research"]
            )
            pipeline.trigger_callbacks("research", 1.0, {
                "phase": "research",
                "output": research_output,
                "query": args.query
            })
        except Exception as e:
            logger.error(f"Research phase failed: {str(e)}")
            raise
        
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
        # Execute planning phase with pipeline integration
        try:
            pipeline.trigger_callbacks("planning", 0.1, {
                "phase": "planning",
                "input": research_output
            })
            
            planning_output: PlanningOutput = planning_module.process(
                research_output,
                max_output_tokens=module_budgets["planning"]
            )
            
            pipeline.trigger_callbacks("planning", 0.9, {
                "phase": "planning",
                "output": planning_output
            })
        except Exception as e:
            logger.error(f"Planning phase failed: {str(e)}")
            raise
        print("Outline Sections:", [s.title for s in planning_output.outline])
        # Evaluate planning output
        print("\n--- Planning Evaluation ---")
        planning_evaluation = evaluation_module.process(
            planning_output,
            max_output_tokens=module_budgets["evaluation"],
            context={"phase": "planning", "num_pages": num_pages}
        )
        print(f"Planning Quality Score: {planning_evaluation['overall_score']:.2f}")
        print(f"Planning Evaluation Summary: {planning_evaluation['evaluation_summary']}")
        
        # Reflect on planning
        planning_reflection: ReflectionOutput = planning_module.reflect(planning_output)
        print("Planning Reflection:", planning_reflection.suggested_actions)
        
        # Incorporate evaluation suggestions into reflection
        if planning_evaluation['improvement_suggestions'] and len(planning_evaluation['improvement_suggestions']) > 0:
            print("Planning Improvement Suggestions:", planning_evaluation['improvement_suggestions'][0]['suggestion'])

        # --- Writing Phase ---
        print("\n--- Writing Phase ---")
        logger.info(f"Starting writing phase for topic: '{planning_output.original_query}'")
        # Execute writing phase with pipeline integration
        try:
            pipeline.trigger_callbacks("writing", 0.1, {
                "phase": "writing",
                "input": planning_output
            })
            
            writing_output: WritingOutput = writing_module.process(
                planning_output,
                max_output_tokens=module_budgets["writing"]
            )
            
            pipeline.trigger_callbacks("writing", 0.9, {
                "phase": "writing",
                "output": writing_output
            })
        except Exception as e:
            logger.error(f"Writing phase failed: {str(e)}")
            raise
        print("Draft Text (first 500 chars):\n", writing_output.draft_text[:500] + "...")
        # Evaluate writing output
        print("\n--- Writing Evaluation ---")
        writing_evaluation = evaluation_module.process(
            writing_output,
            max_output_tokens=module_budgets["evaluation"],
            context={"phase": "writing", "num_pages": num_pages}
        )
        print(f"Writing Quality Score: {writing_evaluation['overall_score']:.2f}")
        print(f"Writing Evaluation Summary: {writing_evaluation['evaluation_summary']}")
        
        writing_reflection: ReflectionOutput = writing_module.reflect(writing_output)
        print("Writing Reflection:", writing_reflection.suggested_actions)
        
        # Incorporate evaluation suggestions into reflection
        if writing_evaluation['improvement_suggestions'] and len(writing_evaluation['improvement_suggestions']) > 0:
            print("Writing Improvement Suggestions:", writing_evaluation['improvement_suggestions'][0]['suggestion'])

        # --- Enhancement Phase ---
        print("\n--- Enhancement Phase ---")
        logger.info(f"Starting enhancement phase for topic: '{writing_output.original_query}'")
        
        # Execute enhancement phase with pipeline integration
        try:
            pipeline.trigger_callbacks("enhancement", 0.1, {
                "phase": "enhancement",
                "input": writing_output,
                "current_module": "enhancement",
                "current_section": ""
            })
            
            enhancement_output: EnhancementOutput = enhancement_module.process(
                writing_output,
                max_output_tokens=module_budgets["enhancement"]
            )
            
            pipeline.trigger_callbacks("enhancement", 0.9, {
                "phase": "enhancement",
                "output": enhancement_output,
                "current_module": "enhancement",
                "current_section": ""
            })
        except Exception as e:
            logger.error(f"Enhancement phase failed: {str(e)}")
            raise
        print("Improved Text (first 500 chars):\n", enhancement_output.improved_text[:500] + "...")
        # Evaluate enhancement output
        print("\n--- Enhancement Evaluation ---")
        enhancement_evaluation = evaluation_module.process(
            enhancement_output,
            max_output_tokens=module_budgets["evaluation"],
            context={"phase": "enhancement", "num_pages": num_pages}
        )
        print(f"Enhancement Quality Score: {enhancement_evaluation['overall_score']:.2f}")
        print(f"Enhancement Evaluation Summary: {enhancement_evaluation['evaluation_summary']}")
        
        enhancement_reflection: ReflectionOutput = enhancement_module.reflect(enhancement_output)
        print("Enhancement Reflection:", enhancement_reflection.suggested_actions)
        
        # Incorporate evaluation suggestions into reflection
        if enhancement_evaluation['improvement_suggestions'] and len(enhancement_evaluation['improvement_suggestions']) > 0:
            print("Enhancement Improvement Suggestions:", enhancement_evaluation['improvement_suggestions'][0]['suggestion'])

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
        # Evaluate style output
        print("\n--- Style Evaluation ---")
        style_evaluation = evaluation_module.process(
            style_output,
            max_output_tokens=module_budgets["evaluation"],
            context={"phase": "style", "num_pages": num_pages, "style": args.style}
        )
        print(f"Style Quality Score: {style_evaluation['overall_score']:.2f}")
        print(f"Style Evaluation Summary: {style_evaluation['evaluation_summary']}")
        
        style_reflection: ReflectionOutput = grammar_style_module.reflect(style_output)
        print("Style Reflection:", style_reflection.suggested_actions)
        
        # Incorporate evaluation suggestions into reflection
        if style_evaluation['improvement_suggestions'] and len(style_evaluation['improvement_suggestions']) > 0:
            print("Style Improvement Suggestions:", style_evaluation['improvement_suggestions'][0]['suggestion'])

        # --- Final Evaluation and Reflection ---
        print("\n--- Final Evaluation and Reflection ---")
        logger.info(f"Starting final evaluation for topic: '{style_output.original_query}'")
        
        # Final comprehensive evaluation
        final_evaluation = evaluation_module.process(
            style_output.final_text,
            max_output_tokens=module_budgets["evaluation"],
            context={"phase": "final", "num_pages": num_pages, "style": args.style, "original_query": style_output.original_query},
            detailed=True  # Get detailed results for final evaluation
        )
        
        print(f"Final Content Quality Score: {final_evaluation['overall_score']:.2f}")
        print(f"Final Evaluation Summary: {final_evaluation['evaluation_summary']}")
        
        # Print dimension scores
        print("\nQuality Dimension Scores:")
        for dimension, score in final_evaluation['dimension_scores'].items():
            print(f"- {dimension}: {score:.2f}")
        
        # Top 3 improvement suggestions
        if final_evaluation['improvement_suggestions']:
            print("\nTop Improvement Suggestions:")
            for i, suggestion in enumerate(final_evaluation['improvement_suggestions'][:3], 1):
                print(f"{i}. {suggestion['suggestion']}")
        
        # Final reflection incorporating evaluation results
        reflection_input = {
            "final_text": style_output.final_text,
            "original_query": style_output.original_query,
            "evaluation_results": final_evaluation
        }
        
        logger.info(f"Starting final reflection for topic: '{style_output.original_query}'")
        final_reflection: ReflectionOutput = reflection_module.process(reflection_input, max_output_tokens=module_budgets["reflection"])
        print("Final System Reflection Score:", final_reflection.score)
        print("Final Suggested Actions:", final_reflection.suggested_actions)
        
        # Get the sanitized query name
        from enhanced_core import get_standard_output_path
        
        # Define a single standardized path for the final report
        final_report_path = get_standard_output_path(FINAL_REPORT_DIR, args.query, extension="md")
        
        # Only use a custom path if explicitly provided and different from the default "output.md"
        output_path = args.output if args.output != "output.md" else final_report_path
        
        logger.info(f"Final report will be saved to: {final_report_path}")
        if output_path != final_report_path:
            logger.info(f"Custom output path specified: {output_path}")
        
        print(f"\n--- Saving Final Output ---")
        try:
            # Only save to one location - either the custom path or the standard Final Report directory
            target_path = output_path
            
            # Check if the final_report_path already exists, to avoid duplicate outputs
            if os.path.exists(final_report_path) and output_path != final_report_path:
                logger.info(f"Final report already exists at: {final_report_path}, using this as the primary output")
                target_path = final_report_path
            
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write(style_output.final_text)
            print(f"Final content saved to: {os.path.abspath(target_path)}")
        except Exception as e:
            print(f"Error saving output file: {e}")
            logger.error(f"Error saving output file: {e}")
            
        # Save evaluation results with the document
        evaluation_filename = f"{sanitize_filename(args.query)}_evaluation.json"
        evaluation_path = os.path.join(OUTPUT_DIR, evaluation_filename)
        
        try:
            import json
            with open(evaluation_path, 'w', encoding='utf-8') as f:
                # Create a simplified version of the evaluation results for storage
                simplified_evaluation = {
                    "overall_score": final_evaluation['overall_score'],
                    "dimension_scores": final_evaluation['dimension_scores'],
                    "improvement_suggestions": final_evaluation['improvement_suggestions'],
                    "evaluation_summary": final_evaluation['evaluation_summary'],
                    "timestamp": datetime.now().isoformat()
                }
                json.dump(simplified_evaluation, f, indent=2)
            print(f"Evaluation results saved to: {os.path.abspath(evaluation_path)}")
        except Exception as e:
            logger.error(f"Error saving evaluation results: {e}")
        
        # Use evaluation framework's topic continuity validation from final_evaluation
        # Extract factual integrity and relevance scores as indicators of topic continuity
        factual_score = final_evaluation['dimension_scores'].get('factual_integrity', 0)
        relevance_score = final_evaluation['dimension_scores'].get('quality', 0)
        
        # Calculate topic continuity score (combining with traditional approach)
        original_query_terms = set(term.lower() for term in args.query.split() if len(term) > 3)
        final_content_lower = style_output.final_text.lower()
        matching_terms = [term for term in original_query_terms if term in final_content_lower]
        term_match_ratio = len(matching_terms) / len(original_query_terms) if original_query_terms else 1.0
        
        # Combined topic continuity score
        topic_continuity_score = (term_match_ratio * 0.6) + (factual_score * 0.2) + (relevance_score * 0.2)
        
        if topic_continuity_score < 0.7:
            logger.warning(f"TOPIC DRIFT DETECTED in final output! Original query: '{args.query}'")
            logger.warning(f"Topic continuity score: {topic_continuity_score:.2f}")
            print("\n⚠️ WARNING: Potential topic drift detected in final content!")
            print(f"Original query: '{args.query}'")
            print(f"Topic continuity score: {topic_continuity_score:.2f}")
        else:
            logger.info(f"Topic continuity maintained. Score: {topic_continuity_score:.2f}")
            print(f"\n✅ Topic continuity successfully maintained (score: {topic_continuity_score:.2f})")

    except Exception as e:
        print(f"\nAn error occurred during the pipeline execution: {e}")
    finally:
        # Ensure local LLM server is stopped if it was started
        server_manager.stop_all()
        print("\nContent generation pipeline finished.")

if __name__ == "__main__":
    main()