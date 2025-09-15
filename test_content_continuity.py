#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script for ContentContinuityHandler functionality

This script tests the key features of the ContentContinuityHandler class
to ensure it correctly maintains context between processing chunks,
prevents repetition, and ensures logical flow.
"""

import logging
import json
from content_continuity_handler import ContentContinuityHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_context_update():
    """Test updating context from sections."""
    logger.info("Testing context update functionality...")
    
    handler = ContentContinuityHandler()
    
    # Sample section content
    section1_content = """
    Artificial Intelligence (AI) refers to the simulation of human intelligence in machines 
    that are programmed to think and learn like humans. The term may also be applied to any 
    machine that exhibits traits associated with a human mind such as learning and problem-solving.
    
    The core concept of AI is to create systems that can perform tasks that would typically 
    require human intelligence. These include visual perception, speech recognition, 
    decision-making, and translation between languages.
    """
    
    section2_content = """
    Machine Learning is a subset of Artificial Intelligence that provides systems the ability 
    to automatically learn and improve from experience without being explicitly programmed. 
    Machine Learning focuses on the development of computer programs that can access data 
    and use it to learn for themselves.
    
    The process of learning begins with observations or data, such as examples, direct experience, 
    or instruction, in order to look for patterns in data and make better decisions in the future 
    based on the examples that we provide.
    """
    
    # Update context with sections
    result1 = handler.update_context_from_section("section1", section1_content, {
        "title": "Introduction to Artificial Intelligence",
        "level": 1,
        "position": 1
    })
    
    result2 = handler.update_context_from_section("section2", section2_content, {
        "title": "Machine Learning Fundamentals",
        "level": 2,
        "position": 2,
        "previous_section_id": "section1"
    })
    
    # Print results
    logger.info(f"Section 1 update results: {json.dumps(result1, indent=2)}")
    logger.info(f"Section 2 update results: {json.dumps(result2, indent=2)}")
    
    # Get entity count
    entity_count = len(handler.entity_tracker)
    logger.info(f"Total entities extracted: {entity_count}")
    
    # Get key points count
    key_points_count = len(handler.key_points_registry)
    logger.info(f"Total key points extracted: {key_points_count}")
    
    # Show extracted entities
    logger.info("Top entities:")
    for entity, details in list(handler.entity_tracker.items())[:5]:
        logger.info(f"- {entity} (occurrences: {details['occurrences']})")
    
    return handler


def test_repetition_detection(handler):
    """Test repetition detection functionality."""
    logger.info("\nTesting repetition detection...")
    
    # New content with some repetition
    new_content_with_repetition = """
    Artificial Intelligence refers to the simulation of human intelligence in machines
    that are programmed to think and learn like humans. AI systems are designed to
    perform tasks that would typically require human intelligence.
    
    Machine Learning is a subset of Artificial Intelligence that provides systems the ability 
    to automatically learn and improve from experience without being explicitly programmed.
    """
    
    # New content without repetition
    new_content_without_repetition = """
    Deep Learning is a specialized subset of Machine Learning that uses neural networks 
    with multiple layers (deep neural networks) to analyze various factors of data. 
    Deep Learning is particularly powerful for processing unstructured data such as 
    images, text, and audio.
    
    Unlike traditional algorithms, Deep Learning can automatically discover the 
    representations needed for feature detection or classification from raw data.
    """
    
    # Test repetition detection
    repetition_result1 = handler.detect_repetition(new_content_with_repetition)
    repetition_result2 = handler.detect_repetition(new_content_without_repetition)
    
    # Print results
    logger.info("Repetition detection results for content with repetition:")
    logger.info(f"- Repetition detected: {repetition_result1['repetition_detected']}")
    logger.info(f"- Repetition ratio: {repetition_result1['repetition_ratio']:.2f}")
    logger.info(f"- Severity: {repetition_result1['severity']}")
    
    logger.info("\nRepetition detection results for content without repetition:")
    logger.info(f"- Repetition detected: {repetition_result2['repetition_detected']}")
    logger.info(f"- Repetition ratio: {repetition_result2['repetition_ratio']:.2f}")
    logger.info(f"- Severity: {repetition_result2['severity']}")
    
    return repetition_result1, repetition_result2


def test_context_retrieval(handler):
    """Test retrieving context for a new section."""
    logger.info("\nTesting context retrieval for a new section...")
    
    # Get context for a new section
    section3_metadata = {
        "title": "Deep Learning Applications",
        "level": 2,
        "previous_section_id": "section2"
    }
    
    context = handler.get_context_for_section("section3", section3_metadata)
    
    # Print context overview
    logger.info("Retrieved context overview:")
    logger.info(f"- Section summaries: {len(context['section_summaries'])} sections")
    logger.info(f"- Relevant entities: {len(context['relevant_entities'])} entities")
    logger.info(f"- Key points: {len(context['key_points'])} points")
    logger.info(f"- Continuity guidelines: {len(context['continuity_guidelines'])} guidelines")
    
    # Print continuity guidelines
    logger.info("\nContinuity guidelines:")
    for guideline in context['continuity_guidelines']:
        logger.info(f"- {guideline}")
    
    return context


def test_transition_generation(handler):
    """Test generating transitions between sections."""
    logger.info("\nTesting transition generation...")
    
    # Generate transitions between sections
    transitions = handler.generate_section_transitions("section2", "section3")
    
    # Print transitions
    logger.info("Generated transitions:")
    for i, transition in enumerate(transitions):
        logger.info(f"{i+1}. {transition}")
    
    return transitions


def test_flow_enhancement(handler):
    """Test section flow enhancement."""
    logger.info("\nTesting flow enhancement...")
    
    # Enhance section flow
    flow_recommendations = handler.enhance_section_flow(
        previous_section_id="section2",
        current_section_id="section3", 
        next_section_id=None
    )
    
    # Print recommendations
    logger.info("Flow enhancement recommendations:")
    
    logger.info("\nIntro recommendations:")
    for rec in flow_recommendations['intro_recommendations']:
        logger.info(f"- {rec}")
    
    logger.info("\nBody recommendations:")
    for rec in flow_recommendations['body_recommendations']:
        logger.info(f"- {rec}")
    
    logger.info("\nTransition phrases from previous section:")
    for phrase in flow_recommendations['transition_phrases']['from_previous']:
        logger.info(f"- {phrase}")
    
    return flow_recommendations


def test_metrics(handler):
    """Test getting content continuity metrics."""
    logger.info("\nTesting content continuity metrics...")
    
    # Get metrics
    metrics = handler.get_content_continuity_metrics()
    
    # Print metrics overview
    logger.info("Content continuity metrics overview:")
    logger.info(f"- Total entities: {metrics['entity_tracking']['total_entities']}")
    logger.info(f"- Entity consistency: {metrics['entity_tracking']['entity_consistency']:.2f}")
    logger.info(f"- Total topics: {metrics['topic_development']['total_topics']}")
    logger.info(f"- Topic progression: {metrics['topic_development']['topic_progression']:.2f}")
    
    # Print flow metrics
    flow_metrics = metrics['section_coherence']['flow_metrics']
    logger.info("\nFlow metrics:")
    logger.info(f"- Overall flow: {flow_metrics['overall_flow']:.2f}")
    logger.info(f"- Topic continuity: {flow_metrics['topic_continuity']:.2f}")
    logger.info(f"- Entity consistency: {flow_metrics['entity_consistency']:.2f}")
    
    return metrics


def main():
    """Run all tests."""
    logger.info("Starting ContentContinuityHandler tests...\n")
    
    # Run tests
    handler = test_context_update()
    test_repetition_detection(handler)
    test_context_retrieval(handler)
    test_transition_generation(handler)
    test_flow_enhancement(handler)
    test_metrics(handler)
    
    logger.info("\nAll tests completed successfully.")


if __name__ == "__main__":
    main()