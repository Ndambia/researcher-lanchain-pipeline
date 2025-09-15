#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ContentContinuityHandler Integration Example

This script demonstrates how to integrate the ContentContinuityHandler
with the existing ChunkManager and SectionProcessor classes in the
chunk-based document generation pipeline.
"""

import logging
import json
from content_continuity_handler import ContentContinuityHandler
from section_processor import SectionProcessor
# Assuming ChunkManager exists in chunk_manager.py
from chunk_manager import ChunkManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def demonstrate_integration():
    """
    Demonstrate the integration of ContentContinuityHandler with
    ChunkManager and SectionProcessor in a sample pipeline flow.
    """
    logger.info("Initializing pipeline components...")
    
    # Initialize the components
    continuity_handler = ContentContinuityHandler(similarity_threshold=0.75)
    section_processor = SectionProcessor(max_attempts=3)
    chunk_manager = ChunkManager()  # Assuming a simple initialization
    
    # Sample document structure (simplified)
    document_structure = {
        "title": "Advanced AI Applications in Healthcare",
        "sections": [
            {
                "id": "introduction",
                "title": "Introduction to AI in Healthcare",
                "level": 1,
                "position": 1,
                "token_estimate": 800
            },
            {
                "id": "current_applications",
                "title": "Current Applications of AI in Healthcare",
                "level": 1,
                "position": 2,
                "token_estimate": 1200,
                "previous_section_id": "introduction"
            },
            {
                "id": "diagnosis",
                "title": "AI for Medical Diagnosis",
                "level": 2,
                "position": 3,
                "token_estimate": 1000,
                "previous_section_id": "current_applications",
                "parent_section_id": "current_applications"
            }
        ]
    }
    
    # Set up global context
    global_context = {
        "title": document_structure["title"],
        "topic": "AI in Healthcare",
        "objective": "Explore how AI is transforming healthcare delivery and outcomes",
        "target_audience": "Healthcare professionals and researchers"
    }
    
    # Process sections sequentially
    logger.info("Starting document generation process...")
    
    # 1. Process Introduction section
    intro_section = document_structure["sections"][0]
    
    # Get context for Introduction
    intro_context = {
        "global_context": global_context,
        # No entity_tracker or section_contexts for the first section
    }
    
    # Generate content for Introduction
    logger.info(f"Generating content for '{intro_section['title']}'...")
    
    # In a real scenario, we would call the LLM through section_processor
    # Here we'll simulate the result with sample content
    intro_content = """
    Artificial Intelligence (AI) is revolutionizing healthcare delivery and patient outcomes
    across the globe. By leveraging machine learning algorithms and data analysis capabilities,
    AI technologies can assist healthcare providers in diagnosing diseases, developing treatment
    plans, and improving patient monitoring.
    
    The integration of AI in healthcare represents a significant shift in how medical
    professionals approach patient care, enabling more precise, personalized, and
    preventative healthcare strategies. This document explores the current applications
    and future potential of AI in the healthcare sector.
    """
    
    # Update continuity context from Introduction
    intro_update_result = continuity_handler.update_context_from_section(
        intro_section["id"], 
        intro_content, 
        intro_section
    )
    logger.info(f"Updated context from introduction section: {len(intro_update_result['entities_updated'])} entities, {intro_update_result['key_points_added']} key points")
    
    # 2. Process Current Applications section
    current_apps_section = document_structure["sections"][1]
    
    # Get context for Current Applications using continuity handler
    continuity_context = continuity_handler.get_context_for_section(
        current_apps_section["id"],
        current_apps_section
    )
    
    # Combine global context with continuity context
    current_apps_context = {
        "global_context": global_context,
        "entity_tracker": continuity_context["relevant_entities"],
        "section_contexts": {
            intro_section["id"]: {
                "summary": continuity_handler.section_summaries.get(intro_section["id"], {}).get("summary", ""),
                "key_points": continuity_context["key_points"]
            }
        },
        "continuity_guidelines": continuity_context["continuity_guidelines"]
    }
    
    # Generate content for Current Applications
    logger.info(f"Generating content for '{current_apps_section['title']}'...")
    
    # Simulate section content generation
    current_apps_content = """
    The healthcare industry has embraced AI across multiple domains, from administrative
    workflow optimization to clinical decision support. Current applications include:
    
    Predictive analytics models are being deployed to identify patients at risk of
    developing certain conditions, allowing for earlier intervention. For example, AI
    algorithms can predict which patients are likely to develop sepsis in hospital settings,
    enabling preemptive treatment.
    
    Administrative applications of AI include automated scheduling, billing systems,
    and resource allocation tools that reduce the burden on healthcare staff and improve
    operational efficiency.
    """
    
    # Update continuity context from Current Applications
    current_apps_update_result = continuity_handler.update_context_from_section(
        current_apps_section["id"], 
        current_apps_content, 
        current_apps_section
    )
    logger.info(f"Updated context from current applications section: {current_apps_update_result['entities_updated']} entities, {current_apps_update_result['key_points_added']} key points")
    
    # 3. Process Diagnosis section
    diagnosis_section = document_structure["sections"][2]
    
    # Get context for Diagnosis section using continuity handler
    continuity_context = continuity_handler.get_context_for_section(
        diagnosis_section["id"],
        diagnosis_section
    )
    
    # Get recommended transitions
    transitions = continuity_handler.generate_section_transitions(
        current_apps_section["id"],
        diagnosis_section["id"]
    )
    logger.info(f"Recommended transition: {transitions[0]}")
    
    # Get flow enhancement recommendations
    flow_recommendations = continuity_handler.enhance_section_flow(
        previous_section_id=current_apps_section["id"],
        current_section_id=diagnosis_section["id"],
        next_section_id=None
    )
    
    # Combine global context with continuity context
    diagnosis_context = {
        "global_context": global_context,
        "entity_tracker": continuity_context["relevant_entities"],
        "section_contexts": {
            intro_section["id"]: {
                "summary": continuity_handler.section_summaries.get(intro_section["id"], {}).get("summary", ""),
                "key_points": []
            },
            current_apps_section["id"]: {
                "summary": continuity_handler.section_summaries.get(current_apps_section["id"], {}).get("summary", ""),
                "key_points": continuity_context["key_points"]
            }
        },
        "continuity_guidelines": continuity_context["continuity_guidelines"],
        "flow_recommendations": flow_recommendations
    }
    
    # Generate content for Diagnosis section
    logger.info(f"Generating content for '{diagnosis_section['title']}'...")
    
    # Simulate section content generation
    diagnosis_content = transitions[0] + """
    
    In the field of medical diagnosis, AI has demonstrated remarkable capabilities in analyzing
    medical images, patient data, and clinical notes to assist healthcare providers in making
    more accurate diagnoses. Deep learning algorithms have achieved expert-level performance
    in detecting conditions such as diabetic retinopathy, skin cancer, and lung cancer from
    medical images.
    
    These AI diagnostic tools augment the abilities of healthcare professionals, providing
    a "second opinion" that can help reduce diagnostic errors and improve patient outcomes.
    The technology is particularly valuable in resource-constrained settings where specialist
    expertise may be limited.
    """
    
    # Check for repetition
    repetition_result = continuity_handler.detect_repetition(diagnosis_content)
    logger.info(f"Repetition check: {repetition_result['repetition_detected']}, ratio: {repetition_result['repetition_ratio']:.2f}, severity: {repetition_result['severity']}")
    
    # If repetition is detected, we might regenerate or edit the content
    if repetition_result["repetition_detected"]:
        logger.warning("Repetition detected in diagnosis section content. In a real system, we might regenerate this section.")
    
    # Update continuity context from Diagnosis section
    diagnosis_update_result = continuity_handler.update_context_from_section(
        diagnosis_section["id"], 
        diagnosis_content, 
        diagnosis_section
    )
    
    # Get final content continuity metrics
    metrics = continuity_handler.get_content_continuity_metrics()
    logger.info("Final content continuity metrics:")
    logger.info(f"- Entity consistency: {metrics['entity_tracking']['entity_consistency']:.2f}")
    logger.info(f"- Topic progression: {metrics['topic_development']['topic_progression']:.2f}")
    logger.info(f"- Overall flow: {metrics['section_coherence']['flow_metrics']['overall_flow']:.2f}")
    
    # In a real system, we would now save the generated content
    logger.info("Document generation process completed successfully.")


if __name__ == "__main__":
    demonstrate_integration()