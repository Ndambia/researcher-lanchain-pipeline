import os
import sys
from core import registry, ResearchOutput, PlanningOutput, WritingOutput, EnhancementOutput, ReflectionOutput
from config import config_manager
import logging

# Import all modules to ensure they are registered
import research
import planning
import writing
import enhancement
import reflection

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("topic_continuity_test")

def test_topic_continuity(query, drifted_text=None):
    """
    Test the topic continuity enforcement mechanism.
    
    Args:
        query (str): The original query to test with
        drifted_text (str, optional): If provided, will replace the research summary 
                                      with off-topic content to simulate drift
    """
    print(f"\n\n{'='*80}")
    print(f"TESTING TOPIC CONTINUITY FOR: '{query}'")
    print(f"{'='*80}\n")
    
    # Initialize modules
    research_module = registry.get_module("research")
    planning_module = registry.get_module("planning")
    writing_module = registry.get_module("writing")
    enhancement_module = registry.get_module("enhancement")
    
    # --- Research Phase ---
    print("\n--- Research Phase ---")
    research_output = research_module.process(query, num_pages=1)
    
    # Optionally inject topic drift for testing
    if drifted_text:
        print("\n[TEST] Injecting topic drift in research output to simulate drift")
        original_summary = research_output.research_summary
        research_output.research_summary = [drifted_text] * len(original_summary)
        
    print(f"Original Query: '{research_output.original_query}'")
    print(f"Research Summary (first point): {research_output.research_summary[0] if research_output.research_summary else 'None'}")
    
    # --- Planning Phase ---
    print("\n--- Planning Phase ---")
    try:
        planning_output = planning_module.process(research_output)
        print(f"Original Query in Planning: '{planning_output.original_query}'")
        print(f"Outline Sections: {[s.title for s in planning_output.outline]}")
    except Exception as e:
        print(f"Planning Phase Error: {e}")
        print("Topic drift was likely detected and prevented further processing")
        return
    
    # --- Writing Phase ---
    print("\n--- Writing Phase ---")
    try:
        writing_output = writing_module.process(planning_output)
        print(f"Original Query in Writing: '{writing_output.original_query}'")
        print(f"Draft Text (first 200 chars): {writing_output.draft_text[:200] + '...' if writing_output.draft_text else 'None'}")
    except Exception as e:
        print(f"Writing Phase Error: {e}")
        print("Topic drift was likely detected and prevented further processing")
        return
    
    # --- Enhancement Phase ---
    print("\n--- Enhancement Phase ---")
    try:
        enhancement_output = enhancement_module.process(writing_output)
        print(f"Original Query in Enhancement: '{enhancement_output.original_query}'")
        print(f"Improved Text (first 200 chars): {enhancement_output.improved_text[:200] + '...' if enhancement_output.improved_text else 'None'}")
    except Exception as e:
        print(f"Enhancement Phase Error: {e}")
        print("Topic drift was likely detected and prevented further processing")
        return
    
    # Final topic continuity validation
    print("\n--- Final Topic Validation ---")
    
    # Simple validation to check if key terms from original query appear in final content
    original_query_terms = set(term.lower() for term in query.split() if len(term) > 3)
    final_content_lower = enhancement_output.improved_text.lower()
    matching_terms = [term for term in original_query_terms if term in final_content_lower]
    topic_match_ratio = len(matching_terms) / len(original_query_terms) if original_query_terms else 1.0
    
    print(f"Topic continuity score: {topic_match_ratio:.2f}")
    print(f"Query terms found: {matching_terms}")
    print(f"Query terms missing: {[term for term in original_query_terms if term not in matching_terms]}")
    
    if topic_match_ratio < 0.7:
        print("\n⚠️ WARNING: Topic drift detected in final content!")
        print(f"Original query: '{query}'")
        print(f"Topic alignment score: {topic_match_ratio:.2f}")
    else:
        print(f"\n✅ Topic continuity successfully maintained (score: {topic_match_ratio:.2f})")

def main():
    # Test case 1: Normal operation (should maintain topic)
    test_topic_continuity("Benefits of renewable energy")
    
    # Test case 2: Simulated topic drift (should detect and warn)
    off_topic_text = "Social media has transformed how people communicate. Platforms like Facebook, Twitter, and Instagram have billions of users worldwide. These platforms have changed how businesses market their products and services."
    test_topic_continuity("Benefits of renewable energy", drifted_text=off_topic_text)
    
if __name__ == "__main__":
    main()