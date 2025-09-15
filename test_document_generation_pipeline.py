#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Comprehensive Test Script for Document Generation Pipeline with ContentContinuityHandler

This script tests the complete document generation pipeline with the enhanced
ContentContinuityHandler implementation, validating:
1. Document length management
2. Content continuity between sections
3. Repetition detection and handling
4. Topic tracking throughout the document
5. Integration between all pipeline components

The test creates a complete pipeline with all necessary components and runs a
test document generation process with metrics collection and validation.
"""

import logging
import json
import unittest
from unittest.mock import MagicMock, patch
import os
import re
from typing import Dict, List, Any, Optional

# Import components
from content_continuity_handler import ContentContinuityHandler
from chunk_manager import ChunkManager, SectionStatus, SectionPriority
from section_processor import SectionProcessor, ContentQuality
from page_management_system import PageManagementService, LengthEstimator
from enhancement import EnhancementModule

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("test_document_pipeline.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DocumentPipelineTest:
    """Test harness for the document generation pipeline."""
    
    def __init__(self, target_pages: int = 10, words_per_page: int = 300):
        """
        Initialize the test pipeline.
        
        Args:
            target_pages: Target number of pages for the document
            words_per_page: Average words per page
        """
        self.target_pages = target_pages
        self.words_per_page = words_per_page
        
        # Initialize metrics collection
        self.metrics = {
            "length": {},
            "continuity": {},
            "repetition": {},
            "topic_tracking": {},
            "integration": {}
        }
        
        # Initialize components
        self.content_continuity_handler = None
        self.chunk_manager = None
        self.section_processor = None
        self.page_management_system = None
        self.enhancement_module = None
        
        # Output document
        self.document_sections = {}
        self.final_document = ""
        
        logger.info(f"Initialized pipeline test with target: {target_pages} pages, "
                   f"{words_per_page} words/page")
    
    def setup_pipeline(self) -> None:
        """Set up all components of the document generation pipeline."""
        # Initialize components
        self.content_continuity_handler = ContentContinuityHandler()
        self.chunk_manager = ChunkManager(max_chunk_tokens=4000, overlap_tokens=200)
        
        # Create a mock LLM provider for testing
        mock_llm = self._create_mock_llm()
        
        self.section_processor = SectionProcessor(llm_provider=mock_llm)
        self.page_management_system = PageManagementService(words_per_page=self.words_per_page)
        
        # Configure page targets
        self.content_continuity_handler.set_page_target(
            target_pages=self.target_pages,
            words_per_page=self.words_per_page
        )
        
        # Integrate PageManagementService with ContentContinuityHandler
        integration_result = self.content_continuity_handler.integrate_with_page_management(
            self.page_management_system
        )
        
        self.metrics["integration"]["page_management"] = integration_result
        
        # Load document template into ChunkManager
        self.chunk_manager.load_document_template(self._create_document_template())
        
        logger.info("Pipeline components initialized and configured")
    
    def _create_mock_llm(self) -> MagicMock:
        """Create a mock LLM provider for testing."""
        mock_llm = MagicMock()
        
        # Configure the mock to generate realistic-looking content
        def mock_invoke(prompt, **kwargs):
            # Extract topic from prompt if available
            topic_match = re.search(r"topic: ([^\n]+)", prompt, re.IGNORECASE)
            topic = topic_match.group(1) if topic_match else "Artificial Intelligence"
            
            # Generate length-appropriate content based on any max_tokens parameter
            max_tokens = kwargs.get('max_tokens', 500)
            word_count = max_tokens // 2  # Approximate words from tokens
            
            # Generate mock content with continuity markers
            paragraphs = []
            
            # First paragraph - introduction
            paragraphs.append(f"This section discusses {topic} in detail, focusing on its key aspects and applications. " 
                             f"The field of {topic} has seen significant growth in recent years, with many important developments.")
            
            # Middle paragraphs - main content
            for i in range(max(1, word_count // 100)):
                paragraphs.append(f"One important consideration in {topic} is the balance between theoretical foundations and practical applications. "
                                 f"Research has shown that {topic} technologies can significantly improve efficiency and productivity across various domains. "
                                 f"Many experts in the field believe that further advancements in {topic} will continue to transform industries.")
            
            # Final paragraph - conclusion
            paragraphs.append(f"In conclusion, {topic} represents a crucial area for continued research and investment. "
                             f"The future developments in this field will likely address current limitations while expanding capabilities.")
            
            # Combine paragraphs with proper spacing
            content = "\n\n".join(paragraphs)
            
            # Create a mock response object
            mock_response = MagicMock()
            mock_response.content = content
            return mock_response
        
        mock_llm.invoke = mock_invoke
        return mock_llm
    
    def _create_document_template(self) -> Dict[str, Any]:
        """Create a document template for testing."""
        return {
            "title": "Comprehensive Evaluation of Modern Technologies",
            "topic": "Emerging Technologies and Applications",
            "objective": "Analyze the impact and potential of modern technologies",
            "target_audience": "Technical professionals and decision-makers",
            "structure": {
                "sections": [
                    {
                        "id": "introduction",
                        "title": "Introduction",
                        "priority": 1,
                        "required": True,
                        "token_estimate": 800,
                        "subsections": [
                            {"id": "background", "title": "Background", "priority": 2},
                            {"id": "objectives", "title": "Objectives", "priority": 1}
                        ]
                    },
                    {
                        "id": "technologies",
                        "title": "Key Technologies",
                        "priority": 2,
                        "required": True,
                        "dependencies": ["introduction"],
                        "token_estimate": 1200,
                        "subsections": [
                            {"id": "ai", "title": "Artificial Intelligence", "priority": 2},
                            {"id": "blockchain", "title": "Blockchain", "priority": 3},
                            {"id": "iot", "title": "Internet of Things", "priority": 2}
                        ]
                    },
                    {
                        "id": "applications",
                        "title": "Applications",
                        "priority": 2,
                        "required": True,
                        "dependencies": ["technologies"],
                        "token_estimate": 1500,
                        "subsections": [
                            {"id": "healthcare", "title": "Healthcare", "priority": 2},
                            {"id": "finance", "title": "Financial Services", "priority": 2},
                            {"id": "manufacturing", "title": "Manufacturing", "priority": 3}
                        ]
                    },
                    {
                        "id": "challenges",
                        "title": "Challenges and Limitations",
                        "priority": 3,
                        "required": True,
                        "dependencies": ["applications"],
                        "token_estimate": 1000
                    },
                    {
                        "id": "future",
                        "title": "Future Directions",
                        "priority": 2,
                        "required": True,
                        "dependencies": ["challenges"],
                        "token_estimate": 800
                    },
                    {
                        "id": "conclusion",
                        "title": "Conclusion",
                        "priority": 1,
                        "required": True,
                        "dependencies": ["future"],
                        "token_estimate": 600
                    }
                ]
            }
        }
    
    def execute_test(self, test_topic: str = "Artificial Intelligence and Machine Learning") -> None:
        """
        Execute the document generation test.
        
        Args:
            test_topic: Topic for test document generation
        """
        logger.info(f"Starting document generation test with topic: {test_topic}")
        
        # Set up pipeline
        self.setup_pipeline()
        
        # Start processing
        self.chunk_manager.start_processing()
        
        # Process chunks
        while True:
            # Get next chunk
            chunk = self.chunk_manager.get_next_chunk()
            if not chunk:
                break
                
            logger.info(f"Processing chunk {chunk['chunk_id']} with sections: "
                      f"{[s['title'] for s in chunk['sections']]}")
            
            # Process each section in the chunk
            processed_sections = {}
            
            for section in chunk["sections"]:
                section_id = section["id"]
                
                # Get context for section
                context = self.content_continuity_handler.get_context_for_section(
                    section_id, 
                    section
                )
                
                # Generate section content
                try:
                    section_result = self.section_processor.generate_section_content(
                        section, 
                        context,
                        context["length_guidance"].get("target_section_words", 0)
                    )
                    
                    # Store generated content
                    self.document_sections[section_id] = section_result["content"]
                    
                    # Update context with generated content
                    self.content_continuity_handler.update_context_from_section(
                        section_id,
                        section_result["content"],
                        section
                    )
                    
                    # Check for repetition
                    repetition_analysis = self.content_continuity_handler.detect_repetition(
                        section_result["content"]
                    )
                    
                    processed_sections[section_id] = {
                        "status": "completed",
                        "token_count": section_result["token_count"],
                        "context": self._extract_context_updates(section_result["content"])
                    }
                    
                    # Track metrics
                    self.metrics["length"][section_id] = {
                        "word_count": section_result["token_count"] * 0.75,  # Approximate words from tokens
                        "estimated_pages": section_result["token_count"] * 0.75 / self.words_per_page
                    }
                    
                    self.metrics["repetition"][section_id] = repetition_analysis
                    
                except Exception as e:
                    logger.error(f"Error processing section {section_id}: {str(e)}")
                    processed_sections[section_id] = {
                        "status": "failed",
                        "reason": str(e)
                    }
            
            # Mark chunk as processed
            chunk_result = {
                "sections": processed_sections,
                "context_carryover": context
            }
            
            self.chunk_manager.mark_chunk_processed(chunk["chunk_id"], chunk_result)
            
            # Update progress
            progress = self.chunk_manager.get_progress()
            logger.info(f"Progress: {progress['progress_percentage']:.2f}%")
        
        # Final document assembly
        self._assemble_final_document()
        
        # Collect and validate final metrics
        self._collect_final_metrics()
        
        logger.info("Document generation test completed")
    
    def _extract_context_updates(self, content: str) -> Dict[str, Any]:
        """Extract context updates from generated content."""
        # Simple implementation for testing
        return {
            "key_points": [content.split(".")[0]],
            "summary": content[:200] + "..."
        }
    
    def _assemble_final_document(self) -> None:
        """Assemble the final document from generated sections."""
        document_parts = []
        
        # Add title
        document_parts.append("# Comprehensive Evaluation of Modern Technologies\n")
        
        # Add each section in order
        for section_id, section_info in self.chunk_manager.get_section_status().items():
            if section_info.get("status") == "COMPLETED":
                content = self.document_sections.get(section_id, "")
                if content:
                    title = section_info.get("title", section_id)
                    level = section_info.get("level", 1)
                    heading = "#" * level
                    
                    document_parts.append(f"{heading} {title}\n\n{content}\n")
        
        # Combine all parts
        self.final_document = "\n".join(document_parts)
        
        # Calculate final length metrics
        word_count = len(re.findall(r'\b\w+\b', self.final_document))
        self.metrics["length"]["final"] = {
            "word_count": word_count,
            "estimated_pages": word_count / self.words_per_page,
            "target_pages": self.target_pages
        }
        
        logger.info(f"Final document assembled: {word_count} words, "
                  f"approximately {word_count / self.words_per_page:.1f} pages")
    
    def _collect_final_metrics(self) -> None:
        """Collect and analyze final metrics."""
        # Get content continuity metrics
        continuity_metrics = self.content_continuity_handler.get_content_continuity_metrics()
        self.metrics["continuity"] = continuity_metrics
        
        # Get page metrics
        page_metrics = self.content_continuity_handler.get_page_metrics()
        self.metrics["length"]["page_metrics"] = page_metrics
        
        # Topic tracking metrics
        topic_development = continuity_metrics.get("topic_development", {})
        self.metrics["topic_tracking"] = {
            "topics": topic_development.get("top_topics", []),
            "progression": topic_development.get("topic_progression", 0)
        }
        
        # Log completion status
        logger.info("Final metrics collected")
        
        # Log key metrics
        logger.info(f"Document length: Target={self.target_pages} pages, "
                  f"Actual={self.metrics['length']['final']['estimated_pages']:.1f} pages")
        logger.info(f"Topic continuity score: {continuity_metrics['topic_development']['topic_progression']:.2f}")
        logger.info(f"Entity consistency score: {continuity_metrics['entity_tracking']['entity_consistency']:.2f}")
        logger.info(f"Overall flow score: {continuity_metrics['section_coherence']['flow_metrics']['overall_flow']:.2f}")
    
    def generate_report(self) -> Dict[str, Any]:
        """
        Generate a detailed report of test results.
        
        Returns:
            Dict[str, Any]: Comprehensive test report
        """
        # Calculate length metrics
        length_metrics = self._calculate_length_metrics()
        
        # Calculate continuity metrics
        continuity_metrics = self._calculate_continuity_metrics()
        
        # Calculate repetition metrics
        repetition_metrics = self._calculate_repetition_metrics()
        
        # Calculate topic tracking metrics
        topic_metrics = self._calculate_topic_metrics()
        
        # Overall assessment
        overall_assessment = self._generate_overall_assessment(
            length_metrics, continuity_metrics, repetition_metrics, topic_metrics
        )
        
        report = {
            "document_length": length_metrics,
            "continuity": continuity_metrics,
            "repetition": repetition_metrics,
            "topic_tracking": topic_metrics,
            "overall_assessment": overall_assessment
        }
        
        # Log report summary
        logger.info("Test report generated")
        logger.info(f"Overall assessment: {overall_assessment['summary']}")
        
        return report
    
    def _calculate_length_metrics(self) -> Dict[str, Any]:
        """Calculate document length metrics."""
        final_metrics = self.metrics["length"].get("final", {})
        actual_pages = final_metrics.get("estimated_pages", 0)
        target_pages = self.target_pages
        
        # Calculate deviation from target
        deviation = actual_pages - target_pages
        deviation_percentage = (deviation / target_pages) * 100 if target_pages > 0 else 0
        
        # Determine if length is within acceptable range (±10%)
        within_target = abs(deviation_percentage) <= 10
        
        return {
            "target_pages": target_pages,
            "actual_pages": actual_pages,
            "deviation": deviation,
            "deviation_percentage": deviation_percentage,
            "within_target": within_target,
            "assessment": "on_target" if within_target else 
                         "too_short" if deviation < 0 else "too_long"
        }
    
    def _calculate_continuity_metrics(self) -> Dict[str, Any]:
        """Calculate continuity metrics."""
        continuity_data = self.metrics["continuity"]
        
        # Extract flow metrics
        flow_metrics = continuity_data.get("section_coherence", {}).get("flow_metrics", {})
        
        return {
            "overall_flow": flow_metrics.get("overall_flow", 0),
            "topic_continuity": flow_metrics.get("topic_continuity", 0),
            "entity_consistency": flow_metrics.get("entity_consistency", 0),
            "transition_quality": continuity_data.get("section_coherence", {}).get("transition_quality", {}).get("average_quality", 0),
            "assessment": "good" if flow_metrics.get("overall_flow", 0) >= 0.7 else 
                         "acceptable" if flow_metrics.get("overall_flow", 0) >= 0.5 else "poor"
        }
    
    def _calculate_repetition_metrics(self) -> Dict[str, Any]:
        """Calculate repetition metrics."""
        repetition_data = self.metrics["repetition"]
        
        # Calculate average repetition ratio across sections
        repetition_ratios = [data.get("repetition_ratio", 0) for data in repetition_data.values()]
        avg_repetition = sum(repetition_ratios) / len(repetition_ratios) if repetition_ratios else 0
        
        # Count sections with significant repetition
        sections_with_repetition = sum(1 for data in repetition_data.values() 
                                     if data.get("repetition_detected", False))
        
        return {
            "average_repetition_ratio": avg_repetition,
            "sections_with_repetition": sections_with_repetition,
            "total_sections": len(repetition_data),
            "repetition_percentage": (sections_with_repetition / len(repetition_data) * 100) if repetition_data else 0,
            "assessment": "good" if avg_repetition < 0.2 else 
                         "acceptable" if avg_repetition < 0.3 else "poor"
        }
    
    def _calculate_topic_metrics(self) -> Dict[str, Any]:
        """Calculate topic tracking metrics."""
        topic_data = self.metrics["topic_tracking"]
        
        # Extract topic progression score
        progression_score = topic_data.get("progression", 0)
        
        # Count tracked topics
        topic_count = len(topic_data.get("topics", []))
        
        return {
            "topic_progression_score": progression_score,
            "tracked_topics_count": topic_count,
            "assessment": "good" if progression_score >= 0.7 else 
                         "acceptable" if progression_score >= 0.5 else "poor"
        }
    
    def _generate_overall_assessment(self, length_metrics: Dict[str, Any], 
                                   continuity_metrics: Dict[str, Any],
                                   repetition_metrics: Dict[str, Any],
                                   topic_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate overall assessment of pipeline performance."""
        # Calculate overall score (0-100)
        length_score = 100 if length_metrics["within_target"] else max(0, 100 - abs(length_metrics["deviation_percentage"]))
        continuity_score = continuity_metrics["overall_flow"] * 100
        repetition_score = (1 - repetition_metrics["average_repetition_ratio"]) * 100
        topic_score = topic_metrics["topic_progression_score"] * 100
        
        # Weight the scores
        weighted_score = (
            length_score * 0.3 +
            continuity_score * 0.3 +
            repetition_score * 0.2 +
            topic_score * 0.2
        )
        
        # Generate summary
        if weighted_score >= 85:
            summary = "Excellent pipeline performance - ContentContinuityHandler effectively addresses document length and continuity requirements"
        elif weighted_score >= 70:
            summary = "Good pipeline performance - ContentContinuityHandler successfully manages most document length and continuity issues"
        elif weighted_score >= 50:
            summary = "Acceptable pipeline performance - ContentContinuityHandler provides basic document length and continuity management"
        else:
            summary = "Poor pipeline performance - ContentContinuityHandler requires improvement in document length and continuity management"
        
        return {
            "length_score": length_score,
            "continuity_score": continuity_score,
            "repetition_score": repetition_score,
            "topic_score": topic_score,
            "weighted_score": weighted_score,
            "summary": summary
        }
    
    def save_report_to_file(self, filename: str = "document_pipeline_test_report.json") -> None:
        """
        Save the test report to a JSON file.
        
        Args:
            filename: Output JSON filename
        """
        report = self.generate_report()
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2)
            logger.info(f"Test report saved to {filename}")
            return True
        except Exception as e:
            logger.error(f"Error saving report to file: {str(e)}")
            return False
    
    def save_document_to_file(self, filename: str = "test_generated_document.md") -> None:
        """
        Save the generated document to a file.
        
        Args:
            filename: Output document filename
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(self.final_document)
            logger.info(f"Generated document saved to {filename}")
            return True
        except Exception as e:
            logger.error(f"Error saving document to file: {str(e)}")
            return False


class TestDocumentPipeline(unittest.TestCase):
    """Unit tests for specific components of the document pipeline."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.content_continuity_handler = ContentContinuityHandler()
        self.content_continuity_handler.set_page_target(target_pages=10, words_per_page=300)
        
    def test_length_tracking(self):
        """Test that ContentContinuityHandler tracks document length correctly."""
        # Add section content
        section_content = "This is a test section with multiple sentences. " * 20
        result = self.content_continuity_handler.update_context_from_section(
            "test_section", section_content, {"title": "Test Section", "level": 1}
        )
        
        # Verify length tracking
        self.assertIn("word_count", result)
        self.assertIn("total_word_count", result)
        self.assertIn("current_page_count", result)
        
        # Verify length assessment
        self.assertIn("length_status", result)
        self.assertIn("status", result["length_status"])
        
        # Test with more content
        section2_content = "This is another test section with different content. " * 30
        result2 = self.content_continuity_handler.update_context_from_section(
            "test_section2", section2_content, {"title": "Test Section 2", "level": 1}
        )
        
        # Verify cumulative tracking
        self.assertGreater(result2["total_word_count"], result["total_word_count"])
        self.assertGreater(result2["current_page_count"], result["current_page_count"])
    
    def test_repetition_detection(self):
        """Test that ContentContinuityHandler detects repetition correctly."""
        # Add initial content
        section1_content = "Artificial Intelligence refers to systems that can perform tasks " \
                          "requiring human intelligence. Machine learning is a subset of AI."
        self.content_continuity_handler.update_context_from_section(
            "section1", section1_content, {"title": "Introduction", "level": 1}
        )
        
        # Test content with repetition
        repeated_content = "Artificial Intelligence refers to systems that can perform tasks " \
                          "requiring human intelligence. These systems use various techniques."
        repetition_result = self.content_continuity_handler.detect_repetition(repeated_content)
        
        # Verify repetition detection
        self.assertIn("repetition_detected", repetition_result)
        self.assertIn("repetition_ratio", repetition_result)
        self.assertIn("severity", repetition_result)
        
        # Test content without repetition
        unique_content = "Deep Learning uses neural networks with multiple layers to process data. " \
                        "These networks can automatically extract features from raw input."
        no_repetition_result = self.content_continuity_handler.detect_repetition(unique_content)
        
        # Verify non-repetition detection
        self.assertFalse(no_repetition_result["repetition_detected"])
        self.assertLess(no_repetition_result["repetition_ratio"], repetition_result["repetition_ratio"])
    
    def test_entity_tracking(self):
        """Test that ContentContinuityHandler tracks entities correctly."""
        # Add content with entities
        section_content = "Artificial Intelligence (AI) is transforming industries. " \
                         "Machine Learning enables AI systems to improve with experience. " \
                         "Deep Learning is a subset of Machine Learning."
        
        self.content_continuity_handler.update_context_from_section(
            "test_section", section_content, {"title": "AI Overview", "level": 1}
        )
        
        # Extract entities
        entities = self.content_continuity_handler.extract_entities(section_content)
        
        # Verify entity tracking
        self.assertGreater(len(entities), 0)
        self.assertIn("entity", entities[0])
        self.assertIn("occurrences", entities[0])
        
        # Check entity tracker internal state
        self.assertIn("Artificial Intelligence", self.content_continuity_handler.entity_tracker)
        self.assertIn("Machine Learning", self.content_continuity_handler.entity_tracker)
    
    def test_context_retrieval(self):
        """Test that ContentContinuityHandler provides appropriate context for new sections."""
        # Add initial content
        section1_content = "Artificial Intelligence (AI) is transforming industries. " \
                          "Machine Learning enables AI systems to improve with experience."
        self.content_continuity_handler.update_context_from_section(
            "section1", section1_content, {"title": "AI Overview", "level": 1}
        )
        
        # Get context for a new section
        context = self.content_continuity_handler.get_context_for_section(
            "section2", 
            {"title": "AI Applications", "level": 2, "previous_section_id": "section1"}
        )
        
        # Verify context structure
        self.assertIn("section_summaries", context)
        self.assertIn("key_topics", context)
        self.assertIn("relevant_entities", context)
        self.assertIn("key_points", context)
        self.assertIn("continuity_guidelines", context)
        self.assertIn("length_guidance", context)
        
        # Verify that length guidance is provided
        self.assertIn("document_status", context["length_guidance"])
        self.assertIn("target_section_words", context["length_guidance"])
        self.assertIn("recommendation", context["length_guidance"])


def main():
    """Run the document pipeline test."""
    # Create test instance
    pipeline_test = DocumentPipelineTest(target_pages=10, words_per_page=300)
    
    # Execute test with specified topic
    pipeline_test.execute_test("Artificial Intelligence and Machine Learning")
    
    # Generate and save report
    pipeline_test.save_report_to_file()
    
    # Save generated document
    pipeline_test.save_document_to_file()
    
    # Run unit tests
    unittest.main(argv=['first-arg-is-ignored'], exit=False)
    
    logger.info("All tests completed")


if __name__ == "__main__":
    main()