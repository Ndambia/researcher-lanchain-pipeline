#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ContentContinuityHandler Module

This module implements the ContentContinuityHandler class for maintaining context and 
ensuring continuity between chunks in a chunk-based document generation pipeline.
The ContentContinuityHandler works alongside the ChunkManager and SectionProcessor 
to prevent repetition, ensure logical flow, and track key topics and conclusions
across document sections.
"""

import logging
import re
import hashlib
import json
from typing import Dict, List, Set, Optional, Any, Tuple, Union
from collections import defaultdict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ContentContinuityHandler:
    """
    Handles content continuity across document chunks in a document generation pipeline.
    
    This class is responsible for:
    1. Maintaining context between processing chunks
    2. Preventing repetition across sections
    3. Ensuring logical flow between chunks
    4. Tracking key topics and conclusions
    
    It works in conjunction with the ChunkManager and SectionProcessor to maintain
    coherence and continuity throughout the document generation process.
    
    Attributes:
        entity_tracker (Dict): Tracks entities and their occurrences across the document
        key_points_registry (List): Records key points across document sections
        content_fingerprints (Set): Stores content fingerprints for repetition detection
        section_summaries (Dict): Maintains section summaries for context retrieval
        topic_development (Dict): Tracks the development of topics across sections
        transition_registry (Dict): Tracks section transitions for coherence enhancement
        context_history (List): Maintains a history of context changes for analysis
        similarity_threshold (float): Threshold for similarity detection
    """
    
    def __init__(self, similarity_threshold: float = 0.5, max_history_size: int = 10):
        """
        Initialize the ContentContinuityHandler.
        
        Args:
            similarity_threshold (float): Threshold for detecting content similarity (0.0-1.0)
            max_history_size (int): Maximum size of context history to maintain
        """
        # Page tracking components
        self.current_page_count = 0
        self.target_page_count = 0
        self.pages_per_section = {}
        self.section_word_counts = {}
        self.total_word_count = 0
        self.words_per_page = 300  # Approximate words per page
        
        # Core tracking components
        self.entity_tracker = defaultdict(lambda: {
            "occurrences": 0,
            "sections": set(),
            "first_occurrence": None,
            "last_occurrence": None,
            "descriptions": [],
            "related_entities": set()
        })
        
        self.key_points_registry = []
        self.content_fingerprints = set()
        self.section_summaries = {}
        self.topic_development = defaultdict(lambda: {
            "sections": [],
            "progression": [],
            "summary": "",
            "importance": 0
        })
        
        # Advanced coherence components
        self.transition_registry = defaultdict(dict)
        self.context_history = []
        self.logical_flow_markers = defaultdict(list)
        self.contradiction_tracker = []
        
        # Configuration
        self.similarity_threshold = similarity_threshold
        self.max_history_size = max_history_size
        
        logger.info(f"ContentContinuityHandler initialized with similarity_threshold={similarity_threshold}")
    
    def set_page_target(self, target_pages: int, words_per_page: int = 300) -> None:
        """
        Set the target page count for the document.
        
        Args:
            target_pages (int): Target number of pages for the document
            words_per_page (int): Approximate words per page
        """
        self.target_page_count = target_pages
        self.words_per_page = words_per_page
        logger.info(f"Set target page count to {target_pages} pages "
                   f"({target_pages * words_per_page} approximate words)")
    
    def update_context_from_section(self,
                                  section_id: str,
                                  content: str,
                                  section_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update the global context based on content from a processed section.
        Enhanced with length tracking for document size management.
        
        Args:
            section_id (str): Identifier for the section
            content (str): The section content
            section_metadata (Dict[str, Any]): Metadata for the section
            
        Returns:
            Dict[str, Any]: Context updates summary
        """
        logger.info(f"Updating context from section {section_id}")
        
        # Track update time for history
        update_record = {
            "section_id": section_id,
            "timestamp": "timestamp_placeholder",
            "updates": {}
        }
        
        # Update word count tracking
        word_count = len(re.findall(r'\b\w+\b', content))
        self.section_word_counts[section_id] = word_count
        self.total_word_count = sum(self.section_word_counts.values())
        
        # Update page count
        estimated_pages = word_count / self.words_per_page
        self.pages_per_section[section_id] = estimated_pages
        self.current_page_count = self.total_word_count / self.words_per_page
        
        # Include length metrics in update record
        update_record["updates"]["word_count"] = word_count
        update_record["updates"]["estimated_pages"] = estimated_pages
        update_record["updates"]["total_pages"] = self.current_page_count
        
        # Extract and update entities
        extracted_entities = self.extract_entities(content, section_id)
        update_record["updates"]["entities"] = len(extracted_entities)
        
        # Extract and update key points
        new_key_points = self.extract_key_points(content, section_id)
        update_record["updates"]["key_points"] = len(new_key_points)
        
        # Generate and store section summary
        summary = self.summarize_content(content)
        self.section_summaries[section_id] = {
            "summary": summary,
            "level": section_metadata.get("level", 1),
            "title": section_metadata.get("title", "Untitled"),
            "position": section_metadata.get("position", 0),
            "word_count": word_count,
            "estimated_pages": estimated_pages
        }
        update_record["updates"]["summary"] = True
        
        # Update topic development
        self._update_topic_development(section_id, content, section_metadata)
        update_record["updates"]["topics"] = len(self._extract_topics(content))
        
        # Record transitions if previous sections exist
        if "previous_section_id" in section_metadata:
            prev_id = section_metadata["previous_section_id"]
            self._record_transition(prev_id, section_id, content[:200])
            update_record["updates"]["transition"] = True
        
        # Check for contradictions with previous content
        contradictions = self._detect_contradictions(content)
        if contradictions:
            update_record["updates"]["contradictions"] = contradictions
        
        # Maintain context history (limited size)
        self.context_history.append(update_record)
        if len(self.context_history) > self.max_history_size:
            self.context_history = self.context_history[-self.max_history_size:]
            
        # Generate fingerprints for repetition detection
        self._generate_content_fingerprints(content)
        
        # Length status update
        length_status = self._assess_document_length()
        
        return {
            "section_id": section_id,
            "entities_updated": len(extracted_entities),
            "key_points_added": len(new_key_points),
            "summary_generated": True,
            "fingerprints_added": True,
            "contradictions_found": len(contradictions) if contradictions else 0,
            "word_count": word_count,
            "total_word_count": self.total_word_count,
            "current_page_count": self.current_page_count,
            "target_page_count": self.target_page_count,
            "length_status": length_status
        }
    
    def _assess_document_length(self) -> Dict[str, Any]:
        """
        Assess the current document length status relative to targets.
        
        Returns:
            Dict[str, Any]: Length assessment details
        """
        if self.target_page_count == 0:
            return {"status": "no_target_set"}
            
        current = self.current_page_count
        target = self.target_page_count
        
        percentage = (current / target) * 100 if target > 0 else 0
        
        if percentage < 70:
            status = "significantly_under_target"
            recommendation = "expand_content"
        elif 70 <= percentage < 90:
            status = "slightly_under_target"
            recommendation = "consider_expansion"
        elif 90 <= percentage <= 110:
            status = "on_target"
            recommendation = "maintain_current_pace"
        elif 110 < percentage <= 130:
            status = "slightly_over_target"
            recommendation = "consider_condensing"
        else:
            status = "significantly_over_target"
            recommendation = "condense_content"
        
        return {
            "status": status,
            "current_pages": current,
            "target_pages": target,
            "percentage_of_target": percentage,
            "recommendation": recommendation,
            "words_remaining": max(0, (target * self.words_per_page) - self.total_word_count)
        }
    
    def extract_entities(self, content: str, section_id: str = None) -> List[Dict[str, Any]]:
        """
        Extract entities from content and update the entity tracker.
        
        Args:
            content (str): The content to extract entities from
            section_id (str, optional): ID of the section the content belongs to
            
        Returns:
            List[Dict[str, Any]]: List of extracted entities with metadata
        """
        # In a production environment, this would use NER models or APIs
        # For this implementation, we'll use regex patterns to identify potential entities
        
        extracted_entities = []
        
        # Pattern for potential entities (capitalized phrases)
        entity_pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b'
        potential_entities = re.findall(entity_pattern, content)
        
        # Common words to exclude (would be more extensive in production)
        common_words = {"The", "A", "An", "In", "On", "At", "By", "For", "With", "To", "From"}
        
        for entity in potential_entities:
            if entity in common_words or len(entity) < 3:
                continue
                
            # Try to extract a description
            description = self._extract_entity_description(entity, content)
            
            # Update entity tracker
            if entity not in self.entity_tracker:
                self.entity_tracker[entity]["first_occurrence"] = content[:50]
            
            self.entity_tracker[entity]["occurrences"] += 1
            self.entity_tracker[entity]["last_occurrence"] = content[-50:] if len(content) > 50 else content
            
            if section_id:
                self.entity_tracker[entity]["sections"].add(section_id)
            
            if description and description not in self.entity_tracker[entity]["descriptions"]:
                self.entity_tracker[entity]["descriptions"].append(description)
            
            # Add to result list
            extracted_entities.append({
                "entity": entity,
                "description": description,
                "occurrences": self.entity_tracker[entity]["occurrences"]
            })
        
        logger.debug(f"Extracted {len(extracted_entities)} entities")
        return extracted_entities
    
    def _extract_entity_description(self, entity: str, content: str) -> Optional[str]:
        """
        Extract a description for an entity from the content.
        
        Args:
            entity (str): The entity to find a description for
            content (str): The content to search in
            
        Returns:
            Optional[str]: Extracted description or None
        """
        # Patterns for entity descriptions
        patterns = [
            rf"{re.escape(entity)}\s+is\s+([^.!?]+)[.!?]",
            rf"{re.escape(entity)},\s+([^.!?]+)[.!?]",
            rf"{re.escape(entity)}\s+(?:refers to|describes|defines)\s+([^.!?]+)[.!?]"
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content)
            if matches:
                description = matches[0].strip()
                if 10 < len(description) < 200:  # Reasonable description length
                    return description
        
        return None
    
    def extract_key_points(self, content: str, section_id: str) -> List[Dict[str, Any]]:
        """
        Extract key points from content and add to registry.
        
        Args:
            content (str): The content to extract key points from
            section_id (str): ID of the section the content belongs to
            
        Returns:
            List[Dict[str, Any]]: List of extracted key points with metadata
        """
        extracted_points = []
        
        # Split into paragraphs
        paragraphs = re.split(r'\n\s*\n', content)
        
        for i, para in enumerate(paragraphs):
            # Skip very short paragraphs
            if len(para.strip()) < 50:
                continue
                
            # Extract sentences
            sentences = re.split(r'(?<=[.!?])\s+', para)
            
            for sentence in sentences:
                # Skip short sentences or questions
                if len(sentence.strip()) < 30 or sentence.strip().endswith('?'):
                    continue
                
                # Check if this looks like a key point (has indicators of importance)
                importance_indicators = [
                    "importantly", "significantly", "notably", "essential",
                    "critical", "crucial", "key", "fundamental", "primary",
                    "major", "vital", "central"
                ]
                
                is_likely_key_point = any(indicator in sentence.lower() for indicator in importance_indicators)
                
                # Sentences at paragraph start/end are more likely to be key points
                position_weight = 1.0
                if sentences.index(sentence) == 0:
                    position_weight = 1.5  # First sentence
                elif sentences.index(sentence) == len(sentences) - 1:
                    position_weight = 1.3  # Last sentence
                
                # Calculate a "key point score"
                key_point_score = position_weight
                if is_likely_key_point:
                    key_point_score *= 1.5
                
                # If it seems important enough or is the first/last sentence of a paragraph
                if key_point_score > 1.2:
                    # Check if this point is not too similar to existing points
                    if not self._is_similar_to_existing_points(sentence):
                        key_point = {
                            "content": sentence.strip(),
                            "section_id": section_id,
                            "importance": key_point_score,
                            "position": {
                                "paragraph": i,
                                "sentence": sentences.index(sentence)
                            }
                        }
                        
                        self.key_points_registry.append(key_point)
                        extracted_points.append(key_point)
        
        logger.debug(f"Extracted {len(extracted_points)} key points from section {section_id}")
        return extracted_points
    
    def _is_similar_to_existing_points(self, new_point: str) -> bool:
        """
        Check if a new point is too similar to existing key points.
        
        Args:
            new_point (str): The new point to check
            
        Returns:
            bool: True if similar to an existing point, False otherwise
        """
        for existing in self.key_points_registry:
            similarity = self._calculate_text_similarity(new_point, existing["content"])
            if similarity > self.similarity_threshold:
                return True
        return False
    
    def summarize_content(self, content: str) -> str:
        """
        Generate a summary of the provided content.
        
        Args:
            content (str): The content to summarize
            
        Returns:
            str: Generated summary
        """
        # In a production environment, this would use an LLM or summarization model
        # For this implementation, we'll use a simple extractive approach
        
        # Split into paragraphs and sentences
        paragraphs = re.split(r'\n\s*\n', content)
        all_sentences = []
        
        for para in paragraphs:
            sentences = re.split(r'(?<=[.!?])\s+', para)
            all_sentences.extend(sentences)
        
        # Calculate sentence importance based on heuristics
        sentence_scores = {}
        for sentence in all_sentences:
            sentence = sentence.strip()
            if len(sentence) < 10:
                continue
                
            # Score based on length (moderate length is preferred)
            length_score = min(1.0, len(sentence) / 200)
            if len(sentence) > 150:
                length_score *= 0.8  # Penalize very long sentences
            
            # Score based on position (first/last sentences in paragraphs)
            position_score = 0.5
            if paragraphs and (sentence in paragraphs[0] or sentence in paragraphs[-1]):
                position_score = 1.0
            elif all_sentences and (sentence == all_sentences[0].strip() or sentence == all_sentences[-1].strip()):
                position_score = 0.9
            
            # Score based on presence of key entities
            entity_score = 0.5
            if any(entity in sentence for entity in list(self.entity_tracker.keys())[:5]):
                entity_score = 1.0
            
            # Final score
            sentence_scores[sentence] = (length_score + position_score + entity_score) / 3
        
        # Select top sentences for summary (up to 3)
        top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)[:3]
        
        # Combine into summary
        if top_sentences:
            summary = " ".join([s[0] for s in top_sentences])
            if len(summary) > 300:
                summary = summary[:297] + "..."
            return summary
        else:
            # Fallback - use first paragraph or sentence
            return paragraphs[0][:300] if paragraphs else content[:300]
    
    def detect_repetition(self, new_content: str) -> Dict[str, Any]:
        """
        Detect potential repetition between new content and previously processed content.
        
        Args:
            new_content (str): New content to check for repetition
            
        Returns:
            Dict[str, Any]: Repetition analysis results
        """
        # Generate content fingerprints for the new content
        new_fingerprints = self._generate_fingerprints_for_text(new_content)
        
        # Check for overlap with existing fingerprints
        overlap_count = 0
        overlapping_fingerprints = []
        
        for fingerprint in new_fingerprints:
            if fingerprint in self.content_fingerprints:
                overlap_count += 1
                overlapping_fingerprints.append(fingerprint)
        
        # Calculate repetition metrics
        total_fingerprints = len(new_fingerprints)
        if total_fingerprints == 0:
            repetition_ratio = 0
        else:
            repetition_ratio = overlap_count / total_fingerprints
        
        # Detect repeated phrases (not just fingerprints)
        repeated_phrases = self._detect_repeated_phrases(new_content)
        
        # Prepare results
        result = {
            "repetition_detected": repetition_ratio > 0.2,  # Threshold for concern
            "repetition_ratio": repetition_ratio,
            "overlapping_fingerprints": overlap_count,
            "total_fingerprints": total_fingerprints,
            "repeated_phrases": repeated_phrases,
            "severity": "low" if repetition_ratio < 0.2 else 
                      "medium" if repetition_ratio < 0.4 else 
                      "high"
        }
        
        if result["repetition_detected"]:
            logger.warning(f"Repetition detected: {result['repetition_ratio']:.2f} ratio, severity: {result['severity']}")
        
        return result
    
    def _detect_repeated_phrases(self, content: str) -> List[Dict[str, Any]]:
        """
        Detect phrases that are repeated within the document.
        
        Args:
            content (str): Content to analyze
            
        Returns:
            List[Dict[str, Any]]: List of repeated phrases with metadata
        """
        repeated_phrases = []
        
        # Extract meaningful phrases (5+ words)
        phrase_pattern = r'\b(?:\w+\s+){4,10}\w+\b'
        phrases = re.findall(phrase_pattern, content)
        
        # Check each phrase against section summaries and key points
        for phrase in phrases:
            if len(phrase) < 30:  # Skip very short phrases
                continue
                
            # Check against section summaries
            for section_id, summary_data in self.section_summaries.items():
                if phrase in summary_data["summary"]:
                    repeated_phrases.append({
                        "phrase": phrase,
                        "source": f"section_{section_id}",
                        "source_type": "summary"
                    })
                    break
            
            # Check against key points
            for point in self.key_points_registry:
                if phrase in point["content"]:
                    repeated_phrases.append({
                        "phrase": phrase,
                        "source": f"key_point_{self.key_points_registry.index(point)}",
                        "source_type": "key_point",
                        "section_id": point["section_id"]
                    })
                    break
        
        return repeated_phrases
    
    def _generate_content_fingerprints(self, content: str) -> None:
        """
        Generate and store fingerprints for content.
        
        Args:
            content (str): Content to generate fingerprints for
        """
        new_fingerprints = self._generate_fingerprints_for_text(content)
        self.content_fingerprints.update(new_fingerprints)
    
    def _generate_fingerprints_for_text(self, text: str) -> Set[str]:
        """
        Generate a set of fingerprints for a text.
        
        Args:
            text (str): Text to generate fingerprints for
            
        Returns:
            Set[str]: Set of fingerprints
        """
        fingerprints = set()
        
        # Normalize text
        normalized = text.lower()
        
        # Generate n-gram fingerprints
        words = re.findall(r'\b\w+\b', normalized)
        
        # Generate 5-gram fingerprints
        for i in range(len(words) - 4):
            ngram = " ".join(words[i:i+5])
            # Hash for efficient storage
            fingerprint = hashlib.md5(ngram.encode()).hexdigest()
            fingerprints.add(fingerprint)
        
        # Generate sentence-level fingerprints for key sentences
        sentences = re.split(r'(?<=[.!?])\s+', normalized)
        for sentence in sentences:
            # Only fingerprint substantial sentences
            if len(sentence.split()) > 8:
                # Create a simplified version (first 80% of words)
                words = sentence.split()
                simplified = " ".join(words[:int(len(words)*0.8)])
                fingerprint = hashlib.md5(simplified.encode()).hexdigest()
                fingerprints.add(fingerprint)
        
        return fingerprints
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate similarity between two text strings.
        Enhanced with semantic similarity considerations.
        
        Args:
            text1 (str): First text
            text2 (str): Second text
            
        Returns:
            float: Similarity score (0.0-1.0)
        """
        # Normalize texts
        t1 = text1.lower()
        t2 = text2.lower()
        
        # Split into words
        words1 = set(re.findall(r'\b\w+\b', t1))
        words2 = set(re.findall(r'\b\w+\b', t2))
        
        # Calculate Jaccard similarity
        if not words1 or not words2:
            return 0.0
            
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        jaccard_similarity = intersection / union if union > 0 else 0.0
        
        # Enhanced semantic analysis (simplified version)
        # Check for key phrases that might indicate similar meaning
        key_words1 = [w for w in words1 if len(w) > 4]  # Focus on substantive words
        key_words2 = [w for w in words2 if len(w) > 4]
        
        # Count similar word stems (crude approximation of semantic similarity)
        stem_similarity = 0.0
        if key_words1 and key_words2:
            stem_matches = 0
            for w1 in key_words1:
                for w2 in key_words2:
                    # Simple stem matching (first 5 chars)
                    if len(w1) >= 5 and len(w2) >= 5 and w1[:5] == w2[:5]:
                        stem_matches += 1
                        break
            
            stem_similarity = stem_matches / len(key_words1) if key_words1 else 0.0
        
        # Context similarity - check for similar phrases
        phrase_similarity = 0.0
        if len(t1) > 10 and len(t2) > 10:
            # Extract 3-word phrases
            t1_phrases = [t1[i:i+20] for i in range(0, len(t1)-20, 10)]
            t2_phrases = [t2[i:i+20] for i in range(0, len(t2)-20, 10)]
            
            phrase_matches = 0
            for p1 in t1_phrases:
                if any(self._simple_phrase_match(p1, p2) for p2 in t2_phrases):
                    phrase_matches += 1
            
            phrase_similarity = phrase_matches / len(t1_phrases) if t1_phrases else 0.0
        
        # Combined similarity score (weighted)
        similarity = (0.5 * jaccard_similarity) + (0.3 * stem_similarity) + (0.2 * phrase_similarity)
        
        return min(similarity, 1.0)  # Cap at 1.0
    
    def _simple_phrase_match(self, phrase1: str, phrase2: str) -> bool:
        """
        Simple helper to check if phrases are similar.
        
        Args:
            phrase1 (str): First phrase
            phrase2 (str): Second phrase
            
        Returns:
            bool: True if phrases seem similar
        """
        # Simple character overlap
        common_chars = sum(1 for c in phrase1 if c in phrase2)
        char_similarity = common_chars / len(phrase1) if phrase1 else 0
        
        return char_similarity > 0.7  # Threshold for phrase similarity
    
    def get_context_for_section(self, target_section_id: str, section_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Retrieve relevant context for generating a specific section.
        Enhanced with length guidance for content generation.
        
        Args:
            target_section_id (str): ID of the section to generate
            section_metadata (Dict[str, Any]): Metadata for the target section
            
        Returns:
            Dict[str, Any]: Compiled context for the section
        """
        logger.info(f"Building context for section {target_section_id}")
        
        # Build context structure
        context = {
            "section_summaries": {},
            "key_topics": [],
            "relevant_entities": [],
            "key_points": [],
            "continuity_guidelines": [],
            "avoid_repetition": [],
            "length_guidance": {}
        }
        
        # Add section summaries (prioritize related sections)
        related_section_ids = self._find_related_sections(target_section_id, section_metadata)
        for section_id in related_section_ids:
            if section_id in self.section_summaries:
                context["section_summaries"][section_id] = self.section_summaries[section_id]
        
        # Add top entities relevant to this section's topic
        section_topic = section_metadata.get("topic", "")
        section_title = section_metadata.get("title", "")
        relevant_entities = self._find_relevant_entities(section_topic or section_title)
        context["relevant_entities"] = relevant_entities[:5]  # Top 5 most relevant
        
        # Add key points that should be referenced or built upon
        context["key_points"] = self._find_relevant_key_points(target_section_id, section_metadata)
        
        # Add continuity guidelines
        context["continuity_guidelines"] = self._generate_continuity_guidelines(target_section_id, section_metadata)
        
        # Add repetition avoidance guidelines
        context["avoid_repetition"] = self._generate_repetition_avoidance_guidelines(target_section_id)
        
        # Track topics for continuity
        context["key_topics"] = self._get_key_topics_for_section(target_section_id, section_metadata)
        
        # Add length guidance
        length_assessment = self._assess_document_length()
        section_level = section_metadata.get("level", 1)
        estimated_remaining_sections = len(self._get_remaining_sections(target_section_id))
        
        # Calculate target word count for this section based on document targets
        target_section_words = 0
        if self.target_page_count > 0 and estimated_remaining_sections > 0:
            words_remaining = length_assessment.get("words_remaining", 0)
            
            # Allocate words based on section level (higher level sections get more words)
            base_allocation = words_remaining / max(1, estimated_remaining_sections)
            level_factor = 1.0
            if section_level == 1:
                level_factor = 1.5  # More content for major sections
            elif section_level == 2:
                level_factor = 1.2  # Slightly more for subsections
                
            target_section_words = int(base_allocation * level_factor)
        
        # Add length guidance to context
        context["length_guidance"] = {
            "document_status": length_assessment.get("status", "unknown"),
            "current_page_count": self.current_page_count,
            "target_page_count": self.target_page_count,
            "percentage_complete": length_assessment.get("percentage_of_target", 0),
            "target_section_words": target_section_words,
            "recommendation": length_assessment.get("recommendation", ""),
            "remaining_sections": estimated_remaining_sections
        }
        
        return context
        
    def _get_remaining_sections(self, current_section_id: str) -> List[str]:
        """
        Get a list of sections that remain to be processed after the current section.
        
        Args:
            current_section_id (str): Current section being processed
            
        Returns:
            List[str]: List of remaining section IDs
        """
        # This is a simplified implementation. In a real system, this would
        # use the document structure to determine remaining sections.
        remaining_sections = []
        
        # Collect all known section IDs
        all_section_ids = list(self.section_summaries.keys())
        
        # If we have position data, use it to determine remaining sections
        positions = {}
        for section_id, summary in self.section_summaries.items():
            position = summary.get("position", 0)
            positions[section_id] = position
            
        # Find current position
        current_position = positions.get(current_section_id, 0)
        
        # Collect sections with higher positions
        for section_id, position in positions.items():
            if position > current_position:
                remaining_sections.append(section_id)
                
        # Sort by position
        remaining_sections.sort(key=lambda s: positions.get(s, 0))
        
        return remaining_sections
    
    def suggest_content_expansion(self, section_id: str, current_content: str) -> Dict[str, Any]:
        """
        Suggest ways to expand content to meet length requirements.
        
        Args:
            section_id (str): Section ID
            current_content (str): Current content of the section
            
        Returns:
            Dict[str, Any]: Expansion suggestions
        """
        suggestions = {
            "recommendation": "",
            "expansion_points": [],
            "underdeveloped_topics": [],
            "entity_elaboration": []
        }
        
        # Get length assessment
        length_assessment = self._assess_document_length()
        
        # Only suggest expansion if under target
        if length_assessment.get("status", "") not in ["significantly_under_target", "slightly_under_target"]:
            suggestions["recommendation"] = "No expansion needed"
            return suggestions
        
        # Calculate current word count
        current_words = len(re.findall(r'\b\w+\b', current_content))
        
        # Determine word count target for this section
        target_words = self.section_word_counts.get(section_id, 0)
        if self.target_page_count > 0:
            # Adjust target based on current document length status
            remaining_sections = len(self._get_remaining_sections(section_id))
            words_remaining = length_assessment.get("words_remaining", 0)
            
            if remaining_sections > 0:
                words_per_section = words_remaining / remaining_sections
                target_words = max(target_words, words_per_section)
        
        # Set expansion goal
        expansion_needed = max(0, target_words - current_words)
        
        if expansion_needed <= 0:
            suggestions["recommendation"] = "Section length is sufficient"
            return suggestions
            
        suggestions["recommendation"] = f"Expand content by approximately {expansion_needed} words"
        
        # Find underdeveloped topics
        section_topics = self._extract_topics(current_content)
        for topic, relevance in section_topics:
            # Check how extensively this topic is covered
            topic_sentences = self._extract_topic_sentences(topic, current_content)
            
            if len(topic_sentences) < 3:  # Not well developed
                suggestions["underdeveloped_topics"].append({
                    "topic": topic,
                    "current_coverage": len(topic_sentences),
                    "suggestion": f"Expand on '{topic}' with more details and examples"
                })
        
        # Suggest elaboration on entities
        for entity in self._find_relevant_entities(current_content):
            entity_name = entity.get("entity", "")
            if entity_name and entity.get("occurrences", 0) < 3:
                suggestions["entity_elaboration"].append({
                    "entity": entity_name,
                    "suggestion": f"Elaborate more on '{entity_name}'"
                })
        
        # General expansion points
        suggestions["expansion_points"] = [
            "Add more examples to illustrate key points",
            "Include additional supporting evidence for claims",
            "Develop connections between concepts more thoroughly",
            "Elaborate on implications or applications of the topic",
            "Include relevant statistical data or research findings"
        ]
        
        return suggestions
    
    def _find_related_sections(self, section_id: str, metadata: Dict[str, Any]) -> List[str]:
        """
        Find sections related to the target section.
        
        Args:
            section_id (str): Target section ID
            metadata (Dict[str, Any]): Section metadata
            
        Returns:
            List[str]: List of related section IDs
        """
        related_sections = []
        
        # Add previous and next sections if available
        if "previous_section_id" in metadata:
            related_sections.append(metadata["previous_section_id"])
        if "next_section_id" in metadata:
            related_sections.append(metadata["next_section_id"])
        
        # Add parent and child sections if available
        if "parent_section_id" in metadata:
            related_sections.append(metadata["parent_section_id"])
        if "child_section_ids" in metadata:
            related_sections.extend(metadata["child_section_ids"])
        
        # Add sections that share topics
        section_topic = metadata.get("topic", "")
        if section_topic:
            for topic, details in self.topic_development.items():
                if self._calculate_text_similarity(topic, section_topic) > 0.5:
                    related_sections.extend(details["sections"])
        
        # Remove duplicates and the target section itself
        unique_related = [s for s in related_sections if s != section_id]
        return list(dict.fromkeys(unique_related))  # Preserves order while removing duplicates
    
    def _find_relevant_entities(self, topic: str) -> List[Dict[str, Any]]:
        """
        Find entities relevant to a specific topic.
        
        Args:
            topic (str): The topic to find relevant entities for
            
        Returns:
            List[Dict[str, Any]]: List of relevant entities with metadata
        """
        relevant_entities = []
        
        for entity, details in self.entity_tracker.items():
            # Skip entities with very few occurrences
            if details["occurrences"] < 2:
                continue
                
            # Calculate relevance based on topic similarity and occurrence count
            topic_similarity = self._calculate_text_similarity(entity, topic)
            
            # Add description similarity if available
            description_similarity = 0.0
            if details["descriptions"]:
                best_desc_sim = max(self._calculate_text_similarity(desc, topic) 
                                  for desc in details["descriptions"])
                description_similarity = best_desc_sim
            
            # Combine signals for relevance score
            relevance_score = (0.4 * topic_similarity + 
                             0.3 * description_similarity + 
                             0.3 * min(1.0, details["occurrences"] / 5))
            
            if relevance_score > 0.2:  # Minimum relevance threshold
                relevant_entities.append({
                    "entity": entity,
                    "relevance": relevance_score,
                    "occurrences": details["occurrences"],
                    "description": details["descriptions"][0] if details["descriptions"] else "",
                    "sections": list(details["sections"])
                })
        
        # Sort by relevance
        relevant_entities.sort(key=lambda x: x["relevance"], reverse=True)
        return relevant_entities
    
    def _find_relevant_key_points(self, section_id: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Find key points relevant to the target section.
        
        Args:
            section_id (str): Target section ID
            metadata (Dict[str, Any]): Section metadata
            
        Returns:
            List[Dict[str, Any]]: List of relevant key points
        """
        section_topic = metadata.get("topic", "")
        section_title = metadata.get("title", "")
        
        # Find related sections
        related_section_ids = self._find_related_sections(section_id, metadata)
        
        relevant_points = []
        for point in self.key_points_registry:
            # Points from related sections are relevant
            if point["section_id"] in related_section_ids:
                relevance = 0.7
            # Points with content similar to the topic are relevant
            elif section_topic and self._calculate_text_similarity(point["content"], section_topic) > 0.4:
                relevance = 0.6
            # Points with content similar to the title are relevant
            elif section_title and self._calculate_text_similarity(point["content"], section_title) > 0.4:
                relevance = 0.5
            else:
                continue  # Skip points that don't meet any relevance criteria
            
            # Include the point with its relevance score
            relevant_points.append({
                "content": point["content"],
                "source_section": point["section_id"],
                "relevance": relevance
            })
        
        # Sort by relevance
        relevant_points.sort(key=lambda x: x["relevance"], reverse=True)
        return relevant_points[:5]  # Return top 5
    
    def _generate_continuity_guidelines(self, section_id: str, metadata: Dict[str, Any]) -> List[str]:
        """
        Generate guidelines for maintaining continuity in the target section.
        
        Args:
            section_id (str): Target section ID
            metadata (Dict[str, Any]): Section metadata
            
        Returns:
            List[str]: List of continuity guidelines
        """
        guidelines = []
        
        # Add guidelines for referencing previous topics
        if "previous_section_id" in metadata and metadata["previous_section_id"] in self.section_summaries:
            prev_id = metadata["previous_section_id"]
            prev_title = self.section_summaries[prev_id]["title"]
            guidelines.append(f"Reference key ideas from the previous section '{prev_title}'")
        
        # Add guidelines for building on key topics
        section_topic = metadata.get("topic", "")
        if section_topic:
            for topic, details in self.topic_development.items():
                if self._calculate_text_similarity(topic, section_topic) > 0.5 and details["sections"]:
                    guidelines.append(f"Continue developing the topic '{topic}' from previous sections")
                    break
        
        # Add guidelines for maintaining entity consistency
        relevant_entities = self._find_relevant_entities(section_topic or metadata.get("title", ""))
        if relevant_entities:
            entity_names = [e["entity"] for e in relevant_entities[:3]]
            guidelines.append(f"Maintain consistent references to key entities: {', '.join(entity_names)}")
        
        # Add general continuity guidelines
        guidelines.append("Ensure logical progression from previous content")
        guidelines.append("Use transitional phrases to connect with previous sections")
        
        return guidelines
    
    def _generate_repetition_avoidance_guidelines(self, section_id: str) -> List[str]:
        """
        Generate guidelines for avoiding repetition in the target section.
        
        Args:
            section_id (str): Target section ID
            
        Returns:
            List[str]: List of repetition avoidance guidelines
        """
        guidelines = []
        
        # Add general repetition avoidance guideline
        guidelines.append("Avoid repeating information already covered in previous sections")
        
        # Add specific phrases to avoid if they've been used frequently
        repeated_phrases = []
        for point in self.key_points_registry:
            # Extract potential repeated phrases (simplified approach)
            words = point["content"].split()
            if len(words) >= 5:
                for i in range(len(words) - 4):
                    phrase = " ".join(words[i:i+5])
                    repeated_phrases.append(phrase)
        
        # Count phrase occurrences
        phrase_counts = defaultdict(int)
        for phrase in repeated_phrases:
            phrase_counts[phrase] += 1
        
        # Find frequently used phrases
        frequent_phrases = [phrase for phrase, count in phrase_counts.items() if count > 1]
        if frequent_phrases:
            sample_phrases = frequent_phrases[:3]  # Limit to 3 examples
            guidelines.append(f"Avoid repeating common phrases like: {'; '.join(sample_phrases)}")
        
        return guidelines
    
    def _update_topic_development(self, section_id: str, content: str, metadata: Dict[str, Any]) -> None:
        """
        Update the topic development tracker with content from a new section.
        
        Args:
            section_id (str): Section ID
            content (str): Section content
            metadata (Dict[str, Any]): Section metadata
        """
        # Extract topics from content
        topics = self._extract_topics(content)
        
        for topic, relevance in topics:
            # Update existing topic or create new entry
            if topic not in self.topic_development:
                self.topic_development[topic] = {
                    "sections": [],
                    "progression": [],
                    "summary": "",
                    "importance": relevance
                }
            
            # Add to topic development
            if section_id not in self.topic_development[topic]["sections"]:
                self.topic_development[topic]["sections"].append(section_id)
                
                # Extract how this topic was developed in this section
                topic_sentences = self._extract_topic_sentences(topic, content)
                if topic_sentences:
                    progression_entry = {
                        "section_id": section_id,
                        "development": topic_sentences[0] if topic_sentences else "",
                        "relevance": relevance
                    }
                    self.topic_development[topic]["progression"].append(progression_entry)
                
                # Update topic importance
                self.topic_development[topic]["importance"] = max(
                    self.topic_development[topic]["importance"],
                    relevance
                )
                
                # Update summary if this is a highly relevant development
                if relevance > 0.7 and topic_sentences:
                    self.topic_development[topic]["summary"] = topic_sentences[0]
    
    def _extract_topics(self, content: str) -> List[Tuple[str, float]]:
        """
        Extract main topics from content with relevance scores.
        
        Args:
            content (str): Content to extract topics from
            
        Returns:
            List[Tuple[str, float]]: List of (topic, relevance) pairs
        """
        # In a production system, this would use topic modeling or an LLM
        # For this implementation, we'll use a simplified approach
        
        topics = []
        
        # Extract noun phrases as potential topics
        noun_phrase_pattern = r'\b([A-Za-z][a-z]*(?:\s+[a-z]+){0,3}(?:\s+[A-Za-z][a-z]*)?)\b'
        phrases = re.findall(noun_phrase_pattern, content)
        
        # Count phrase occurrences
        phrase_counts = defaultdict(int)
        for phrase in phrases:
            if len(phrase.split()) >= 2:  # Only multi-word phrases
                phrase_counts[phrase] += 1
        
        # Calculate relevance based on frequency and position
        for phrase, count in phrase_counts.items():
            # Skip very common phrases and single words
            if count < 2 or len(phrase.split()) < 2 or len(phrase) < 5:
                continue
                
            # Calculate position score (higher if appears early)
            position = content.find(phrase) / len(content)
            position_score = 1.0 - min(position, 0.8)  # Earlier is better
            
            # Calculate frequency score
            frequency_score = min(count / 5, 1.0)  # Cap at 1.0
            
            # Calculate final relevance
            relevance = (0.7 * frequency_score + 0.3 * position_score)
            
            if relevance > 0.4:  # Minimum relevance threshold
                topics.append((phrase, relevance))
        
        # Sort by relevance
        topics.sort(key=lambda x: x[1], reverse=True)
        return topics[:5]  # Return top 5 topics
    
    def _extract_topic_sentences(self, topic: str, content: str) -> List[str]:
        """
        Extract sentences that develop a specific topic.
        
        Args:
            topic (str): Topic to find sentences for
            content (str): Content to search in
            
        Returns:
            List[str]: List of sentences developing the topic
        """
        topic_sentences = []
        
        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', content)
        
        for sentence in sentences:
            # Check if sentence contains the topic or is highly related
            if topic.lower() in sentence.lower() or self._calculate_text_similarity(topic, sentence) > 0.3:
                # Only include substantial sentences
                if len(sentence.split()) >= 5:
                    topic_sentences.append(sentence)
        
        return topic_sentences
    
    def _record_transition(self, from_section_id: str, to_section_id: str, transition_text: str) -> None:
        """
        Record a transition between sections for coherence analysis.
        
        Args:
            from_section_id (str): Source section ID
            to_section_id (str): Target section ID
            transition_text (str): Text of the transition
        """
        self.transition_registry[from_section_id][to_section_id] = {
            "text": transition_text,
            "quality": self._evaluate_transition_quality(transition_text)
        }
    
    def _evaluate_transition_quality(self, transition_text: str) -> float:
        """
        Evaluate the quality of a section transition.
        
        Args:
            transition_text (str): Transition text to evaluate
            
        Returns:
            float: Quality score (0.0-1.0)
        """
        # Look for transition words/phrases
        transition_markers = [
            "therefore", "consequently", "as a result", "thus", "hence",
            "in addition", "furthermore", "moreover", "similarly", "likewise",
            "in contrast", "conversely", "on the other hand", "however",
            "building on", "expanding", "to continue", "next", "following"
        ]
        
        # Count transition markers
        marker_count = sum(1 for marker in transition_markers if marker in transition_text.lower())
        
        # Calculate base quality score
        base_quality = min(marker_count / 2, 1.0)  # Cap at 1.0
        
        # Adjust based on length (too short transitions are penalized)
        length_factor = min(len(transition_text) / 100, 1.0)
        
        return base_quality * length_factor
    
    def _detect_contradictions(self, content: str) -> List[Dict[str, Any]]:
        """
        Detect potential contradictions with previously established information.
        
        Args:
            content (str): New content to check
            
        Returns:
            List[Dict[str, Any]]: List of potential contradictions
        """
        contradictions = []
        
        # In a production system, this would use more sophisticated NLP
        # For this implementation, we'll use a simple heuristic approach
        
        # Check against key points for conflicting statements
        sentences = re.split(r'(?<=[.!?])\s+', content)
        
        for sentence in sentences:
            for point in self.key_points_registry:
                # Skip very short sentences
                if len(sentence) < 20:
                    continue
                    
                # Check for negative markers that might indicate contradiction
                has_negation = any(neg in sentence.lower() for neg in 
                                 ["not", "never", "no", "contrary", "unlike", "oppose", "disagree"])
                
                if has_negation:
                    # Calculate similarity to existing point
                    similarity = self._calculate_text_similarity(sentence, point["content"])
                    
                    if similarity > 0.3:  # Similar enough to check for contradiction
                        contradictions.append({
                            "new_statement": sentence,
                            "existing_statement": point["content"],
                            "source_section": point["section_id"],
                            "similarity": similarity,
                            "confidence": similarity * (0.7 if has_negation else 0.3)
                        })
        
        # Sort by confidence
        contradictions.sort(key=lambda x: x["confidence"], reverse=True)
        
        return contradictions[:3]  # Return top 3 potential contradictions
    
    def _get_key_topics_for_section(self, section_id: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Get key topics that should be addressed in a section.
        
        Args:
            section_id (str): Target section ID
            metadata (Dict[str, Any]): Section metadata
            
        Returns:
            List[Dict[str, Any]]: List of key topics with development history
        """
        section_title = metadata.get("title", "")
        
        key_topics = []
        
        # Find topics related to section title
        for topic, details in self.topic_development.items():
            # Calculate relevance to this section
            title_similarity = self._calculate_text_similarity(topic, section_title)
            progression_count = len(details["progression"])
            
            relevance = (0.6 * title_similarity + 0.4 * min(progression_count / 3, 1.0))
            
            if relevance > 0.3:  # Minimum relevance threshold
                topic_info = {
                    "topic": topic,
                    "relevance": relevance,
                    "development": []
                }
                
                # Add previous development of this topic
                for prog in details["progression"]:
                    topic_info["development"].append({
                        "section_id": prog["section_id"],
                        "summary": prog["development"][:150]  # Truncate for brevity
                    })
                
                key_topics.append(topic_info)
        
        # Sort by relevance
        key_topics.sort(key=lambda x: x["relevance"], reverse=True)
        
        return key_topics[:3]  # Return top 3 most relevant topics
    
    def enhance_section_flow(self,
                           previous_section_id: Optional[str],
                           current_section_id: str,
                           next_section_id: Optional[str]) -> Dict[str, Any]:
        """
        Generate guidelines to enhance flow between consecutive sections.
        Enhanced with length-related recommendations.
        
        Args:
            previous_section_id (Optional[str]): ID of the previous section
            current_section_id (str): ID of the current section
            next_section_id (Optional[str]): ID of the next section
            
        Returns:
            Dict[str, Any]: Flow enhancement recommendations
        """
        recommendations = {
            "intro_recommendations": [],
            "body_recommendations": [],
            "conclusion_recommendations": [],
            "transition_phrases": {
                "from_previous": [],
                "to_next": []
            },
            "length_recommendations": []
        }
        
        # Generate intro recommendations based on previous section
        if previous_section_id and previous_section_id in self.section_summaries:
            prev_summary = self.section_summaries[previous_section_id]["summary"]
            recommendations["intro_recommendations"] = [
                f"Reference the previous section's conclusion about '{prev_summary[:50]}...'",
                "Use transition words to bridge from previous content",
                "Acknowledge key entities established previously"
            ]
            
            # Suggest transition phrases from previous section
            recommendations["transition_phrases"]["from_previous"] = [
                "Building upon the previous discussion...",
                "Following the analysis of...",
                "Having established...",
                "With this foundation...",
                "Expanding on these concepts..."
            ]
        
        # Generate conclusion recommendations based on next section
        if next_section_id and next_section_id in self.section_summaries:
            next_title = self.section_summaries[next_section_id]["title"]
            recommendations["conclusion_recommendations"] = [
                f"Prepare reader for next section on '{next_title}'",
                "Raise questions that the next section will address",
                "Summarize key points before transitioning"
            ]
            
            # Suggest transition phrases to next section
            recommendations["transition_phrases"]["to_next"] = [
                "This leads us to consider...",
                "Next, we will explore...",
                "This foundation allows us to examine...",
                "With these principles established, we can now turn to...",
                "These findings set the stage for..."
            ]
        
        # Generate body content recommendations
        recommendations["body_recommendations"] = [
            "Maintain consistent terminology throughout the section",
            "Develop each point with supporting evidence",
            "Create logical paragraphs that each advance the section's purpose"
        ]
        
        # Add topic continuity recommendations
        key_topics = self._get_key_topics_for_section(current_section_id,
                                                    {"title": self.section_summaries.get(current_section_id, {}).get("title", "")})
        
        if key_topics:
            topic_recs = [f"Continue developing the topic of '{topic['topic']}'" for topic in key_topics]
            recommendations["body_recommendations"].extend(topic_recs)
        
        # Add length-related recommendations
        length_assessment = self._assess_document_length()
        current_status = length_assessment.get("status", "unknown")
        
        # Get section word count if available
        section_word_count = 0
        if current_section_id in self.section_word_counts:
            section_word_count = self.section_word_counts[current_section_id]
        
        # Calculate remaining sections
        remaining_sections = len(self._get_remaining_sections(current_section_id))
        
        # Add length recommendations based on document status
        if current_status == "significantly_under_target":
            recommendations["length_recommendations"] = [
                f"Expand this section significantly to help meet the overall document length target",
                "Add more detailed examples and explanations to key points",
                f"Target approximately {int(length_assessment.get('words_remaining', 0) / max(remaining_sections, 1) * 1.2)} words for this section"
            ]
        elif current_status == "slightly_under_target":
            recommendations["length_recommendations"] = [
                "Consider moderate expansion of this section to help reach document length targets",
                "Add additional supporting details where appropriate",
                f"Target approximately {int(length_assessment.get('words_remaining', 0) / max(remaining_sections, 1) * 1.1)} words for this section"
            ]
        elif current_status == "on_target":
            recommendations["length_recommendations"] = [
                "Maintain current content depth to stay on target for document length",
                "Focus on quality and clarity rather than expansion"
            ]
        elif current_status == "slightly_over_target":
            recommendations["length_recommendations"] = [
                "Consider slight condensation where appropriate",
                "Focus on precision and clarity rather than length"
            ]
        elif current_status == "significantly_over_target":
            recommendations["length_recommendations"] = [
                "Condense content where possible without losing key information",
                "Focus on the most critical points and examples",
                "Remove redundant explanations"
            ]
        
        return recommendations
    
    def generate_section_transitions(self, 
                                  from_section_id: str, 
                                  to_section_id: str) -> List[str]:
        """
        Generate transition text suggestions between two sections.
        
        Args:
            from_section_id (str): Source section ID
            to_section_id (str): Target section ID
            
        Returns:
            List[str]: List of suggested transitions
        """
        transitions = []
        
        # Get section information
        from_section = self.section_summaries.get(from_section_id, {})
        to_section = self.section_summaries.get(to_section_id, {})
        
        if not from_section or not to_section:
            # Default transitions if section info not available
            return [
                "Building on the previous discussion, we now turn our attention to...",
                "Having established these key points, we can now explore...",
                "This leads us to the next important area of consideration..."
            ]
        
        from_title = from_section.get("title", "the previous section")
        to_title = to_section.get("title", "this section")
        
        # Generate specific transitions based on section relationships
        from_level = from_section.get("level", 1)
        to_level = to_section.get("level", 1)
        
        if from_level < to_level:
            # Moving to a more specific/detailed section
            transitions.append(f"Having examined the broader topic of {from_title}, we now delve into the specific area of {to_title}.")
            transitions.append(f"Within the framework of {from_title}, let us now explore {to_title} in greater detail.")
        elif from_level > to_level:
            # Moving to a more general section
            transitions.append(f"After exploring the specific details of {from_title}, we now broaden our perspective to consider {to_title}.")
            transitions.append(f"Building on our understanding of {from_title}, we can now place this within the larger context of {to_title}.")
        else:
            # Same level, lateral movement
            transitions.append(f"Having discussed {from_title}, we now turn our attention to the related area of {to_title}.")
            transitions.append(f"Complementing our analysis of {from_title}, we now examine {to_title}.")
        
        # Add transition based on topic continuity if available
        shared_topics = self._find_shared_topics(from_section_id, to_section_id)
        if shared_topics:
            main_topic = shared_topics[0]
            transitions.append(f"Continuing our exploration of {main_topic}, we shift from {from_title} to examine how {to_title} relates to this key theme.")
            transitions.append(f"The topic of {main_topic} bridges our discussion from {from_title} to {to_title}.")
        
        return transitions
    
    def _find_shared_topics(self, section_id1: str, section_id2: str) -> List[str]:
        """
        Find topics shared between two sections.
        
        Args:
            section_id1 (str): First section ID
            section_id2 (str): Second section ID
            
        Returns:
            List[str]: List of shared topics
        """
        shared_topics = []
        
        for topic, details in self.topic_development.items():
            if section_id1 in details["sections"] and section_id2 in details["sections"]:
                shared_topics.append(topic)
        
        return shared_topics
    
    def get_content_continuity_metrics(self) -> Dict[str, Any]:
        """
        Get comprehensive metrics on content continuity.
        
        Returns:
            Dict[str, Any]: Continuity metrics
        """
        # Calculate metrics
        metrics = {
            "entity_tracking": {
                "total_entities": len(self.entity_tracker),
                "entities_by_frequency": self._get_top_entities_by_frequency(10),
                "entity_consistency": self._calculate_entity_consistency()
            },
            "topic_development": {
                "total_topics": len(self.topic_development),
                "top_topics": self._get_top_topics(5),
                "topic_progression": self._calculate_topic_progression()
            },
            "section_coherence": {
                "transition_quality": self._calculate_transition_quality_metrics(),
                "flow_metrics": self._calculate_flow_metrics()
            },
            "repetition_metrics": {
                "fingerprint_count": len(self.content_fingerprints),
                "repetition_hotspots": self._identify_repetition_hotspots()
            }
        }
        
        return metrics
    
    def _get_top_entities_by_frequency(self, limit: int) -> List[Dict[str, Any]]:
        """
        Get the top entities by frequency.
        
        Args:
            limit (int): Maximum number of entities to return
            
        Returns:
            List[Dict[str, Any]]: List of top entities with metadata
        """
        top_entities = []
        
        for entity, details in self.entity_tracker.items():
            if details["occurrences"] >= 2:  # Only include entities with multiple occurrences
                top_entities.append({
                    "entity": entity,
                    "occurrences": details["occurrences"],
                    "sections": len(details["sections"]),
                    "description": details["descriptions"][0] if details["descriptions"] else ""
                })
        
        # Sort by occurrences
        top_entities.sort(key=lambda x: x["occurrences"], reverse=True)
        return top_entities[:limit]
    
    def _calculate_entity_consistency(self) -> float:
        """
        Calculate entity consistency score.
        
        Returns:
            float: Consistency score (0.0-1.0)
        """
        if not self.entity_tracker:
            return 0.0
            
        # Calculate consistency based on section coverage
        section_counts = [len(details["sections"]) for details in self.entity_tracker.values()]
        
        if not section_counts:
            return 0.0
            
        avg_section_coverage = sum(section_counts) / len(section_counts)
        max_possible_coverage = len(self.section_summaries) if self.section_summaries else 1
        
        return min(avg_section_coverage / max_possible_coverage, 1.0)
    
    def _get_top_topics(self, limit: int) -> List[Dict[str, Any]]:
        """
        Get the top topics by importance.
        
        Args:
            limit (int): Maximum number of topics to return
            
        Returns:
            List[Dict[str, Any]]: List of top topics with metadata
        """
        top_topics = []
        
        for topic, details in self.topic_development.items():
            if details["sections"]:  # Only include topics with associated sections
                top_topics.append({
                    "topic": topic,
                    "importance": details["importance"],
                    "section_count": len(details["sections"]),
                    "summary": details["summary"]
                })
        
        # Sort by importance
        top_topics.sort(key=lambda x: x["importance"], reverse=True)
        return top_topics[:limit]
    
    def _calculate_topic_progression(self) -> float:
        """
        Calculate topic progression score.
        
        Returns:
            float: Progression score (0.0-1.0)
        """
        if not self.topic_development:
            return 0.0
            
        # Calculate progression based on development across sections
        progression_scores = []
        
        for topic, details in self.topic_development.items():
            if len(details["progression"]) > 1:
                # Topic appears in multiple sections - good progression
                progression_scores.append(min(len(details["progression"]) / 3, 1.0))
            elif len(details["progression"]) == 1:
                # Topic appears in only one section - minimal progression
                progression_scores.append(0.3)
            else:
                # Topic has no recorded progression
                progression_scores.append(0.0)
        
        if not progression_scores:
            return 0.0
            
        return sum(progression_scores) / len(progression_scores)
    
    def _calculate_transition_quality_metrics(self) -> Dict[str, Any]:
        """
        Calculate metrics for transition quality.
        
        Returns:
            Dict[str, Any]: Transition quality metrics
        """
        metrics = {
            "total_transitions": 0,
            "average_quality": 0.0,
            "quality_distribution": {
                "excellent": 0,
                "good": 0,
                "adequate": 0,
                "poor": 0
            }
        }
        
        quality_scores = []
        
        for from_id, transitions in self.transition_registry.items():
            for to_id, details in transitions.items():
                quality_scores.append(details["quality"])
                
                # Update quality distribution
                if details["quality"] >= 0.8:
                    metrics["quality_distribution"]["excellent"] += 1
                elif details["quality"] >= 0.6:
                    metrics["quality_distribution"]["good"] += 1
                elif details["quality"] >= 0.4:
                    metrics["quality_distribution"]["adequate"] += 1
                else:
                    metrics["quality_distribution"]["poor"] += 1
        
        metrics["total_transitions"] = len(quality_scores)
        
        if quality_scores:
            metrics["average_quality"] = sum(quality_scores) / len(quality_scores)
        
        return metrics
    
    def _calculate_flow_metrics(self) -> Dict[str, float]:
        """
        Calculate metrics for document flow.
        
        Returns:
            Dict[str, float]: Flow metrics
        """
        # Calculate flow metrics based on topic continuity and transitions
        topic_continuity = self._calculate_topic_progression()
        
        transition_metrics = self._calculate_transition_quality_metrics()
        transition_quality = transition_metrics["average_quality"] if transition_metrics["total_transitions"] > 0 else 0.0
        
        # Calculate entity consistency
        entity_consistency = self._calculate_entity_consistency()
        
        # Calculate contradiction score (lower is better)
        contradiction_score = len(self.contradiction_tracker) / max(len(self.section_summaries), 1)
        contradiction_score = max(0.0, 1.0 - contradiction_score)  # Invert so higher is better
        
        # Calculate overall flow score
        flow_score = (0.3 * topic_continuity + 
                    0.3 * transition_quality + 
                    0.2 * entity_consistency + 
                    0.2 * contradiction_score)
        
        return {
            "overall_flow": flow_score,
            "topic_continuity": topic_continuity,
            "transition_quality": transition_quality,
            "entity_consistency": entity_consistency,
            "contradiction_free": contradiction_score
        }
    
    def _identify_repetition_hotspots(self) -> List[Dict[str, Any]]:
        """
        Identify hotspots of content repetition.
        
        Returns:
            List[Dict[str, Any]]: List of repetition hotspots
        """
        # In a full implementation, this would analyze patterns of repetition
        # For now, return a placeholder implementation
        hotspots = []
        
        # Look for sections with high repetition
        for section_id, summary in self.section_summaries.items():
            repeated_phrases = []
            
            # Check if key phrases from this section appear in other sections
            for other_id, other_summary in self.section_summaries.items():
                if section_id != other_id:
                    # Simple overlap check
                    sentences = re.split(r'(?<=[.!?])\s+', summary.get("summary", ""))
                    for sentence in sentences:
                        if len(sentence) > 20 and sentence in other_summary.get("summary", ""):
                            repeated_phrases.append({
                                "phrase": sentence,
                                "repeated_in": other_id
                            })
            
            if repeated_phrases:
                hotspots.append({
                    "section_id": section_id,
                    "section_title": summary.get("title", "Untitled"),
                    "repeated_phrases": repeated_phrases,
                    "severity": "high" if len(repeated_phrases) > 2 else "medium"
                })
        
        return hotspots
    
    def export_context(self, filepath: str) -> bool:
        """
        Export the current context to a JSON file.
        
        Args:
            filepath (str): Path to save the context file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Prepare exportable context
            context = {
                "entity_tracker": {k: {"occurrences": v["occurrences"], 
                                     "sections": list(v["sections"]),
                                     "descriptions": v["descriptions"]} 
                                 for k, v in self.entity_tracker.items()},
                "key_points": self.key_points_registry,
                "section_summaries": self.section_summaries,
                "topic_development": {k: {"sections": v["sections"],
                                       "summary": v["summary"],
                                       "importance": v["importance"]}
                                    for k, v in self.topic_development.items()}
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(context, f, indent=2)
                
            logger.info(f"Exported content continuity context to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting context to file: {str(e)}")
            return False
    
    def import_context(self, filepath: str) -> bool:
        """
        Import context from a JSON file.
        
        Args:
            filepath (str): Path to the context file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                context = json.load(f)
            
            # Restore entity tracker
            for entity, details in context.get("entity_tracker", {}).items():
                self.entity_tracker[entity]["occurrences"] = details.get("occurrences", 0)
                self.entity_tracker[entity]["sections"] = set(details.get("sections", []))
                self.entity_tracker[entity]["descriptions"] = details.get("descriptions", [])
            
            # Restore key points registry
            self.key_points_registry = context.get("key_points", [])
            
            # Restore section summaries
            self.section_summaries = context.get("section_summaries", {})
            
            # Restore topic development
            for topic, details in context.get("topic_development", {}).items():
                self.topic_development[topic]["sections"] = details.get("sections", [])
                self.topic_development[topic]["summary"] = details.get("summary", "")
                self.topic_development[topic]["importance"] = details.get("importance", 0)
            
            logger.info(f"Imported content continuity context from {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error importing context from file: {str(e)}")
            return False
            
    def integrate_with_page_management(self, page_system: Any) -> Dict[str, Any]:
        """
        Integrate with a PageManagementSystem to coordinate content length.
        
        Args:
            page_system: The PageManagementSystem instance to integrate with
            
        Returns:
            Dict[str, Any]: Integration status and metrics
        """
        # Get page targets from the page management system
        target_pages = getattr(page_system, "target_pages", 0)
        pages_per_section = getattr(page_system, "pages_per_section", {})
        words_per_page = getattr(page_system, "words_per_page", 300)
        
        # Update our internal targets
        self.set_page_target(target_pages, words_per_page)
        
        # Sync section-specific page allocations if available
        if pages_per_section:
            for section_id, pages in pages_per_section.items():
                self.pages_per_section[section_id] = pages
        
        # Calculate current status
        length_assessment = self._assess_document_length()
        
        # Return integration status
        return {
            "integration_successful": True,
            "target_pages": target_pages,
            "words_per_page": words_per_page,
            "current_pages": self.current_page_count,
            "length_status": length_assessment.get("status", "unknown"),
            "synchronization_complete": True
        }
    
    def get_page_metrics(self) -> Dict[str, Any]:
        """
        Get detailed page and length metrics for all sections.
        
        Returns:
            Dict[str, Any]: Comprehensive page metrics
        """
        section_metrics = {}
        
        # Collect metrics for each section
        for section_id, summary in self.section_summaries.items():
            section_metrics[section_id] = {
                "title": summary.get("title", "Untitled"),
                "word_count": self.section_word_counts.get(section_id, 0),
                "estimated_pages": self.pages_per_section.get(section_id, 0),
                "level": summary.get("level", 1),
                "position": summary.get("position", 0)
            }
        
        # Calculate document totals
        length_assessment = self._assess_document_length()
        
        return {
            "sections": section_metrics,
            "total_words": self.total_word_count,
            "total_pages": self.current_page_count,
            "target_pages": self.target_page_count,
            "words_per_page": self.words_per_page,
            "status": length_assessment.get("status", "unknown"),
            "words_remaining": length_assessment.get("words_remaining", 0),
            "percentage_of_target": length_assessment.get("percentage_of_target", 0)
        }


# Example usage
if __name__ == "__main__":
    # Initialize ContentContinuityHandler
    handler = ContentContinuityHandler()
    
    # Example section content
    section1_content = """
    Artificial Intelligence (AI) refers to the simulation of human intelligence in machines that are programmed to think and learn like humans. The term may also be applied to any machine that exhibits traits associated with a human mind such as learning and problem-solving.
    
    The core concept of AI is to create systems that can perform tasks that would typically require human intelligence. These include visual perception, speech recognition, decision-making, and translation between languages.
    """
    
    section2_content = """
    Machine Learning is a subset of Artificial Intelligence that provides systems the ability to automatically learn and improve from experience without being explicitly programmed. Machine Learning focuses on the development of computer programs that can access data and use it to learn for themselves.
    
    The process of learning begins with observations or data, such as examples, direct experience, or instruction, in order to look for patterns in data and make better decisions in the future based on the examples that we provide.
    """
    
    # Update context with sections
    handler.update_context_from_section("section1", section1_content, {
        "title": "Introduction to Artificial Intelligence",
        "level": 1,
        "position": 1
    })
    
    handler.update_context_from_section("section2", section2_content, {
        "title": "Machine Learning Fundamentals",
        "level": 2,
        "position": 2,
        "previous_section_id": "section1"
    })
    
    # Get context for a new section
    context = handler.get_context_for_section("section3", {
        "title": "Deep Learning Applications",
        "level": 2,
        "previous_section_id": "section2"
    })
    
    # Generate transitions between sections
    transitions = handler.generate_section_transitions("section2", "section3")
    
    # Check for repetition in new content
    new_content = """
    Deep Learning is a subset of Machine Learning that uses neural networks with multiple layers (deep neural networks) to analyze various factors of data. Deep Learning is particularly powerful for processing unstructured data such as images, text, and audio.
    
    Unlike traditional Machine Learning algorithms, Deep Learning can automatically discover the representations needed for feature detection or classification from raw data, eliminating the need for manual feature extraction.
    """
    
    repetition_analysis = handler.detect_repetition(new_content)
    
    # Print results
    print(f"Repetition detected: {repetition_analysis['repetition_detected']}")
    print(f"Recommended transitions: {transitions[0]}")