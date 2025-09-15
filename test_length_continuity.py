#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script for ContentContinuityHandler length management and continuity features.
This tests the enhancements made to handle document length requirements better.
"""

import sys
import logging
from content_continuity_handler import ContentContinuityHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MockPageManagementSystem:
    """
    Mock PageManagementSystem for testing integration
    """
    def __init__(self):
        self.target_pages = 10
        self.words_per_page = 300
        self.pages_per_section = {
            "section1": 2.0,
            "section2": 3.0,
            "section3": 5.0
        }

def test_length_management():
    """Test page counting and length management features"""
    
    # Initialize ContentContinuityHandler
    handler = ContentContinuityHandler()
    
    # Set page target
    handler.set_page_target(target_pages=10, words_per_page=300)
    logger.info("Set page target to 10 pages (3000 words)")
    
    # Test adding content with length tracking
    section1_content = """
    Artificial Intelligence (AI) refers to the simulation of human intelligence in machines
    that are programmed to think and learn like humans. The term may also be applied to any
    machine that exhibits traits associated with a human mind such as learning and problem-solving.
    
    The core concept of AI is to create systems that can perform tasks that would typically
    require human intelligence. These include visual perception, speech recognition,
    decision-making, and translation between languages.
    """
    
    # Update context with sections
    result1 = handler.update_context_from_section("section1", section1_content, {
        "title": "Introduction to Artificial Intelligence",
        "level": 1,
        "position": 1
    })
    
    logger.info(f"Added section1 with {result1['word_count']} words")
    logger.info(f"Current page count: {result1['current_page_count']:.2f} pages")
    logger.info(f"Document length status: {result1['length_status']['status']}")
    
    # Add second section
    section2_content = """
    Machine Learning is a subset of Artificial Intelligence that provides systems the ability
    to automatically learn and improve from experience without being explicitly programmed.
    Machine Learning focuses on the development of computer programs that can access data
    and use it to learn for themselves.
    
    The process of learning begins with observations or data, such as examples, direct experience,
    or instruction, in order to look for patterns in data and make better decisions in the future
    based on the examples that we provide.
    """
    
    result2 = handler.update_context_from_section("section2", section2_content, {
        "title": "Machine Learning Fundamentals",
        "level": 2,
        "position": 2,
        "previous_section_id": "section1"
    })
    
    logger.info(f"Added section2 with {result2['word_count']} words")
    logger.info(f"Current page count: {result2['current_page_count']:.2f} pages")
    logger.info(f"Document length status: {result2['length_status']['status']}")
    
    # Test get_context_for_section with length guidance
    context = handler.get_context_for_section("section3", {
        "title": "Deep Learning Applications",
        "level": 2,
        "previous_section_id": "section2"
    })
    
    logger.info("Length guidance from context:")
    logger.info(f"Document status: {context['length_guidance']['document_status']}")
    logger.info(f"Target section words: {context['length_guidance']['target_section_words']}")
    logger.info(f"Recommendation: {context['length_guidance']['recommendation']}")
    
    # Test suggest_content_expansion
    new_content = """
    Deep Learning is a subset of Machine Learning that uses neural networks with multiple
    layers (deep neural networks) to analyze various factors of data.
    """
    
    expansion_suggestions = handler.suggest_content_expansion("section3", new_content)
    logger.info(f"Content expansion recommendation: {expansion_suggestions['recommendation']}")
    logger.info(f"Expansion points: {expansion_suggestions['expansion_points'][:2]}")
    
    # Test flow enhancement with length guidance
    flow_recommendations = handler.enhance_section_flow("section2", "section3", None)
    logger.info("Length recommendations for flow:")
    for rec in flow_recommendations["length_recommendations"]:
        logger.info(f"- {rec}")
    
    return handler

def test_page_management_integration():
    """Test integration with PageManagementSystem"""
    
    handler = ContentContinuityHandler()
    page_system = MockPageManagementSystem()
    
    # Test integration
    integration_result = handler.integrate_with_page_management(page_system)
    logger.info(f"Integration successful: {integration_result['integration_successful']}")
    logger.info(f"Target pages after integration: {integration_result['target_pages']}")
    
    # Get page metrics
    metrics = handler.get_page_metrics()
    logger.info(f"Total target pages: {metrics['target_pages']}")
    logger.info(f"Words per page: {metrics['words_per_page']}")
    
    return integration_result

if __name__ == "__main__":
    logger.info("Testing ContentContinuityHandler length management...")
    handler = test_length_management()
    
    logger.info("\nTesting PageManagementSystem integration...")
    integration_result = test_page_management_integration()
    
    logger.info("\nAll tests completed successfully!")