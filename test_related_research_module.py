"""
Test script for the Related Research Module.

This script tests the functionality of the Related Research Module wrapper:
1. Module initialization
2. Input validation
3. Processing with sample input
4. Reflection on output
"""

import os
from dotenv import load_dotenv
import sys
from related_research import RelatedResearchModule

def main():
    # Load environment variables
    load_dotenv()
    
    print("\n===== Testing Related Research Module =====")
    
    # Create module instance
    module = RelatedResearchModule()
    
    # Test input validation
    print("\n----- Testing Input Validation -----")
    
    valid_input = {
        "document_content": """
# Introduction
This document explores the topic of Artificial Intelligence in Healthcare and its implications.

# Background
The field of AI in Healthcare has seen significant developments in recent years.

# Methodology
This research employed a mixed-methods approach to investigate AI applications in healthcare.

# Results
The findings suggest several important implications for healthcare providers.

# Discussion
The integration of AI in healthcare presents both opportunities and challenges.

# Conclusion
In conclusion, AI in Healthcare represents an important area for further investigation.
""",
        "primary_topic": "Artificial Intelligence in Healthcare"
    }
    
    invalid_input_1 = "Not a dictionary"
    invalid_input_2 = {"document_content": ""}
    invalid_input_3 = {"primary_topic": ""}
    
    print(f"Valid input validation result: {module.validate_input(valid_input)}")
    print(f"Invalid input 1 validation result: {module.validate_input(invalid_input_1)}")
    print(f"Invalid input 2 validation result: {module.validate_input(invalid_input_2)}")
    print(f"Invalid input 3 validation result: {module.validate_input(invalid_input_3)}")
    
    # Test processing
    print("\n----- Testing Processing -----")
    
    try:
        print("Processing sample input...")
        # Use smaller parameters for quicker testing
        output = module.process(
            valid_input,
            depth=1,
            breadth=2,
            max_sources_per_topic=2,
            relevance_threshold=0.6
        )
        
        # Display results
        print(f"\nProcessing completed successfully!")
        print(f"Enhanced content length: {len(output['enhanced_content'])} characters")
        print(f"Number of citations: {len(output['citations'].get('citation_keys', {}))}")
        print(f"Number of related topics: {len(output['topic_map'].related_topics)}")
        print(f"Number of research recommendations: {len(output['recommendations'])}")
        print(f"Number of cross-discipline connections: {len(output['cross_discipline_connections'])}")
        
        # Test reflection
        print("\n----- Testing Reflection -----")
        
        reflection = module.reflect(output)
        
        print(f"Reflection score: {reflection.score}")
        print(f"Strengths: {len(reflection.strengths)}")
        print(f"Weaknesses: {len(reflection.weaknesses)}")
        print(f"Issues: {len(reflection.issues)}")
        print(f"Suggested actions: {len(reflection.suggested_actions)}")
        print(f"Confidence: {reflection.confidence}")
        print(f"Rerun recommended: {reflection.rerun}")
        
        print("\nRelated Research Module test completed successfully!")
        
    except Exception as e:
        print(f"Error testing module: {e}")

if __name__ == "__main__":
    main()