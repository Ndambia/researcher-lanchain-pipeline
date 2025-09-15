#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SectionProcessor Module

This module implements the SectionProcessor class for managing the generation of 
content for individual document sections in a chunk-based document generation pipeline.
The SectionProcessor is responsible for generating content, ensuring section coherence,
tracking completion status, and validating content quality.
"""

import logging
import time
import json
from typing import Dict, List, Optional, Any, Tuple, Callable, Union
from enum import Enum
import tiktoken
import re
from unittest.mock import MagicMock

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ContentQuality(Enum):
    """Enum to define quality levels for generated section content."""
    EXCELLENT = "excellent"     # High-quality content exceeding requirements
    GOOD = "good"               # Solid content meeting all requirements
    ADEQUATE = "adequate"       # Content meeting minimum requirements
    POOR = "poor"               # Content with issues needing improvement
    UNACCEPTABLE = "unacceptable"  # Content failing to meet requirements


class SectionProcessor:
    """
    Manages the generation and validation of content for individual document sections.
    
    The SectionProcessor is responsible for:
    1. Generating content for individual sections
    2. Tracking completion status of each section
    3. Ensuring content coherence within sections
    4. Validating section completeness
    5. Managing token usage for LLM interactions
    
    This class works in conjunction with the ChunkManager to process document
    sections within token constraints while maintaining quality and coherence.
    """
    
    def __init__(self, 
                llm_provider: Any = None,
                token_estimator: Optional[Callable[[str], int]] = None,
                max_attempts: int = 3,
                validation_threshold: float = 0.7,
                coherence_overlap_tokens: int = 150):
        """
        Initialize the section processor with configuration parameters.
        
        Args:
            llm_provider (Any): LLM provider to use for content generation
            token_estimator (Callable[[str], int], optional): Function to estimate token count of text
            max_attempts (int): Maximum attempts for generating section content
            validation_threshold (float): Minimum threshold for content validation (0.0-1.0)
            coherence_overlap_tokens (int): Number of tokens to overlap for coherence
        
        Attributes:
            section_cache (dict): Cache of generated section content
            content_metrics (dict): Metrics for generated content
            token_usage (dict): Tracking of token usage
            processing_times (dict): Tracking of processing times
        """
        self.llm_provider = llm_provider
        self.token_estimator = token_estimator or self._default_token_estimator
        self.max_attempts = max_attempts
        self.validation_threshold = validation_threshold
        self.coherence_overlap_tokens = coherence_overlap_tokens
        
        # Content tracking
        self.section_cache = {}
        self.content_metrics = {}
        
        # Performance tracking
        self.token_usage = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "by_section": {}
        }
        self.processing_times = {}
        
        logger.info(f"SectionProcessor initialized with max_attempts={max_attempts}, "
                   f"validation_threshold={validation_threshold}")
    
    def _default_token_estimator(self, text: str) -> int:
        """
        Default method to estimate token count using tiktoken library.
        
        Args:
            text (str): Text to estimate token count for
            
        Returns:
            int: Estimated token count
        """
        try:
            # Try to use tiktoken for accurate estimates
            enc = tiktoken.get_encoding("cl100k_base")  # Default encoding for most models
            return len(enc.encode(text))
        except Exception:
            # Fallback to character-based estimate if tiktoken fails
            return len(text) // 4
    
    def set_llm_provider(self, llm_provider: Any) -> None:
        """
        Set or update the LLM provider for content generation.
        
        Args:
            llm_provider (Any): LLM provider to use for content generation
        """
        self.llm_provider = llm_provider
        logger.info(f"Updated LLM provider to {type(llm_provider).__name__}")
    
    def generate_section_content(self, 
                               section: Dict[str, Any],
                               context: Dict[str, Any],
                               target_token_count: Optional[int] = None,
                               previous_content: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate content for a specific section.
        
        Args:
            section (Dict[str, Any]): Section metadata
            context (Dict[str, Any]): Context information for generation
            target_token_count (Optional[int]): Target token count for the section
            previous_content (Optional[str]): Previous content if continuing a section
            
        Returns:
            Dict[str, Any]: Generation result containing content and metadata
            
        Raises:
            ValueError: If llm_provider is not set
            RuntimeError: If content generation fails after max attempts
        """
        if not self.llm_provider:
            raise ValueError("LLM provider not set. Call set_llm_provider first.")
        
        section_id = section["id"]
        is_continuation = previous_content is not None
        
        # Start timing
        start_time = time.time()
        
        # Determine target token count if not specified
        if target_token_count is None:
            if "token_estimate" in section and section["token_estimate"] > 0:
                target_token_count = section["token_estimate"]
            elif "word_count" in section and section["word_count"] > 0:
                # Estimate tokens from word count (approximately 1.3 tokens per word)
                target_token_count = int(section["word_count"] * 1.3)
            else:
                # Default based on section level (deeper sections tend to be shorter)
                target_token_count = 800 // (section.get("level", 1))
            
        # Ensure target_token_count is never zero to prevent division by zero errors
        target_token_count = max(target_token_count, 1)
        
        # Prepare prompt based on whether this is a new section or continuation
        prompt, prompt_tokens = self._prepare_generation_prompt(
            section, context, target_token_count, previous_content
        )
        
        # Track token usage
        self.token_usage["prompt_tokens"] += prompt_tokens
        if section_id not in self.token_usage["by_section"]:
            self.token_usage["by_section"][section_id] = {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
                "attempts": 0
            }
        self.token_usage["by_section"][section_id]["prompt_tokens"] += prompt_tokens
        self.token_usage["by_section"][section_id]["attempts"] += 1
        
        # Generate content with retries
        result = None
        attempt = 0
        errors = []
        
        while attempt < self.max_attempts:
            attempt += 1
            logger.info(f"Generating content for section {section_id}, attempt {attempt}/{self.max_attempts}")
            
            try:
                # Call LLM provider to generate content
                raw_response = self._call_llm_provider(prompt)
                
                # Process raw response
                content, completion_tokens = self._process_llm_response(raw_response)
                
                # Track token usage
                self.token_usage["completion_tokens"] += completion_tokens
                self.token_usage["total_tokens"] += prompt_tokens + completion_tokens
                self.token_usage["by_section"][section_id]["completion_tokens"] += completion_tokens
                self.token_usage["by_section"][section_id]["total_tokens"] += prompt_tokens + completion_tokens
                
                # Validate content
                validation_result = self.validate_section_content(
                    content, section, context, target_token_count, previous_content
                )
                
                if validation_result["quality"] in (ContentQuality.EXCELLENT, ContentQuality.GOOD, ContentQuality.ADEQUATE):
                    # Content is acceptable
                    result = {
                        "content": content,
                        "is_complete": validation_result["is_complete"],
                        "quality": validation_result["quality"].value,
                        "token_count": self.token_estimator(content),
                        "generation_attempt": attempt,
                        "continuation": is_continuation,
                        "issues": validation_result["issues"],
                        "context_updates": self._extract_context_updates(content, section, context)
                    }
                    break
                else:
                    # Content is not acceptable, retry
                    errors.append(f"Content quality: {validation_result['quality'].value}, Issues: {validation_result['issues']}")
                    # Use issues to improve next attempt
                    prompt += f"\n\nPlease improve the content addressing these issues: {validation_result['issues']}"
            
            except Exception as e:
                errors.append(f"Error on attempt {attempt}: {str(e)}")
                logger.warning(f"Error generating content for section {section_id}: {str(e)}")
                time.sleep(2)  # Brief pause before retry
        
        # Check if generation succeeded
        if result is None:
            error_message = f"Failed to generate acceptable content for section {section_id} after {self.max_attempts} attempts"
            logger.error(f"{error_message}: {', '.join(errors)}")
            raise RuntimeError(error_message)
        
        # Cache the result
        self.section_cache[section_id] = result
        
        # Record processing time
        processing_time = time.time() - start_time
        self.processing_times[section_id] = processing_time
        
        logger.info(f"Generated content for section {section_id} in {processing_time:.2f}s, "
                   f"quality: {result['quality']}, tokens: {result['token_count']}")
        
        return result
    
    def _prepare_generation_prompt(self, 
                                 section: Dict[str, Any], 
                                 context: Dict[str, Any],
                                 target_token_count: int,
                                 previous_content: Optional[str] = None) -> Tuple[str, int]:
        """
        Prepare the prompt for content generation.
        
        Args:
            section (Dict[str, Any]): Section metadata
            context (Dict[str, Any]): Context information
            target_token_count (int): Target token count
            previous_content (Optional[str]): Previous content if continuing
            
        Returns:
            Tuple[str, int]: Prepared prompt and its token count
        """
        section_id = section["id"]
        section_title = section.get("title", "Untitled Section")
        section_level = section.get("level", 1)
        
        # Extract document and section context
        document_title = context.get("global_context", {}).get("title", "")
        document_topic = context.get("global_context", {}).get("topic", "")
        document_objective = context.get("global_context", {}).get("objective", "")
        target_audience = context.get("global_context", {}).get("target_audience", "Academic")
        
        # Build prompt components
        prompt_parts = []
        
        # Document context
        prompt_parts.append(f"# Document: {document_title}")
        prompt_parts.append(f"## Topic: {document_topic}")
        prompt_parts.append(f"## Objective: {document_objective}")
        prompt_parts.append(f"## Target Audience: {target_audience}")
        
        # Section details
        prompt_parts.append(f"\n# Current Section Information")
        prompt_parts.append(f"## Section ID: {section_id}")
        prompt_parts.append(f"## Section Title: {section_title}")
        prompt_parts.append(f"## Section Level: {section_level}")
        if "objective" in section and section["objective"]:
            prompt_parts.append(f"## Section Objective: {section['objective']}")
        if "key_points" in section and section["key_points"]:
            prompt_parts.append(f"## Key Points to Include:")
            for point in section["key_points"]:
                prompt_parts.append(f"- {point}")
        
        # Target length
        prompt_parts.append(f"\n# Content Requirements")
        prompt_parts.append(f"- Target token count: approximately {target_token_count} tokens")
        word_count = int(target_token_count / 1.3)  # Estimate word count
        prompt_parts.append(f"- Target word count: approximately {word_count} words")
        
        # Previous content for continuation
        if previous_content:
            prompt_parts.append(f"\n# Previous Content (Continue from here)")
            prompt_parts.append(previous_content)
            prompt_parts.append("\n# Continue the content from above, maintaining consistency and coherence.")
        else:
            prompt_parts.append("\n# Task: Generate high-quality content for this section")
        
        # Related sections context
        if "section_contexts" in context and context["section_contexts"]:
            related_sections = []
            for rel_id, rel_context in context["section_contexts"].items():
                if rel_id != section_id:  # Don't include the current section
                    section_info = {}
                    section_info["id"] = rel_id
                    section_info["title"] = next((s.get("title", "Unknown") for s in rel_context.get("key_points", []) if s.get("id") == rel_id), "Unknown")
                    section_info["summary"] = rel_context.get("summary", "No summary available")
                    related_sections.append(section_info)
            
            if related_sections:
                prompt_parts.append("\n# Related Sections Context")
                for rel in related_sections[:3]:  # Limit to 3 most relevant sections
                    prompt_parts.append(f"## {rel['title']}")
                    prompt_parts.append(f"{rel['summary']}")
        
        # Entities from context
        if "entity_tracker" in context and context["entity_tracker"]:
            prompt_parts.append("\n# Key Entities to Maintain Consistency")
            for entity, details in list(context["entity_tracker"].items())[:5]:  # Limit to 5 most important entities
                prompt_parts.append(f"- {entity}: {details.get('description', 'No description')}")
        
        # General writing guidelines
        prompt_parts.append("\n# Writing Guidelines")
        prompt_parts.append("- Write in a clear, concise, and authoritative style")
        prompt_parts.append("- Maintain consistency with the document's overall tone and terminology")
        prompt_parts.append("- Provide factual, evidence-based content appropriate for the target audience")
        prompt_parts.append("- Organize content with logical flow and appropriate transitions")
        prompt_parts.append("- Include relevant examples, statistics, or citations when appropriate")
        
        # Final instruction
        if previous_content:
            prompt_parts.append("\nPlease continue the section content from where it left off, maintaining consistency and coherence. Your output should be properly formatted, ready for inclusion in the document without further editing.")
        else:
            prompt_parts.append("\nPlease generate complete, high-quality content for this section. Your output should be properly formatted, ready for inclusion in the document without further editing.")
        
        # Combine prompt parts
        prompt = "\n".join(prompt_parts)
        
        # Estimate token count
        prompt_tokens = self.token_estimator(prompt)
        
        return prompt, prompt_tokens
    
    def _call_llm_provider(self, prompt: str) -> Any:
        """
        Call the LLM provider with the prepared prompt.
        
        Args:
            prompt (str): The prepared prompt
            
        Returns:
            Any: Raw response from the LLM provider
            
        Raises:
            ValueError: If llm_provider is not set
            RuntimeError: If LLM call fails
        """
        if not self.llm_provider:
            raise ValueError("LLM provider not set")
        
        try:
            # Adapt to different LLM provider interfaces
            if hasattr(self.llm_provider, 'invoke'):
                # LangChain interface
                return self.llm_provider.invoke(prompt)
            elif hasattr(self.llm_provider, 'generate'):
                # Direct OpenAI-like interface
                return self.llm_provider.generate(prompt)
            elif hasattr(self.llm_provider, '__call__'):
                # Callable interface
                return self.llm_provider(prompt)
            else:
                raise RuntimeError(f"Unsupported LLM provider interface: {type(self.llm_provider).__name__}")
        
        except Exception as e:
            logger.error(f"Error calling LLM provider: {str(e)}")
            raise RuntimeError(f"LLM provider error: {str(e)}")
    
    def _process_llm_response(self, raw_response: Any) -> Tuple[str, int]:
        """
        Process the raw response from the LLM provider.
        
        Args:
            raw_response (Any): Raw response from the LLM provider
            
        Returns:
            Tuple[str, int]: Processed content and completion token count
            
        Raises:
            ValueError: If response format is not recognized
        """
        # Handle different response formats
        if hasattr(raw_response, 'content'):
            # LangChain style response
            content = raw_response.content
            # Try to get token usage if available
            if hasattr(raw_response, 'token_usage'):
                completion_tokens = raw_response.token_usage.get('completion_tokens', 0)
            else:
                completion_tokens = self.token_estimator(content)
        
        elif isinstance(raw_response, dict):
            # OpenAI style response
            if 'choices' in raw_response and len(raw_response['choices']) > 0:
                content = raw_response['choices'][0].get('message', {}).get('content', '')
                # Try to get token usage if available
                if 'usage' in raw_response:
                    completion_tokens = raw_response['usage'].get('completion_tokens', 0)
                else:
                    completion_tokens = self.token_estimator(content)
            else:
                # Other dictionary format
                content = raw_response.get('text', str(raw_response))
                completion_tokens = self.token_estimator(content)
        
        elif isinstance(raw_response, str):
            # Direct string response
            content = raw_response
            completion_tokens = self.token_estimator(content)
        
        else:
            # Try to convert to string as fallback
            try:
                content = str(raw_response)
                completion_tokens = self.token_estimator(content)
            except Exception as e:
                raise ValueError(f"Unrecognized LLM response format: {type(raw_response).__name__}")
        
        return content, completion_tokens
    
    def validate_section_content(self, 
                               content: str, 
                               section: Dict[str, Any],
                               context: Dict[str, Any],
                               target_token_count: int,
                               previous_content: Optional[str] = None) -> Dict[str, Any]:
        """
        Validate the generated section content against requirements.
        
        Args:
            content (str): Generated content
            section (Dict[str, Any]): Section metadata
            context (Dict[str, Any]): Context information
            target_token_count (int): Target token count
            previous_content (Optional[str]): Previous content if continuing
            
        Returns:
            Dict[str, Any]: Validation result with quality assessment and issues
        """
        # Initialize validation result
        result = {
            "quality": ContentQuality.ADEQUATE,
            "is_complete": True,
            "issues": [],
            "metrics": {}
        }
        
        # Calculate metrics
        token_count = self.token_estimator(content)
        result["metrics"]["token_count"] = token_count
        result["metrics"]["character_count"] = len(content)
        result["metrics"]["paragraph_count"] = len(re.split(r'\n\s*\n', content))
        
        # If continuing, combine with previous content for validation
        if previous_content:
            full_content = previous_content + content
            full_token_count = self.token_estimator(full_content)
            result["metrics"]["full_token_count"] = full_token_count
        else:
            full_content = content
            full_token_count = token_count
            result["metrics"]["full_token_count"] = full_token_count
        
        # Check token count
        # Prevent division by zero by using max() to ensure a minimum value of 1 for target_token_count
        token_ratio = full_token_count / max(target_token_count, 1)
        if token_ratio < 0.7:
            result["issues"].append(f"Content too short: {full_token_count} tokens vs target {target_token_count}")
            result["is_complete"] = False
        elif token_ratio > 1.3:
            result["issues"].append(f"Content too long: {full_token_count} tokens vs target {target_token_count}")
        
        # Check key points coverage
        if "key_points" in section and section["key_points"]:
            missing_points = []
            for point in section["key_points"]:
                # Simple check if key point essence is in the content
                keywords = re.findall(r'\b\w{5,}\b', point.lower())
                if not any(keyword in full_content.lower() for keyword in keywords if len(keyword) > 4):
                    missing_points.append(point)
            
            if missing_points:
                result["issues"].append(f"Missing key points: {', '.join(missing_points)}")
                result["is_complete"] = False
        
        # Check coherence with previous content
        if previous_content and len(previous_content) > 0:
            # Check for repetition of the last few sentences from previous content
            last_sentences = " ".join(previous_content.split('.')[-3:])
            if last_sentences.strip() and last_sentences.strip() in content:
                result["issues"].append("Content repeats previous ending")
        
        # Check for abrupt ending
        if content.strip().endswith((':', ',', ';', 'such as', 'including', 'for example')):
            result["issues"].append("Content ends abruptly or mid-thought")
            result["is_complete"] = False
        
        # Determine quality level based on issues
        if not result["issues"]:
            result["quality"] = ContentQuality.EXCELLENT
        elif len(result["issues"]) == 1 and "too long" in result["issues"][0]:
            result["quality"] = ContentQuality.GOOD
        elif len(result["issues"]) <= 2:
            result["quality"] = ContentQuality.ADEQUATE
        elif len(result["issues"]) <= 4:
            result["quality"] = ContentQuality.POOR
        else:
            result["quality"] = ContentQuality.UNACCEPTABLE
            
        # Special case: if content is too short, max quality is ADEQUATE
        if not result["is_complete"] and "too short" in str(result["issues"]):
            if result["quality"] in [ContentQuality.EXCELLENT, ContentQuality.GOOD]:
                result["quality"] = ContentQuality.ADEQUATE
        
        # Store content metrics
        self.content_metrics[section["id"]] = result["metrics"]
        
        return result
    
    def _extract_context_updates(self, 
                               content: str, 
                               section: Dict[str, Any],
                               context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract context updates from generated content for future sections.
        
        Args:
            content (str): Generated content
            section (Dict[str, Any]): Section metadata
            context (Dict[str, Any]): Current context
            
        Returns:
            Dict[str, Any]: Context updates
        """
        # Initialize context updates
        context_updates = {
            "section_summary": "",
            "key_points": [],
            "entities": {}
        }
        
        # Create a summary (first paragraph or first 100 tokens)
        paragraphs = re.split(r'\n\s*\n', content)
        if paragraphs:
            # Use first paragraph as summary, truncate if too long
            summary = paragraphs[0].strip()
            if len(summary) > 300:
                summary = summary[:297] + "..."
            context_updates["section_summary"] = summary
        
        # Extract key points (assume one per paragraph, up to 5)
        for para in paragraphs[:5]:
            # Get first sentence or first 100 chars as key point
            sentences = re.split(r'(?<=[.!?])\s+', para)
            if sentences:
                key_point = sentences[0].strip()
                if len(key_point) > 100:
                    key_point = key_point[:97] + "..."
                if key_point and key_point not in context_updates["key_points"]:
                    context_updates["key_points"].append(key_point)
        
        # Extract entities (simplified approach)
        # In a full implementation, this would use NER or other techniques
        # For demonstration, we'll use a simple pattern matching approach
        if "entity_tracker" in context:
            for entity, details in context["entity_tracker"].items():
                if entity.lower() in content.lower():
                    # Entity is mentioned in this section
                    context_updates["entities"][entity] = {
                        "mentioned": True,
                        "count": content.lower().count(entity.lower())
                    }
        
        return context_updates
    
    def continue_section_content(self, 
                              section: Dict[str, Any],
                              context: Dict[str, Any],
                              previous_content: str,
                              target_additional_tokens: Optional[int] = None) -> Dict[str, Any]:
        """
        Continue generating content for a partially completed section.
        
        Args:
            section (Dict[str, Any]): Section metadata
            context (Dict[str, Any]): Context information
            previous_content (str): Previously generated content
            target_additional_tokens (Optional[int]): Target additional tokens
            
        Returns:
            Dict[str, Any]: Generation result with combined content
            
        Raises:
            ValueError: If previous_content is empty
        """
        if not previous_content:
            raise ValueError("Previous content must be provided for continuation")
        
        # Calculate tokens in previous content
        previous_tokens = self.token_estimator(previous_content)
        
        # Determine target additional tokens if not specified
        if target_additional_tokens is None:
            if "token_estimate" in section and section["token_estimate"] > 0:
                target_additional_tokens = section["token_estimate"] - previous_tokens
            else:
                # Default to 50% more content
                target_additional_tokens = previous_tokens // 2
        
        # Ensure target is positive
        target_additional_tokens = max(100, target_additional_tokens)
        
        logger.info(f"Continuing section {section['id']} with {previous_tokens} existing tokens, "
                   f"target additional: {target_additional_tokens}")
        
        # Generate continuation
        continuation_result = self.generate_section_content(
            section, context, target_additional_tokens, previous_content
        )
        
        # Combine content
        combined_content = previous_content + continuation_result["content"]
        
        # Update result for combined content
        result = continuation_result.copy()
        result["content"] = combined_content
        result["token_count"] = self.token_estimator(combined_content)
        result["previous_tokens"] = previous_tokens
        result["additional_tokens"] = continuation_result["token_count"]
        
        return result
    
    def get_section_metrics(self, section_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get metrics for a specific section or all sections.
        
        Args:
            section_id (Optional[str]): Section ID or None for all sections
            
        Returns:
            Dict[str, Any]: Section metrics
        """
        if section_id:
            if section_id in self.content_metrics:
                return {
                    "section_id": section_id,
                    "metrics": self.content_metrics[section_id],
                    "token_usage": self.token_usage["by_section"].get(section_id, {}),
                    "processing_time": self.processing_times.get(section_id)
                }
            return {"error": f"No metrics for section {section_id}"}
        
        # Return metrics for all sections
        return {
            "sections": {
                section_id: {
                    "metrics": metrics,
                    "token_usage": self.token_usage["by_section"].get(section_id, {}),
                    "processing_time": self.processing_times.get(section_id)
                }
                for section_id, metrics in self.content_metrics.items()
            },
            "total_token_usage": {
                "prompt_tokens": self.token_usage["prompt_tokens"],
                "completion_tokens": self.token_usage["completion_tokens"],
                "total_tokens": self.token_usage["total_tokens"]
            }
        }
    
    def get_token_usage(self) -> Dict[str, Any]:
        """
        Get token usage statistics.
        
        Returns:
            Dict[str, Any]: Token usage statistics
        """
        return {
            "total": {
                "prompt_tokens": self.token_usage["prompt_tokens"],
                "completion_tokens": self.token_usage["completion_tokens"],
                "total_tokens": self.token_usage["total_tokens"]
            },
            "by_section": self.token_usage["by_section"]
        }
    
    def clear_cache(self, section_id: Optional[str] = None) -> None:
        """
        Clear the section cache for a specific section or all sections.
        
        Args:
            section_id (Optional[str]): Section ID or None for all sections
        """
        if section_id:
            if section_id in self.section_cache:
                del self.section_cache[section_id]
                logger.info(f"Cleared cache for section {section_id}")
        else:
            self.section_cache.clear()
            logger.info("Cleared entire section cache")
    
    def save_metrics_to_file(self, filepath: str) -> bool:
        """
        Save metrics to a JSON file.
        
        Args:
            filepath (str): Path to save the metrics file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            metrics = {
                "content_metrics": self.content_metrics,
                "token_usage": self.token_usage,
                "processing_times": self.processing_times
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(metrics, f, indent=2)
                
            logger.info(f"Saved section metrics to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving metrics to file: {str(e)}")
            return False


# Example usage
if __name__ == "__main__":
    from langchain.llms import OpenAI
    
    def test_zero_target_token_fix():
        """Test that our fix for the division by zero error works properly."""
        # Create a mock LLM provider
        mock_llm = MagicMock()
        mock_llm.invoke = MagicMock(return_value=MagicMock(content="Test content"))
        
        # Create section processor with mock LLM
        processor = SectionProcessor(llm_provider=mock_llm)
        
        # Sample section and context
        section = {
            "id": "test_section",
            "title": "Test Section",
        }
        context = {}
        
        # Test with target_token_count = 0 (should not raise division by zero error)
        try:
            content = "This is some test content."
            result = processor.validate_section_content(content, section, context, 0)
            print("Zero target token test passed!")
            print(f"Token ratio calculated without errors: {result['metrics']['full_token_count']} / max(0, 1)")
            return True
        except Exception as e:
            print(f"Error: {str(e)}")
            return False
    
    # Run the test
    test_passed = test_zero_target_token_fix()
    print(f"Division by zero fix test {'passed' if test_passed else 'failed'}")
    
    # Original example code
    try:
        from unittest.mock import MagicMock
        # Initialize OpenAI LLM (requires API key)
        llm = OpenAI(temperature=0.7)
        
        # Create section processor
        processor = SectionProcessor(llm_provider=llm)
        
        # Sample section
        section = {
            "id": "introduction",
            "title": "Introduction to AI",
            "level": 1,
            "objective": "Introduce the concept of artificial intelligence and its importance",
            "key_points": [
                "Definition of AI",
                "Brief history of AI development",
                "Current applications of AI"
            ]
        }
        
        # Sample context
        context = {
            "global_context": {
                "title": "Artificial Intelligence: Past, Present, and Future",
                "topic": "Artificial Intelligence",
                "objective": "Explore the evolution and impact of AI technologies",
                "target_audience": "Technical professionals"
            }
        }
        
        # Generate section content
        result = processor.generate_section_content(section, context, 500)
        print(f"Generated {result['token_count']} tokens of content with quality: {result['quality']}")
        print("\nContent:")
        print(result['content'])
        
        # Continuation example
        continuation = processor.continue_section_content(section, context, result['content'], 200)
        print(f"\nContinued to {continuation['token_count']} total tokens")
        
        # Print metrics
        print("\nToken Usage:")
        print(processor.get_token_usage())
    
    except Exception as e:
        print(f"Error: {str(e)}")