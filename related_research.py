"""
Related Research Module

This module integrates the Related Research System into the content generation pipeline.
It provides functionality for discovering, retrieving, evaluating, and integrating
related research into generated content.
"""

import logging
import os
from typing import Dict, List, Any, Optional
from pathlib import Path

from core import (
    Module, registry, ReflectionOutput,
    ensure_directory, sanitize_filename
)
from config import config_manager
from citation_system import CitationService
from related_research_system import (
    RelatedResearchService,
    ContextManager,
    TopicMap,
    ResearchData,
    IntegrationPlan,
    CrossDisciplineConnection
)

logger = logging.getLogger(__name__)

class RelatedResearchModule(Module):
    """Module for integrating related research into generated content."""
    
    def __init__(self):
        super().__init__("related_research")
        self.context_manager = ContextManager()
        self.citation_service = CitationService()
        self.service = RelatedResearchService(citation_service=self.citation_service)
        self.service.initialize(self.context_manager)
        
    def validate_input(self, input_data: Any) -> bool:
        """
        Validate that input data contains the necessary information.
        
        Args:
            input_data: Input data to validate, should be a dictionary with:
                - document_content: The document content to enhance
                - primary_topic: The primary research topic
                - document_structure: The document structure
        
        Returns:
            bool: True if input is valid, False otherwise
        """
        if not isinstance(input_data, dict):
            logger.error("Input data must be a dictionary")
            return False
            
        required_keys = ["document_content", "primary_topic"]
        for key in required_keys:
            if key not in input_data:
                logger.error(f"Missing required key in input data: {key}")
                return False
                
        if not isinstance(input_data["document_content"], str) or not input_data["document_content"].strip():
            logger.error("Document content must be a non-empty string")
            return False
            
        if not isinstance(input_data["primary_topic"], str) or not input_data["primary_topic"].strip():
            logger.error("Primary topic must be a non-empty string")
            return False
            
        return True
        
    def process(self, input_data: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """
        Process the input data to integrate related research.
        
        Args:
            input_data: Dictionary containing:
                - document_content: The document content to enhance
                - primary_topic: The primary research topic
                - document_structure: The document structure (optional)
            **kwargs: Additional parameters:
                - max_output_tokens: Maximum output tokens
                - depth: Depth of related topic exploration (default: 2)
                - breadth: Number of related topics per layer (default: 3)
                - max_sources_per_topic: Maximum sources per topic (default: 3)
                - relevance_threshold: Minimum relevance score threshold (default: 0.7)
        
        Returns:
            Dictionary containing:
                - enhanced_content: Document with integrated research
                - citations: Citation data
                - topic_map: Map of related topics
                - research_data: Research data
                - integration_plan: Integration plan
                - recommendations: Research recommendations
                - cross_discipline_connections: Cross-discipline connections
                - original_query: Original query
        """
        # Extract parameters
        document_content = input_data["document_content"]
        primary_topic = input_data["primary_topic"]
        document_structure = input_data.get("document_structure", self._extract_document_structure(document_content))
        
        # Extract optional parameters
        depth = kwargs.get("depth", 2)
        breadth = kwargs.get("breadth", 3)
        max_sources_per_topic = kwargs.get("max_sources_per_topic", 3)
        relevance_threshold = kwargs.get("relevance_threshold", 0.7)
        
        # Log the process
        logger.info(f"Processing related research for topic: '{primary_topic}'")
        
        # Create output directory
        output_dir = "output/related_research"
        ensure_directory(output_dir)
        filename = sanitize_filename(primary_topic)
        
        # Step 1: Identify related topics
        logger.info("Step 1: Identifying related topics...")
        topic_map = self.service.identify_related_topics(
            primary_topic, 
            depth=depth, 
            breadth=breadth
        )
        
        # Step 2: Retrieve related research
        logger.info("Step 2: Retrieving related research...")
        research_data = self.service.retrieve_related_research(
            topic_map, 
            max_sources_per_topic=max_sources_per_topic
        )
        
        # Step 3: Evaluate relevance
        logger.info("Step 3: Evaluating research relevance...")
        filtered_data = self.service.evaluate_relevance(
            research_data, 
            primary_topic, 
            threshold=relevance_threshold
        )
        
        # Step 4: Generate integration plan
        logger.info("Step 4: Generating integration plan...")
        integration_plan = self.service.generate_integration_plan(
            document_structure, 
            filtered_data
        )
        
        # Step 5: Integrate related research
        logger.info("Step 5: Integrating related research...")
        integration_result = self.service.integrate_related_research(
            document_content, 
            integration_plan
        )
        
        # Step 6: Generate research recommendations
        logger.info("Step 6: Generating research recommendations...")
        recommendations = self.service.generate_research_recommendations(
            integration_result["content"], 
            primary_topic
        )
        
        # Step 7: Identify cross-discipline connections
        logger.info("Step 7: Identifying cross-discipline connections...")
        connections = self.service.identify_cross_discipline_connections(topic_map)
        
        # Save enhanced content to file
        output_path = f"{output_dir}/{filename}_enhanced.md"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(integration_result["content"])
        
        logger.info(f"Enhanced content saved to: {output_path}")
        
        # Return the results
        return {
            "enhanced_content": integration_result["content"],
            "citations": integration_result["citations"],
            "topic_map": topic_map,
            "research_data": filtered_data,
            "integration_plan": integration_plan,
            "recommendations": recommendations,
            "cross_discipline_connections": connections,
            "original_query": primary_topic
        }
    
    def reflect(self, output_data: Dict[str, Any]) -> ReflectionOutput:
        """
        Reflect on the related research integration results.
        
        Args:
            output_data: Output data from the process method
            
        Returns:
            ReflectionOutput: Reflection on the output
        """
        # Extract data for reflection
        enhanced_content = output_data.get("enhanced_content", "")
        citations = output_data.get("citations", {})
        topic_map = output_data.get("topic_map")
        research_data = output_data.get("research_data")
        integration_plan = output_data.get("integration_plan")
        recommendations = output_data.get("recommendations", [])
        connections = output_data.get("cross_discipline_connections", [])
        
        # Calculate metrics
        total_topics = len(topic_map.related_topics) if topic_map else 0
        total_sources = len(research_data.primary) if research_data else 0
        for topic_data in research_data.related.values() if research_data else []:
            total_sources += len(topic_data.get("sources", []))
            
        total_citations = len(citations.get("citation_keys", {})) if citations else 0
        total_integrations = 0
        if integration_plan:
            for items in integration_plan.sections.values():
                total_integrations += len(items)
            total_integrations += len(integration_plan.overall)
            
        # Calculate score based on metrics
        score = min(
            (total_topics * 0.5) + 
            (total_sources * 0.3) + 
            (total_integrations * 0.2) + 
            (len(recommendations) * 0.1) + 
            (len(connections) * 0.1), 
            10
        )
        
        # Identify strengths
        strengths = [
            f"Identified {total_topics} related research topics",
            f"Retrieved {total_sources} relevant research sources",
            f"Integrated research at {total_integrations} points in the document",
            f"Generated {len(recommendations)} recommendations for further research",
            f"Identified {len(connections)} cross-discipline connections"
        ]
        
        # Identify weaknesses
        weaknesses = []
        if total_topics < 3:
            weaknesses.append("Limited number of related topics identified")
        if total_sources < 5:
            weaknesses.append("Limited number of research sources retrieved")
        if total_integrations < 3:
            weaknesses.append("Limited integration of related research")
        if len(recommendations) < 2:
            weaknesses.append("Few recommendations for further research")
        if len(connections) < 2:
            weaknesses.append("Few cross-discipline connections identified")
            
        if not weaknesses:
            weaknesses.append("No significant weaknesses identified")
            
        # Identify issues
        issues = []
        if total_topics == 0:
            issues.append({
                "type": "no_related_topics",
                "detail": "No related topics were identified",
                "impact": "Content lacks breadth and context",
                "line_ref": "topic_map",
                "severity": "high"
            })
            
        if total_sources == 0:
            issues.append({
                "type": "no_research_sources",
                "detail": "No research sources were retrieved",
                "impact": "Content lacks supporting evidence",
                "line_ref": "research_data",
                "severity": "high"
            })
            
        if total_integrations == 0:
            issues.append({
                "type": "no_integrations",
                "detail": "No research was integrated into the document",
                "impact": "Content lacks depth and credibility",
                "line_ref": "integration_plan",
                "severity": "high"
            })
            
        # Suggested actions
        suggested_actions = []
        if total_topics < 3:
            suggested_actions.append({
                "module": "related_research",
                "action": "Increase breadth parameter to discover more related topics",
                "priority": "medium"
            })
            
        if total_sources < 5:
            suggested_actions.append({
                "module": "related_research",
                "action": "Increase max_sources_per_topic parameter to retrieve more sources",
                "priority": "medium"
            })
            
        if total_integrations < 3:
            suggested_actions.append({
                "module": "related_research",
                "action": "Review document structure to identify more integration points",
                "priority": "high"
            })
            
        # Determine if rerun is needed
        rerun = any(issue.get("severity") == "high" for issue in issues)
        
        return ReflectionOutput(
            score=score,
            strengths=strengths,
            weaknesses=weaknesses,
            issues=issues,
            suggested_actions=suggested_actions,
            confidence=0.8 if not issues else 0.5,
            rerun=rerun
        )
        
    def _extract_document_structure(self, document_content: str) -> Dict[str, Any]:
        """
        Extract document structure from content if not provided.
        
        Args:
            document_content: Document content
            
        Returns:
            Dict: Document structure
        """
        # Simple extraction of sections based on markdown headings
        lines = document_content.split('\n')
        sections = []
        current_section = None
        
        for line in lines:
            if line.startswith('# '):
                # Level 1 heading
                title = line[2:].strip()
                if title.lower() not in ['introduction', 'conclusion']:
                    sections.append({"title": title, "content": ""})
                    current_section = title
            elif line.startswith('## '):
                # Level 2 heading
                title = line[3:].strip()
                sections.append({"title": title, "content": ""})
                current_section = title
                
        # If no sections found, create default structure
        if not sections:
            sections = [
                {"title": "Introduction", "content": ""},
                {"title": "Background", "content": ""},
                {"title": "Methodology", "content": ""},
                {"title": "Results", "content": ""},
                {"title": "Discussion", "content": ""},
                {"title": "Conclusion", "content": ""}
            ]
            
        return {
            "title": "Document",
            "sections": sections
        }

# Register module instance
registry.register(RelatedResearchModule())