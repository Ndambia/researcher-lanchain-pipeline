#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ChunkManager Module

This module implements the ChunkManager class for managing document chunk generation
in a token-constrained environment. The ChunkManager is responsible for tracking
sections requiring content, managing processing state between chunks, prioritizing
sections based on importance, and handling content distribution across chunks.
"""

import logging
import heapq
from typing import Dict, List, Optional, Set, Any, Tuple, Callable
from enum import Enum
import json
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SectionStatus(Enum):
    """Enum to track the status of document sections."""
    PENDING = "pending"          # Section not yet processed
    IN_PROGRESS = "in_progress"  # Section currently being processed
    COMPLETED = "completed"      # Section processing completed
    DEFERRED = "deferred"        # Section deferred to later chunk
    FAILED = "failed"            # Section processing failed


class SectionPriority(Enum):
    """Enum to define priority levels for document sections."""
    CRITICAL = 1   # Essential sections (e.g., main arguments, conclusions)
    HIGH = 2       # Important sections (e.g., methodology, key findings)
    MEDIUM = 3     # Standard sections (e.g., background, literature review)
    LOW = 4        # Optional sections (e.g., supplementary details)


class ChunkManager:
    """
    Manages document chunks and section processing for token-constrained document generation.
    
    The ChunkManager is responsible for:
    1. Tracking sections requiring content
    2. Managing processing state between chunks
    3. Prioritizing sections based on importance
    4. Handling content distribution across chunks
    5. Tracking token usage and ensuring constraints are met
    
    This class serves as the core component for chunk-based generation, ensuring that
    large documents can be processed in manageable pieces while maintaining coherence
    and proper structure.
    """
    
    def __init__(self, 
                max_chunk_tokens: int = 2000, 
                overlap_tokens: int = 200,
                token_estimator: Optional[Callable[[str], int]] = None):
        """
        Initialize the chunk manager with configuration parameters.
        
        Args:
            max_chunk_tokens (int): Maximum tokens per chunk
            overlap_tokens (int): Number of tokens to overlap between chunks
            token_estimator (Callable[[str], int], optional): Function to estimate token count of text
        
        Attributes:
            document_structure (dict): Structure of the document being processed
            sections (list): List of all document sections with metadata
            section_queue (list): Priority queue of sections to be processed
            processed_chunks (set): Set of processed chunk IDs
            section_status (dict): Status tracking for all sections
            context_store (dict): Storage for context between chunks
        """
        self.max_chunk_tokens = max_chunk_tokens
        self.overlap_tokens = overlap_tokens
        self.token_estimator = token_estimator or self._default_token_estimator
        
        # Document structure and sections
        self.document_structure = None
        self.sections = []
        self.section_queue = []
        
        # Processing tracking
        self.chunks = []
        self.processed_chunks = set()
        self.section_status = {}
        self.current_chunk_id = 0
        
        # Context tracking
        self.context_store = {
            "global_context": {},
            "section_contexts": {},
            "entity_tracker": {},
            "chunk_transitions": {}
        }
        
        # Performance metrics
        self.start_time = None
        self.processing_times = {}
        
        logger.info(f"ChunkManager initialized with max_chunk_tokens={max_chunk_tokens}, "
                   f"overlap_tokens={overlap_tokens}")

    def _default_token_estimator(self, text: str) -> int:
        """
        Default method to estimate token count.
        
        Args:
            text (str): Text to estimate token count for
            
        Returns:
            int: Estimated token count (roughly 1 token per 4 characters)
        """
        return len(text) // 4

    def load_document_template(self, template: Dict[str, Any]) -> None:
        """
        Load document template for processing.
        
        Args:
            template (Dict[str, Any]): Document template containing structure and metadata
            
        Raises:
            ValueError: If template is invalid or missing required fields
        """
        try:
            # Validate template
            if not isinstance(template, dict):
                raise ValueError("Template must be a dictionary")
            
            if "structure" not in template:
                raise ValueError("Template must contain a 'structure' field")
                
            self.document_structure = template
            
            # Extract sections from structure
            self.sections = self._extract_sections_from_structure(template["structure"])
            
            # Initialize section statuses
            self.section_status = {
                section["id"]: {
                    "status": SectionStatus.PENDING,
                    "attempts": 0,
                    "token_count": 0,
                    "last_updated": None
                } for section in self.sections
            }
            
            # Build initial priority queue
            self._rebuild_priority_queue()
            
            # Initialize global context
            self.context_store["global_context"] = {
                "title": template.get("title", ""),
                "topic": template.get("topic", ""),
                "objective": template.get("objective", ""),
                "target_audience": template.get("target_audience", ""),
                "key_entities": template.get("key_entities", {})
            }
            
            logger.info(f"Document template loaded: {template.get('title', 'Untitled')}")
            logger.info(f"Found {len(self.sections)} sections in document structure")
            
        except Exception as e:
            logger.error(f"Error loading document template: {str(e)}")
            raise
    
    def _extract_sections_from_structure(self, structure: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract flat list of sections from nested document structure.
        
        Args:
            structure (Dict[str, Any]): Nested document structure
            
        Returns:
            List[Dict[str, Any]]: Flat list of section objects with metadata
        """
        sections = []
        self._process_structure_node(structure, sections, level=1, parent_id=None)
        return sections
    
    def _process_structure_node(self, node: Dict[str, Any], sections: List[Dict[str, Any]], 
                               level: int, parent_id: Optional[str]) -> None:
        """
        Recursively process structure nodes to extract sections.
        
        Args:
            node (Dict[str, Any]): Structure node to process
            sections (List[Dict[str, Any]]): List to append sections to
            level (int): Current nesting level
            parent_id (Optional[str]): ID of parent section
        """
        for section in node.get("sections", []):
            section_id = section.get("id", f"section_{len(sections)}")
            
            # Create section object with metadata
            section_obj = {
                "id": section_id,
                "title": section.get("title", "Untitled Section"),
                "level": level,
                "parent_id": parent_id,
                "word_count": section.get("word_count", 0),
                "token_estimate": section.get("token_estimate", 0),
                "priority": SectionPriority(section.get("priority", SectionPriority.MEDIUM.value)),
                "dependencies": section.get("dependencies", []),
                "required": section.get("required", True),
                "objective": section.get("objective", ""),
                "key_points": section.get("key_points", [])
            }
            
            sections.append(section_obj)
            
            # Process subsections recursively
            if "subsections" in section:
                self._process_structure_node(
                    {"sections": section["subsections"]}, 
                    sections, 
                    level + 1, 
                    section_id
                )
    
    def _rebuild_priority_queue(self) -> None:
        """
        Rebuild the priority queue of sections based on current status and priorities.
        
        This method considers section dependencies, ensuring that prerequisite sections
        are processed first.
        """
        # Clear current queue
        self.section_queue = []
        
        # Add all pending and deferred sections to queue
        for section in self.sections:
            section_id = section["id"]
            status_info = self.section_status.get(section_id, {})
            status = status_info.get("status", SectionStatus.PENDING)
            
            if status in (SectionStatus.PENDING, SectionStatus.DEFERRED):
                # Check if dependencies are satisfied
                dependencies_met = True
                for dep_id in section.get("dependencies", []):
                    dep_status = self.section_status.get(dep_id, {}).get("status")
                    if dep_status != SectionStatus.COMPLETED:
                        dependencies_met = False
                        break
                
                if dependencies_met:
                    # Priority tuple: (priority value, attempts, section level, id for stability)
                    priority_tuple = (
                        section["priority"].value,
                        status_info.get("attempts", 0),
                        section["level"],
                        section_id
                    )
                    heapq.heappush(self.section_queue, (priority_tuple, section_id))
        
        logger.debug(f"Priority queue rebuilt with {len(self.section_queue)} sections")
    
    def set_section_priority(self, section_id: str, priority: SectionPriority) -> bool:
        """
        Set the priority of a specific section.
        
        Args:
            section_id (str): ID of the section to update
            priority (SectionPriority): New priority level
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ValueError: If section_id is invalid
        """
        # Find section in sections list
        for i, section in enumerate(self.sections):
            if section["id"] == section_id:
                # Update priority
                self.sections[i]["priority"] = priority
                logger.info(f"Updated priority for section {section_id} to {priority.name}")
                
                # Rebuild priority queue
                self._rebuild_priority_queue()
                return True
        
        logger.warning(f"Section {section_id} not found when setting priority")
        raise ValueError(f"Invalid section_id: {section_id}")
    
    def get_next_chunk(self) -> Optional[Dict[str, Any]]:
        """
        Get the next chunk for processing based on priority queue.
        
        This method creates a chunk containing one or more sections based on token
        constraints and section dependencies.
        
        Returns:
            Optional[Dict[str, Any]]: Next chunk to process or None if no more chunks needed
        """
        if not self.section_queue:
            # Check if there are sections in DEFERRED status and rebuild queue if needed
            has_deferred = any(info.get("status") == SectionStatus.DEFERRED 
                              for info in self.section_status.values())
            if has_deferred:
                self._rebuild_priority_queue()
                if not self.section_queue:
                    return None
            else:
                return None
        
        # Get the next chunk ID
        chunk_id = f"chunk_{self.current_chunk_id}"
        self.current_chunk_id += 1
        
        # Initialize chunk
        chunk = {
            "chunk_id": chunk_id,
            "sections": [],
            "token_estimate": 0,
            "previous_chunk": self._get_latest_chunk_id(),
            "next_chunk": None,
            "context_carryover": self._prepare_context_for_new_chunk()
        }
        
        # Fill chunk with sections up to max token limit
        remaining_tokens = self.max_chunk_tokens
        sections_added = []
        
        # Continue adding sections until we hit token limit or queue is empty
        while remaining_tokens > 0 and self.section_queue:
            # Get highest priority section
            _, section_id = heapq.heappop(self.section_queue)
            section = next((s for s in self.sections if s["id"] == section_id), None)
            
            if not section:
                logger.warning(f"Section {section_id} not found in sections list")
                continue
            
            # Estimate tokens needed for this section
            token_estimate = section.get("token_estimate", 0)
            if token_estimate == 0:
                # Use word count if available, otherwise estimate
                if section.get("word_count", 0) > 0:
                    token_estimate = section["word_count"] * 1.3  # ~1.3 tokens per word
                else:
                    token_estimate = 100 * (section["level"] + 1)  # Base estimate on heading level
            
            # Check if section would fit in current chunk
            if token_estimate <= remaining_tokens or not chunk["sections"]:
                # Section fits or it's the first section (we'll include at least one section)
                chunk["sections"].append(section)
                chunk["token_estimate"] += token_estimate
                remaining_tokens -= token_estimate
                sections_added.append(section_id)
                
                # Update section status
                self.section_status[section_id] = {
                    "status": SectionStatus.IN_PROGRESS,
                    "attempts": self.section_status[section_id].get("attempts", 0) + 1,
                    "last_updated": time.time()
                }
            else:
                # Section doesn't fit, put it back in queue for next chunk
                priority_tuple = (
                    section["priority"].value,
                    self.section_status[section_id].get("attempts", 0),
                    section["level"],
                    section_id
                )
                heapq.heappush(self.section_queue, (priority_tuple, section_id))
                break
        
        # If no sections were added, return None
        if not chunk["sections"]:
            logger.warning("No sections could be added to chunk, returning None")
            return None
        
        # Add chunk to list and return
        self.chunks.append(chunk)
        
        logger.info(f"Created chunk {chunk_id} with {len(chunk['sections'])} sections "
                   f"and estimated {chunk['token_estimate']} tokens")
        return chunk
    
    def _get_latest_chunk_id(self) -> Optional[str]:
        """
        Get the ID of the most recently created chunk.
        
        Returns:
            Optional[str]: ID of latest chunk or None if no chunks exist
        """
        if not self.chunks:
            return None
        return self.chunks[-1]["chunk_id"]
    
    def _prepare_context_for_new_chunk(self) -> Dict[str, Any]:
        """
        Prepare context information for a new chunk.
        
        Returns:
            Dict[str, Any]: Context information for the new chunk
        """
        # Get latest chunk context if available
        if not self.chunks:
            return {"global_context": self.context_store["global_context"].copy()}
        
        latest_chunk = self.chunks[-1]
        latest_chunk_id = latest_chunk["chunk_id"]
        
        # Check if latest chunk has been processed
        if latest_chunk_id in self.processed_chunks:
            # Use context from processed chunk
            return self.context_store["chunk_transitions"].get(latest_chunk_id, {})
        
        # Otherwise return basic context
        return {
            "global_context": self.context_store["global_context"].copy(),
            "previous_sections": [s["id"] for s in latest_chunk["sections"]]
        }
    
    def mark_chunk_processed(self, chunk_id: str, result: Dict[str, Any]) -> bool:
        """
        Mark a chunk as processed and store its results.
        
        Args:
            chunk_id (str): ID of the processed chunk
            result (Dict[str, Any]): Processing result including content and metadata
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ValueError: If chunk_id is invalid
        """
        # Find chunk in list
        chunk = next((c for c in self.chunks if c["chunk_id"] == chunk_id), None)
        if not chunk:
            logger.warning(f"Chunk {chunk_id} not found when marking as processed")
            raise ValueError(f"Invalid chunk_id: {chunk_id}")
        
        # Update section statuses
        for section in chunk["sections"]:
            section_id = section["id"]
            section_result = result.get("sections", {}).get(section_id, {})
            
            # Check if section was completed successfully
            if section_result.get("status", "") == "completed":
                self.section_status[section_id] = {
                    "status": SectionStatus.COMPLETED,
                    "token_count": section_result.get("token_count", 0),
                    "attempts": self.section_status[section_id].get("attempts", 0),
                    "last_updated": time.time()
                }
                
                # Store section context
                self.context_store["section_contexts"][section_id] = section_result.get("context", {})
            else:
                # Section was not completed
                self.section_status[section_id] = {
                    "status": SectionStatus.DEFERRED,
                    "attempts": self.section_status[section_id].get("attempts", 0),
                    "last_updated": time.time(),
                    "defer_reason": section_result.get("reason", "Unknown")
                }
        
        # Store chunk transition context
        self.context_store["chunk_transitions"][chunk_id] = result.get("context_carryover", {})
        
        # Update entity tracker
        if "entities" in result:
            for entity, info in result.get("entities", {}).items():
                if entity not in self.context_store["entity_tracker"]:
                    self.context_store["entity_tracker"][entity] = info
                else:
                    # Merge entity information
                    self.context_store["entity_tracker"][entity].update(info)
        
        # Mark chunk as processed
        self.processed_chunks.add(chunk_id)
        
        # Update next chunk reference
        for next_chunk in self.chunks:
            if next_chunk.get("previous_chunk") == chunk_id:
                next_chunk["context_carryover"] = result.get("context_carryover", {})
        
        # Rebuild priority queue to incorporate newly deferred sections
        self._rebuild_priority_queue()
        
        logger.info(f"Marked chunk {chunk_id} as processed with " 
                   f"{len(result.get('sections', {}))} sections")
        return True
    
    def get_section_status(self, section_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get status information for a specific section or all sections.
        
        Args:
            section_id (Optional[str]): ID of section to get status for, or None for all sections
            
        Returns:
            Dict[str, Any]: Status information for the section(s)
            
        Raises:
            ValueError: If section_id is invalid
        """
        if section_id is not None:
            if section_id not in self.section_status:
                logger.warning(f"Section {section_id} not found when getting status")
                raise ValueError(f"Invalid section_id: {section_id}")
            
            # Get section details
            section = next((s for s in self.sections if s["id"] == section_id), {})
            
            # Return status with section metadata
            return {
                "id": section_id,
                "title": section.get("title", ""),
                "level": section.get("level", 0),
                "priority": section.get("priority", SectionPriority.MEDIUM).name,
                **self.section_status[section_id]
            }
        
        # Return status for all sections
        return {
            section_id: {
                "id": section_id,
                "title": next((s["title"] for s in self.sections if s["id"] == section_id), ""),
                "level": next((s["level"] for s in self.sections if s["id"] == section_id), 0),
                "priority": next((s["priority"] for s in self.sections if s["id"] == section_id), 
                                SectionPriority.MEDIUM).name,
                **status_info
            }
            for section_id, status_info in self.section_status.items()
        }
    
    def get_progress(self) -> Dict[str, Any]:
        """
        Get comprehensive progress statistics for document generation.
        
        Returns:
            Dict[str, Any]: Progress statistics
        """
        if not self.sections:
            return {"error": "No document structure loaded"}
        
        # Count sections by status
        status_counts = {status: 0 for status in SectionStatus}
        for section_info in self.section_status.values():
            status = section_info.get("status", SectionStatus.PENDING)
            if isinstance(status, str):
                try:
                    status = SectionStatus(status)
                except ValueError:
                    status = SectionStatus.PENDING
            status_counts[status] += 1
        
        # Convert Enum keys to strings for JSON serialization
        status_counts = {status.name: count for status, count in status_counts.items()}
        
        # Calculate token statistics
        total_tokens_processed = sum(
            info.get("token_count", 0) 
            for info in self.section_status.values() 
            if info.get("status") == SectionStatus.COMPLETED
        )
        
        # Calculate time statistics
        current_time = time.time()
        elapsed_time = 0
        if self.start_time:
            elapsed_time = current_time - self.start_time
        
        # Calculate progress percentage
        total_sections = len(self.sections)
        completed_sections = status_counts.get("COMPLETED", 0)
        progress_percentage = (completed_sections / total_sections * 100) if total_sections > 0 else 0
        
        return {
            "total_sections": total_sections,
            "section_status_counts": status_counts,
            "progress_percentage": progress_percentage,
            "total_chunks": len(self.chunks),
            "processed_chunks": len(self.processed_chunks),
            "remaining_chunks": len(self.chunks) - len(self.processed_chunks),
            "total_tokens_processed": total_tokens_processed,
            "elapsed_time_seconds": elapsed_time,
            "sections_per_minute": (completed_sections / (elapsed_time / 60)) if elapsed_time > 0 else 0,
            "tokens_per_minute": (total_tokens_processed / (elapsed_time / 60)) if elapsed_time > 0 else 0,
            "estimated_completion_time": self._estimate_completion_time(
                total_sections, completed_sections, elapsed_time
            )
        }
    
    def _estimate_completion_time(self, total: int, completed: int, elapsed_time: float) -> Optional[float]:
        """
        Estimate completion time based on current progress.
        
        Args:
            total (int): Total number of sections
            completed (int): Number of completed sections
            elapsed_time (float): Elapsed time in seconds
            
        Returns:
            Optional[float]: Estimated seconds remaining or None if unable to estimate
        """
        if completed == 0 or elapsed_time == 0:
            return None
        
        rate = completed / elapsed_time  # sections per second
        remaining = total - completed
        return remaining / rate if rate > 0 else None
    
    def get_required_sections(self) -> List[Dict[str, Any]]:
        """
        Get list of required sections that have not been completed.
        
        Returns:
            List[Dict[str, Any]]: List of required sections
        """
        required_sections = []
        
        for section in self.sections:
            section_id = section["id"]
            status_info = self.section_status.get(section_id, {})
            status = status_info.get("status", SectionStatus.PENDING)
            
            if (section.get("required", True) and 
                status not in (SectionStatus.COMPLETED, SectionStatus.IN_PROGRESS)):
                required_sections.append({
                    "id": section_id,
                    "title": section.get("title", ""),
                    "level": section.get("level", 0),
                    "priority": section.get("priority", SectionPriority.MEDIUM).name,
                    "status": status.name if isinstance(status, SectionStatus) else status,
                    "attempts": status_info.get("attempts", 0)
                })
        
        return required_sections
    
    def reset_section(self, section_id: str) -> bool:
        """
        Reset a section to pending status.
        
        Args:
            section_id (str): ID of the section to reset
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ValueError: If section_id is invalid
        """
        if section_id not in self.section_status:
            logger.warning(f"Section {section_id} not found when resetting")
            raise ValueError(f"Invalid section_id: {section_id}")
        
        # Reset section status
        self.section_status[section_id] = {
            "status": SectionStatus.PENDING,
            "attempts": 0,
            "token_count": 0,
            "last_updated": time.time()
        }
        
        # Remove section from section contexts
        if section_id in self.context_store["section_contexts"]:
            del self.context_store["section_contexts"][section_id]
        
        # Rebuild priority queue
        self._rebuild_priority_queue()
        
        logger.info(f"Reset section {section_id} to pending status")
        return True
    
    def get_section_dependencies(self, section_id: str) -> Dict[str, Any]:
        """
        Get dependency information for a specific section.
        
        Args:
            section_id (str): ID of the section
            
        Returns:
            Dict[str, Any]: Dependency information
            
        Raises:
            ValueError: If section_id is invalid
        """
        section = next((s for s in self.sections if s["id"] == section_id), None)
        if not section:
            logger.warning(f"Section {section_id} not found when getting dependencies")
            raise ValueError(f"Invalid section_id: {section_id}")
        
        # Get direct dependencies
        direct_deps = section.get("dependencies", [])
        
        # Get status of dependencies
        dependency_status = {}
        for dep_id in direct_deps:
            dep_section = next((s for s in self.sections if s["id"] == dep_id), None)
            status_info = self.section_status.get(dep_id, {})
            
            dependency_status[dep_id] = {
                "title": dep_section.get("title", "") if dep_section else "Unknown",
                "status": status_info.get("status", SectionStatus.PENDING),
                "completed": status_info.get("status") == SectionStatus.COMPLETED
            }
        
        # Get sections that depend on this section
        dependent_sections = []
        for s in self.sections:
            if section_id in s.get("dependencies", []):
                dependent_sections.append({
                    "id": s["id"],
                    "title": s.get("title", "")
                })
        
        return {
            "direct_dependencies": dependency_status,
            "dependent_sections": dependent_sections,
            "all_dependencies_met": all(
                dep.get("completed", False) for dep in dependency_status.values()
            )
        }
    
    def export_state(self) -> Dict[str, Any]:
        """
        Export the current state of the ChunkManager for persistence.
        
        Returns:
            Dict[str, Any]: Serializable state object
        """
        # Convert SectionStatus Enum values to strings
        section_status_serializable = {}
        for section_id, status_info in self.section_status.items():
            section_status_serializable[section_id] = status_info.copy()
            if "status" in section_status_serializable[section_id]:
                status = section_status_serializable[section_id]["status"]
                if isinstance(status, SectionStatus):
                    section_status_serializable[section_id]["status"] = status.value
        
        # Create serializable state
        state = {
            "document_structure": self.document_structure,
            "sections": self.sections,
            "section_status": section_status_serializable,
            "chunks": self.chunks,
            "processed_chunks": list(self.processed_chunks),
            "current_chunk_id": self.current_chunk_id,
            "context_store": self.context_store,
            "config": {
                "max_chunk_tokens": self.max_chunk_tokens,
                "overlap_tokens": self.overlap_tokens
            }
        }
        
        return state
    
    def load_state(self, state: Dict[str, Any]) -> bool:
        """
        Load a previously exported state.
        
        Args:
            state (Dict[str, Any]): Previously exported state
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ValueError: If state is invalid
        """
        try:
            # Validate state
            required_keys = ["document_structure", "sections", "section_status", 
                            "chunks", "processed_chunks", "context_store"]
            for key in required_keys:
                if key not in state:
                    raise ValueError(f"Invalid state: missing required key '{key}'")
            
            # Load configuration
            if "config" in state:
                self.max_chunk_tokens = state["config"].get("max_chunk_tokens", self.max_chunk_tokens)
                self.overlap_tokens = state["config"].get("overlap_tokens", self.overlap_tokens)
            
            # Load document structure and sections
            self.document_structure = state["document_structure"]
            self.sections = state["sections"]
            
            # Convert string status values back to Enum
            section_status = {}
            for section_id, status_info in state["section_status"].items():
                section_status[section_id] = status_info.copy()
                if "status" in status_info:
                    try:
                        section_status[section_id]["status"] = SectionStatus(status_info["status"])
                    except ValueError:
                        section_status[section_id]["status"] = SectionStatus.PENDING
            
            self.section_status = section_status
            
            # Load chunks and processing state
            self.chunks = state["chunks"]
            self.processed_chunks = set(state["processed_chunks"])
            self.current_chunk_id = state.get("current_chunk_id", len(self.chunks))
            
            # Load context store
            self.context_store = state["context_store"]
            
            # Rebuild priority queue
            self._rebuild_priority_queue()
            
            logger.info("Successfully loaded ChunkManager state")
            return True
            
        except Exception as e:
            logger.error(f"Error loading state: {str(e)}")
            raise
    
    def save_state_to_file(self, filepath: str) -> bool:
        """
        Save the current state to a JSON file.
        
        Args:
            filepath (str): Path to save the state file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            state = self.export_state()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2)
                
            logger.info(f"Saved ChunkManager state to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving state to file: {str(e)}")
            return False
    
    def load_state_from_file(self, filepath: str) -> bool:
        """
        Load state from a JSON file.
        
        Args:
            filepath (str): Path to the state file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                state = json.load(f)
                
            result = self.load_state(state)
            logger.info(f"Loaded ChunkManager state from {filepath}")
            return result
            
        except Exception as e:
            logger.error(f"Error loading state from file: {str(e)}")
            return False
    
    def start_processing(self) -> None:
        """
        Start or resume processing and initialize timing.
        """
        if not self.start_time:
            self.start_time = time.time()
        logger.info("Started document processing")
    
    def is_complete(self) -> bool:
        """
        Check if document processing is complete.
        
        Returns:
            bool: True if all required sections are completed
        """
        for section in self.sections:
            if section.get("required", True):
                section_id = section["id"]
                status = self.section_status.get(section_id, {}).get("status")
                if status != SectionStatus.COMPLETED:
                    return False
        return True


# Example usage
if __name__ == "__main__":
    # Create ChunkManager
    manager = ChunkManager(max_chunk_tokens=2500, overlap_tokens=250)
    
    # Sample document template
    template = {
        "title": "Sample Research Paper",
        "topic": "AI-Assisted Document Generation",
        "objective": "Explore the capabilities of chunk-based document generation",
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
                    "id": "methodology",
                    "title": "Methodology",
                    "priority": 2,
                    "required": True,
                    "dependencies": ["introduction"],
                    "token_estimate": 1200,
                    "subsections": [
                        {"id": "approach", "title": "Approach", "priority": 2},
                        {"id": "tools", "title": "Tools and Techniques", "priority": 3}
                    ]
                },
                {
                    "id": "results",
                    "title": "Results",
                    "priority": 2,
                    "required": True,
                    "dependencies": ["methodology"],
                    "token_estimate": 1500
                },
                {
                    "id": "conclusion",
                    "title": "Conclusion",
                    "priority": 1,
                    "required": True,
                    "dependencies": ["results"],
                    "token_estimate": 600
                }
            ]
        }
    }
    
    # Load template
    manager.load_document_template(template)
    
    # Start processing
    manager.start_processing()
    
    # Process chunks
    while True:
        # Get next chunk
        chunk = manager.get_next_chunk()
        if not chunk:
            break
            
        print(f"Processing chunk {chunk['chunk_id']} with sections: {[s['title'] for s in chunk['sections']]}")
        
        # Simulate processing
        result = {
            "sections": {
                section["id"]: {
                    "status": "completed",
                    "token_count": section.get("token_estimate", 500),
                    "context": {"key_points": ["Sample point 1", "Sample point 2"]}
                } for section in chunk["sections"]
            },
            "context_carryover": {
                "last_paragraphs": "This is the end of the current chunk...",
                "entities": {"AI": {"type": "technology", "mentions": 5}}
            }
        }
        
        # Mark chunk as processed
        manager.mark_chunk_processed(chunk["chunk_id"], result)
        
        # Print progress
        progress = manager.get_progress()
        print(f"Progress: {progress['progress_percentage']:.2f}%")
    
    # Check if complete
    if manager.is_complete():
        print("Document processing complete!")
    else:
        print("Document processing incomplete. Missing sections:")
        for section in manager.get_required_sections():
            print(f"- {section['title']}")