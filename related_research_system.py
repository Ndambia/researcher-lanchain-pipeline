
"""
Related Research Integration System

This module implements a comprehensive system for discovering, evaluating, and integrating
related research into generated content. It provides capabilities for:
1. Identifying related research topics
2. Retrieving relevant research from various sources
3. Evaluating research relevance to the primary topic
4. Integrating related research at appropriate points in the document
5. Generating citations for integrated research
6. Identifying cross-discipline connections and research gaps

The system integrates with the Pipeline, ContextManager, and Citation System.
"""

import re
import random
import uuid
from typing import Any, Dict, List, Optional, Set, Tuple, Union
from dataclasses import dataclass, field
from datetime import datetime
from abc import ABC, abstractmethod

# Import core components
from core import Module, registry
from citation_system import CitationService, Author, Source as CitationSource, SourceType

# Base Service class definition
class Service(ABC):
    """Base interface for all services."""
    
    def __init__(self, service_id: str = None, name: str = None, description: str = None):
        """
        Initialize the service.
        
        Args:
            service_id: Optional service ID
            name: Optional service name
            description: Optional service description
        """
        self.service_id = service_id or str(uuid.uuid4())
        self.name = name or self.__class__.__name__
        self.description = description or f"{self.name} service"
        self.initialized = False
    
    def initialize(self, context_manager: 'ContextManager') -> bool:
        """
        Initialize the service with the context manager.
        
        Args:
            context_manager: ContextManager instance
            
        Returns:
            True if initialization successful
        """
        self.initialized = True
        return True

# -----------------------------------------------------------------------------
# Data Structures
# -----------------------------------------------------------------------------

@dataclass
class RelatedTopic:
    """Represents a topic related to the primary research topic."""
    topic: str
    relevance: float
    relationship: str
    subtopics: Dict[str, 'RelatedTopic'] = field(default_factory=dict)

@dataclass
class ResearchSource:
    """Represents a source of related research."""
    title: str
    authors: str
    year: int
    relevance: float
    key_finding: str
    abstract: str
    source_type: str
    citation_key: str
    methodology: Optional[str] = None
    journal: Optional[str] = None
    doi: Optional[str] = None
    url: Optional[str] = None
    publisher: Optional[str] = None
    volume: Optional[str] = None
    issue: Optional[str] = None
    pages: Optional[str] = None

@dataclass
class TopicMap:
    """Represents a hierarchical map of research topics."""
    primary: str
    key_concepts: List[str]
    related_topics: Dict[str, RelatedTopic]

@dataclass
class ResearchData:
    """Represents aggregated research data for a set of topics."""
    primary: List[ResearchSource]
    related: Dict[str, Dict[str, Any]]

@dataclass
class IntegrationPoint:
    """Represents a point in the document where related research can be integrated."""
    section: str
    position: int
    context: str
    integration_type: str
    suggested_topics: List[Dict[str, Any]]

@dataclass
class IntegrationPlan:
    """Represents a plan for integrating related research into a document."""
    sections: Dict[str, List[Dict[str, Any]]]
    overall: List[Dict[str, Any]]

@dataclass
class ResearchGap:
    """Represents an identified gap in the research."""
    topic: str
    related_to: str
    relevance: float
    description: str

@dataclass
class EmergingArea:
    """Represents an emerging research area."""
    topic: str
    recency: int
    relevance: float
    description: str

@dataclass
class CrossDisciplineConnection:
    """Represents a connection between different research disciplines."""
    source_discipline: str
    target_discipline: str
    connection_type: str
    strength: float
    description: str

# -----------------------------------------------------------------------------
# Core Components
# -----------------------------------------------------------------------------

class TopicIdentifier:
    """Identifies topics related to the primary research topic."""
    
    def identify_topics(self, primary_topic: str, depth: int = 2, breadth: int = 3) -> TopicMap:
        """
        Identify topics related to the primary research topic.
        
        Args:
            primary_topic: Primary research topic
            depth: Depth of related topic exploration
            breadth: Number of related topics per layer
            
        Returns:
            TopicMap object with hierarchical map of related topics
        """
        # Extract key concepts from primary topic
        key_concepts = self._extract_key_concepts(primary_topic)
        
        # Build hierarchical topic map
        related_topics = {}
        
        # Generate first layer of related topics
        first_layer = self._generate_related_topics(primary_topic, key_concepts, breadth)
        
        # Add first layer to topic map
        for topic_data in first_layer:
            topic = topic_data["topic"]
            related_topics[topic] = RelatedTopic(
                topic=topic,
                relevance=topic_data["relevance"],
                relationship=topic_data["relationship"],
                subtopics={}
            )
            
        # Generate deeper layers if requested
        if depth > 1:
            for topic, topic_obj in related_topics.items():
                # Extract key concepts for this related topic
                topic_concepts = self._extract_key_concepts(topic)
                
                # Generate next layer of related topics
                next_layer = self._generate_related_topics(topic, topic_concepts, breadth)
                
                # Add to topic map
                for topic_data in next_layer:
                    subtopic = topic_data["topic"]
                    topic_obj.subtopics[subtopic] = RelatedTopic(
                        topic=subtopic,
                        relevance=topic_data["relevance"],
                        relationship=topic_data["relationship"]
                    )
                    
        return TopicMap(
            primary=primary_topic,
            key_concepts=key_concepts,
            related_topics=related_topics
        )
        
    def generate_recommendations(self, document_content: str, primary_topic: str) -> List[Dict[str, Any]]:
        """
        Generate recommendations for further research.
        
        Args:
            document_content: Document content
            primary_topic: Primary research topic
            
        Returns:
            List of recommendations for further research
        """
        # Extract key concepts from document
        document_concepts = self._extract_key_concepts_from_document(document_content)
        
        # Identify gaps and emerging areas
        gaps = self._identify_research_gaps(document_content, document_concepts)
        emerging = self._identify_emerging_areas(primary_topic, document_concepts)
        
        # Generate recommendations
        recommendations = []
        
        # Add gap-based recommendations
        for gap in gaps:
            recommendations.append({
                "type": "gap",
                "topic": gap.topic,
                "description": f"Further research is needed on {gap.topic} to address gaps in understanding {gap.related_to}.",
                "relevance": gap.relevance
            })
            
        # Add emerging area recommendations
        for area in emerging:
            recommendations.append({
                "type": "emerging",
                "topic": area.topic,
                "description": f"Emerging research in {area.topic} may provide new insights into {primary_topic}.",
                "relevance": area.relevance
            })
            
        # Sort by relevance
        recommendations.sort(key=lambda x: x["relevance"], reverse=True)
        
        return recommendations
        
    def identify_cross_discipline_connections(self, topic_map: TopicMap) -> List[CrossDisciplineConnection]:
        """
        Identify connections between different research disciplines.
        
        Args:
            topic_map: Hierarchical map of related topics
            
        Returns:
            List of cross-discipline connections
        """
        connections = []
        
        # This would use knowledge graphs and domain classification
        # For now, return mock data
        disciplines = [
            "Computer Science", "Biology", "Psychology", 
            "Medicine", "Physics", "Chemistry",
            "Economics", "Sociology", "Engineering"
        ]
        
        connection_types = [
            "methodology transfer", "conceptual parallel", 
            "complementary findings", "contradictory evidence",
            "tool application"
        ]
        
        # Generate some mock connections
        for i in range(min(len(topic_map.related_topics), 3)):
            source_discipline = random.choice(disciplines)
            remaining_disciplines = [d for d in disciplines if d != source_discipline]
            target_discipline = random.choice(remaining_disciplines)
            
            connections.append(CrossDisciplineConnection(
                source_discipline=source_discipline,
                target_discipline=target_discipline,
                connection_type=random.choice(connection_types),
                strength=round(random.uniform(0.6, 0.9), 2),
                description=f"Research in {source_discipline} on {list(topic_map.related_topics.keys())[i]} "
                            f"has potential applications in {target_discipline}."
            ))
            
        return connections
        
    def _extract_key_concepts(self, topic: str) -> List[str]:
        """
        Extract key concepts from a topic.
        
        Args:
            topic: Research topic
            
        Returns:
            List of key concepts
        """
        # This would use NLP techniques to extract key concepts
        # For now, we'll use a simple keyword extraction
        # In a real implementation, this would use more sophisticated NLP
        # Such as entity recognition, keyword extraction, or topic modeling
        words = [w.lower() for w in re.findall(r'\b[A-Za-z]{3,}\b', topic)]
        stopwords = ['the', 'and', 'that', 'with', 'for', 'from', 'this', 'are', 'is']
        return [w for w in words if w not in stopwords]
        
    def _extract_key_concepts_from_document(self, document_content: str) -> List[str]:
        """
        Extract key concepts from document content.
        
        Args:
            document_content: Document content
            
        Returns:
            List of key concepts
        """
        # This would use NLP techniques to extract key concepts
        # For now, extract simple keywords
        words = [w.lower() for w in re.findall(r'\b[A-Za-z]{3,}\b', document_content)]
        word_freq = {}
        for word in words:
            if word in word_freq:
                word_freq[word] += 1
            else:
                word_freq[word] = 1
                
        # Filter out common stopwords
        stopwords = ['the', 'and', 'that', 'with', 'for', 'from', 'this', 'are', 'is']
        for word in stopwords:
            if word in word_freq:
                del word_freq[word]
                
        # Get top keywords by frequency
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:10]]
        
    def _generate_related_topics(self, topic: str, key_concepts: List[str], count: int) -> List[Dict[str, Any]]:
        """
        Generate related topics based on a topic and its key concepts.
        
        Args:
            topic: Research topic
            key_concepts: Key concepts from the topic
            count: Number of related topics to generate
            
        Returns:
            List of related topic dictionaries
        """
        # This would use knowledge graphs, research databases, or LLM
        # For now, return mock data
        relationships = ["supports", "extends", "contrasts with", "applies to", "precedes"]
        
        related_topics = []
        for i in range(count):
            related_topics.append({
                "topic": f"Related topic {i+1} to {topic}",
                "relevance": round(0.9 - (i * 0.1), 2),
                "relationship": random.choice(relationships)
            })
            
        return related_topics
        
    def _identify_research_gaps(self, document_content: str, document_concepts: List[str]) -> List[ResearchGap]:
        """
        Identify gaps in the research based on document content.
        
        Args:
            document_content: Document content
            document_concepts: Key concepts from the document
            
        Returns:
            List of research gaps
        """
        # This would use NLP and knowledge base to identify gaps
        # For now, return mock data
        return [
            ResearchGap(
                topic="Gap topic 1",
                related_to="Key aspect of primary topic",
                relevance=0.85,
                description="Limited research exists on the relationship between..."
            ),
            ResearchGap(
                topic="Gap topic 2",
                related_to="Secondary aspect of research",
                relevance=0.75,
                description="Current methodologies fail to address..."
            )
        ]
        
    def _identify_emerging_areas(self, primary_topic: str, document_concepts: List[str]) -> List[EmergingArea]:
        """
        Identify emerging research areas related to the topic.
        
        Args:
            primary_topic: Primary research topic
            document_concepts: Key concepts from the document
            
        Returns:
            List of emerging research areas
        """
        # This would query recent publications and trends
        # For now, return mock data
        current_year = datetime.now().year
        return [
            EmergingArea(
                topic="Emerging area 1",
                recency=current_year,
                relevance=0.8,
                description="Recent developments in this area show promising results for..."
            ),
            EmergingArea(
                topic="Emerging area 2",
                recency=current_year - 1,
                relevance=0.7,
                description="New methodologies in this field are addressing previously unsolved challenges in..."
            )
        ]


class ResearchAggregator:
    """Aggregates research from various sources."""
    
    def __init__(self, research_providers: List[Any] = None):
        """
        Initialize research aggregator.
        
        Args:
            research_providers: List of research provider instances
        """
        # Default providers
        self.providers = research_providers or [
            AcademicDatabaseProvider(),
            JournalProvider(),
            ReportProvider()
        ]
        
    def retrieve_research(self, related_topics: TopicMap, max_sources_per_topic: int = 3) -> ResearchData:
        """
        Retrieve research for related topics.
        
        Args:
            related_topics: Map of related topics
            max_sources_per_topic: Maximum sources per topic
            
        Returns:
            ResearchData object with research organized by topic
        """
        # Process primary topic
        primary_sources = self._retrieve_for_topic(related_topics.primary, max_sources_per_topic)
        
        # Process related topics
        related_research = {}
        for topic, topic_data in related_topics.related_topics.items():
            topic_sources = self._retrieve_for_topic(topic, max_sources_per_topic)
            
            related_research[topic] = {
                "sources": topic_sources,
                "relevance": topic_data.relevance,
                "relationship": topic_data.relationship
            }
            
            # Process subtopics if present
            if topic_data.subtopics:
                subtopics_research = {}
                for subtopic, subtopic_data in topic_data.subtopics.items():
                    subtopic_sources = self._retrieve_for_topic(subtopic, max_sources_per_topic // 2)
                    
                    subtopics_research[subtopic] = {
                        "sources": subtopic_sources,
                        "relevance": subtopic_data.relevance,
                        "relationship": subtopic_data.relationship
                    }
                    
                related_research[topic]["subtopics"] = subtopics_research
                
        return ResearchData(
            primary=primary_sources,
            related=related_research
        )
        
    def _retrieve_for_topic(self, topic: str, max_sources: int) -> List[ResearchSource]:
        """
        Retrieve research sources for a specific topic.
        
        Args:
            topic: Research topic
            max_sources: Maximum number of sources to retrieve
            
        Returns:
            List of ResearchSource objects
        """
        all_sources = []
        
        # Query each provider
        for provider in self.providers:
            sources = provider.search(topic, max_sources)
            all_sources.extend(sources)
            
        # Sort by relevance and limit
        all_sources.sort(key=lambda x: x.relevance, reverse=True)
        return all_sources[:max_sources]
        
    def add_provider(self, provider: Any) -> None:
        """
        Add a research provider.
        
        Args:
            provider: Research provider instance
        """
        self.providers.append(provider)
        
    def remove_provider(self, provider_name: str) -> None:
        """
        Remove a research provider by name.
        
        Args:
            provider_name: Name of the provider to remove
        """
        self.providers = [p for p in self.providers if p.name != provider_name]


class RelevanceClassifier:
    """Classifies and filters research based on relevance."""
    
    def evaluate(self, research_data: ResearchData, primary_topic: str, threshold: float = 0.7) -> ResearchData:
        """
        Evaluate research relevance to primary topic.
        
        Args:
            research_data: Retrieved research data
            primary_topic: Primary research topic
            threshold: Minimum relevance score threshold
            
        Returns:
            Filtered and ranked research data
        """
        # Extract key concepts from primary topic
        primary_concepts = self._extract_key_concepts(primary_topic)
        
        # Evaluate primary topic sources
        filtered_primary = self._evaluate_sources(research_data.primary, primary_concepts, threshold)
        
        # Evaluate related topic sources
        filtered_related = {}
        for topic, topic_data in research_data.related.items():
            # Filter sources
            filtered_sources = self._evaluate_sources(topic_data["sources"], primary_concepts, threshold)
            
            if filtered_sources:
                # Recalculate overall relevance score
                avg_relevance = sum(s.relevance for s in filtered_sources) / len(filtered_sources)
                topic_relevance = (topic_data["relevance"] + avg_relevance) / 2
                
                # Create entry for filtered topic
                filtered_topic_data = {
                    "sources": filtered_sources,
                    "relevance": topic_relevance,
                    "relationship": topic_data["relationship"]
                }
                
                # Process subtopics if present
                if "subtopics" in topic_data and topic_data["subtopics"]:
                    filtered_subtopics = {}
                    
                    for subtopic, subtopic_data in topic_data["subtopics"].items():
                        # Filter subtopic sources with slightly lower threshold
                        filtered_subtopic_sources = self._evaluate_sources(
                            subtopic_data["sources"], 
                            primary_concepts, 
                            threshold * 0.9  # Lower threshold for subtopics
                        )
                        
                        if filtered_subtopic_sources:
                            # Recalculate subtopic relevance
                            avg_relevance = sum(s.relevance for s in filtered_subtopic_sources) / len(filtered_subtopic_sources)
                            subtopic_relevance = (subtopic_data["relevance"] + avg_relevance) / 2
                            
                            # Add to filtered subtopics
                            filtered_subtopics[subtopic] = {
                                "sources": filtered_subtopic_sources,
                                "relevance": subtopic_relevance,
                                "relationship": subtopic_data["relationship"]
                            }
                            
                    if filtered_subtopics:
                        filtered_topic_data["subtopics"] = filtered_subtopics
                        
                # Add topic to filtered related
                filtered_related[topic] = filtered_topic_data
                
        return ResearchData(
            primary=filtered_primary,
            related=filtered_related
        )
        
    def _evaluate_sources(self, sources: List[ResearchSource], primary_concepts: List[str], threshold: float) -> List[ResearchSource]:
        """
        Evaluate relevance of sources to primary concepts.
        
        Args:
            sources: List of research sources
            primary_concepts: Key concepts from primary topic
            threshold: Minimum relevance score threshold
            
        Returns:
            Filtered list of research sources
        """
        evaluated_sources = []
        
        for source in sources:
            # Calculate semantic similarity
            similarity = self._calculate_semantic_similarity(
                source.abstract, primary_concepts
            )
            
            # Combine with existing relevance score
            combined_relevance = (source.relevance + similarity) / 2
            
            # Keep if above threshold
            if combined_relevance >= threshold:
                # Create a new source with updated relevance
                updated_source = ResearchSource(
                    title=source.title,
                    authors=source.authors,
                    year=source.year,
                    relevance=combined_relevance,
                    key_finding=source.key_finding,
                    abstract=source.abstract,
                    source_type=source.source_type,
                    citation_key=source.citation_key,
                    methodology=source.methodology,
                    journal=source.journal,
                    doi=source.doi,
                    url=source.url,
                    publisher=source.publisher,
                    volume=source.volume,
                    issue=source.issue,
                    pages=source.pages
                )
                evaluated_sources.append(updated_source)
                
        return evaluated_sources
        
    def _extract_key_concepts(self, topic: str) -> List[str]:
        """
        Extract key concepts from a topic.
        
        Args:
            topic: Research topic
            
        Returns:
            List of key concepts
        """
        # This would use NLP techniques to extract key concepts
        # For now, we'll use a simple keyword extraction
        words = [w.lower() for w in re.findall(r'\b[A-Za-z]{3,}\b', topic)]
        stopwords = ['the', 'and', 'that', 'with', 'for', 'from', 'this', 'are', 'is']
        return [w for w in words if w not in stopwords]
        
    def _calculate_semantic_similarity(self, text: str, concepts: List[str]) -> float:
        """
        Calculate semantic similarity between text and concepts.
        
        Args:
            text: Text to compare
            concepts: List of concepts to compare against
            
        Returns:
            Similarity score between 0 and 1
        """
        # This would use embedding models to calculate similarity
        # For now, return a simple score based on concept overlap
        text_concepts = self._extract_key_concepts(text)
        
        # Count overlapping concepts
        overlap = set(text_concepts).intersection(set(concepts))
        
        if not concepts:
            return 0.5  # Default score if no concepts
            
        # Calculate Jaccard similarity with a minimum score
        similarity = len(overlap) / max(len(set(text_concepts).union(set(concepts))), 1)
        return max(0.5, similarity)  # Minimum score of 0.5 for now


class ResearchIntegrator:
    """Integrates related research into document content."""
    
    def generate_plan(self, document_structure: Dict[str, Any], research_data: ResearchData) -> IntegrationPlan:
        """
        Generate a plan for integrating related research.
        
        Args:
            document_structure: Document structure
            research_data: Relevant research data
            
        Returns:
            IntegrationPlan with research mapped to document sections
        """
        sections_plan = {}
        overall_plan = []
        
        # Map research to document sections
        for section in document_structure.get("sections", []):
            section_title = section["title"].lower()
            sections_plan[section_title] = []
            
            # Determine appropriate research based on section
            if "literature review" in section_title or "background" in section_title:
                # Add related research for context
                for topic, topic_data in research_data.related.items():
                    sections_plan[section_title].append({
                        "topic": topic,
                        "sources": topic_data["sources"][:2],  # Limit to top 2 sources
                        "integration_type": "background",
                        "integration_point": "section_start"
                    })
                    
            elif "methodology" in section_title or "approach" in section_title:
                # Add related methodologies
                for topic, topic_data in research_data.related.items():
                    if "methodology" in topic.lower() or "approach" in topic.lower():
                        sections_plan[section_title].append({
                            "topic": topic,
                            "sources": topic_data["sources"][:1],  # Limit to top source
                            "integration_type": "methodology_comparison",
                            "integration_point": "after_own_methodology"
                        })
                        
            elif "discussion" in section_title:
                # Add contrasting viewpoints
                for topic, topic_data in research_data.related.items():
                    if topic_data["relationship"] == "contrasts with":
                        sections_plan[section_title].append({
                            "topic": topic,
                            "sources": topic_data["sources"][:2],
                            "integration_type": "contrasting_view",
                            "integration_point": "within_discussion"
                        })
                        
            elif "conclusion" in section_title or "future work" in section_title:
                # Add emerging areas
                for topic, topic_data in research_data.related.items():
                    if "emerging" in topic.lower() or "future" in topic.lower():
                        sections_plan[section_title].append({
                            "topic": topic,
                            "sources": topic_data["sources"][:1],
                            "integration_type": "future_direction",
                            "integration_point": "section_end"
                        })
                        
        # Add overall integrations for high-relevance topics
        for topic, topic_data in research_data.related.items():
            if topic_data["relevance"] > 0.85:
                overall_plan.append({
                    "topic": topic,
                    "sources": topic_data["sources"][:1],
                    "integration_type": "contextual_reference",
                    "integration_points": ["introduction", "conclusion"]
                })
                
        return IntegrationPlan(
            sections=sections_plan,
            overall=overall_plan
        )
        
    def integrate(self, document_content: str, integration_plan: IntegrationPlan) -> str:
        """
        Integrate related research into document content.
        
        Args:
            document_content: Document content
            integration_plan: Integration plan
            
        Returns:
            Updated document with integrated research
        """
        # Extract sections from document
        sections = self._extract_document_sections(document_content)
        
        # Process each section
        for section_title, section_content in sections.items():
            # Check if section has integration plan
            if section_title.lower() in integration_plan.sections:
                plan_items = integration_plan.sections[section_title.lower()]
                
                # Apply integrations for this section
                for item in plan_items:
                    integration_text = self._generate_integration_text(item)
                    section_content = self._insert_at_position(
                        section_content, 
                        integration_text, 
                        item["integration_point"]
                    )
                    
                # Update section content
                sections[section_title] = section_content
                
        # Apply overall integrations
        for item in integration_plan.overall:
            integration_text = self._generate_integration_text(item, is_brief=True)
            
            for point in item["integration_points"]:
                if point in sections:
                    sections[point] = self._insert_at_position(
                        sections[point],
                        integration_text,
                        "section_end"
                    )
                    
        # Reassemble document
        updated_content = self._reassemble_document(sections)
        
        return updated_content
        
    def suggest_integration_points(self, document_content: str, research_data: ResearchData) -> List[IntegrationPoint]:
        """
        Suggest optimal points for integrating related research.
        
        Args:
            document_content: Document content
            research_data: Related research data
            
        Returns:
            List of suggested integration points
        """
        suggestions = []
        
        # Extract sections
        sections = self._extract_document_sections(document_content)
        
        # Analyze each section
        for section_title, section_content in sections.items():
            # Identify potential integration points
            points = self._identify_integration_points(section_title, section_content)
            
            # Match related research to integration points
            for point in points:
                matched_topics = self._match_research_to_point(
                    point, research_data
                )
                
                if matched_topics:
                    suggestions.append(IntegrationPoint(
                        section=section_title,
                        position=point["position"],
                        context=point["context"],
                        integration_type=point["type"],
                        suggested_topics=matched_topics
                    ))
                    
        return suggestions
        
    def _extract_document_sections(self, document_content: str) -> Dict[str, str]:
        """
        Extract sections from document content.
        
        Args:
            document_content: Document content
            
        Returns:
            Dictionary mapping section titles to content
        """
        sections = {}
        current_section = "Introduction"
        current_content = []
        
        lines = document_content.split("\n")
        
        for line in lines:
            # Check if line is a heading
            if re.match(r"^#+\s+", line):
                # Save current section
                if current_content:
                    sections[current_section] = "\n".join(current_content)
                    
                # Start new section
                current_section = re.sub(r"^#+\s+", "", line).strip()
                current_content = [line]
            else:
                current_content.append(line)
                
        # Save final section
        if current_content:
            sections[current_section] = "\n".join(current_content)
            
        return sections
        
    def _reassemble_document(self, sections: Dict[str, str]) -> str:
        """
        Reassemble document from sections.
        
        Args:
            sections: Dictionary mapping section titles to content
            
        Returns:
            Reassembled document content
        """
        return "\n\n".join(sections.values())
        
    def _generate_integration_text(self, integration_item: Dict[str, Any], is_brief: bool = False) -> str:
        """
        Generate text for integrating related research.
        
        Args:
            integration_item: Integration item data
            is_brief: Whether to generate brief integration text
            
        Returns:
            Generated integration text
        """
        topic = integration_item["topic"]
        sources = integration_item["sources"]
        integration_type = integration_item["integration_type"]
        
        if not sources:
            return ""
            
        if is_brief:
            # Generate brief integration
            source = sources[0]
            return f"Research by {source.authors} suggests that {topic} {self._get_relationship_phrase(integration_type)} the primary topic ({source.citation_key})."
        else:
            # Generate detailed integration
            if integration_type == "background":
                return self._generate_background_integration(topic, sources)
            elif integration_type == "methodology_comparison":
                return self._generate_methodology_integration(topic, sources)
            elif integration_type == "contrasting_view":
                return self._generate_contrasting_view_integration(topic, sources)
            elif integration_type == "future_direction":
                return self._generate_future_direction_integration(topic, sources)
            else:
                return self._generate_default_integration(topic, sources)
                
    def _generate_background_integration(self, topic: str, sources: List[ResearchSource]) -> str:
        """
        Generate background integration text.
        
        Args:
            topic: Research topic
            sources: List of research sources
            
        Returns:
            Generated integration text
        """
        source = sources[0]
        text = f"\n\nIn related research on {topic}, {source.authors} ({source.year}) found that \"{source.key_finding}\". "
        
        if len(sources) > 1:
            source2 = sources[1]
            text += f"Similarly, {source2.authors} ({source2.year}) demonstrated that \"{source2.key_finding}\". "
            
        text += f"These findings provide important context for understanding {topic} in relation to the primary focus of this research."
        
        return text
        
    def _generate_methodology_integration(self, topic: str, sources: List[ResearchSource]) -> str:
        """
        Generate methodology comparison integration text.
        
        Args:
            topic: Research topic
            sources: List of research sources
            
        Returns:
            Generated integration text
        """
        source = sources[0]
        return f"\n\nWhen considering methodological approaches, it is worth noting that {source.authors} ({source.year}) employed {source.methodology or 'a different methodology'} in their research on {topic}. Their approach {self._get_comparison_phrase()} the methodology used in this study, as both {self._get_similarity_phrase()}."
        
    def _generate_contrasting_view_integration(self, topic: str, sources: List[ResearchSource]) -> str:
        """
        Generate contrasting view integration text.
        
        Args:
            topic: Research topic
            sources: List of research sources
            
        Returns:
            Generated integration text
        """
        text = "\n\nIt is important to consider alternative perspectives on this topic. "
        
        for source in sources:
            text += f"{source.authors} ({source.year}) present a different viewpoint, arguing that \"{source.key_finding}\". "
            
        text += "This contrasting position highlights the complexity of the subject and warrants further investigation."
        
        return text
        
    def _generate_future_direction_integration(self, topic: str, sources: List[ResearchSource]) -> str:
        """
        Generate future direction integration text.
        
        Args:
            topic: Research topic
            sources: List of research sources
            
        Returns:
            Generated integration text
        """
        source = sources[0]
        return f"\n\nLooking toward future developments in this field, {source.authors} ({source.year}) suggest that {topic} represents a promising avenue for further research. They note that \"{source.key_finding}\", which could significantly extend the findings presented in this paper."
        
    def _generate_default_integration(self, topic: str, sources: List[ResearchSource]) -> str:
        """
        Generate default integration text.
        
        Args:
            topic: Research topic
            sources: List of research sources
            
        Returns:
            Generated integration text
        """
        source = sources[0]
        return f"\n\nResearch on {topic} by {source.authors} ({source.year}) provides additional insight, finding that \"{source.key_finding}\"."
        
    def _insert_at_position(self, section_content: str, integration_text: str, position_type: str) -> str:
        """
        Insert integration text at specified position in section.
        
        Args:
            section_content: Section content
            integration_text: Integration text to insert
            position_type: Type of position for insertion
            
        Returns:
            Updated section content
        """
        if position_type == "section_start":
            # Find first paragraph after heading
            lines = section_content.split("\n")
            heading_index = 0
            
            for i, line in enumerate(lines):
                if re.match(r"^#+\s+", line):
                    heading_index = i
                    break
                    
            # Insert after heading and any blank lines
            insertion_point = heading_index + 1
            while insertion_point < len(lines) and not lines[insertion_point].strip():
                insertion_point += 1
                
            lines.insert(insertion_point, integration_text)
            return "\n".join(lines)
            
        elif position_type == "section_end":
            # Append to end of section
            return section_content + integration_text
            
        elif position_type == "after_own_methodology":
            # Find paragraph describing methodology
            methodology_indicators = ["method", "approach", "procedure", "technique"]
            
            paragraphs = section_content.split("\n\n")
            for i, para in enumerate(paragraphs):
                if any(indicator in para.lower() for indicator in methodology_indicators):
                    # Insert after this paragraph
                    if i < len(paragraphs) - 1:
                        paragraphs.insert(i + 1, integration_text)
                        return "\n\n".join(paragraphs)
                        
            # If no specific methodology paragraph found, append to end
            return section_content + integration_text
            
        elif position_type == "within_discussion":
            # Insert in middle of discussion
            paragraphs = section_content.split("\n\n")
            
            if len(paragraphs) >= 3:
                # Insert after first third of paragraphs
                insertion_point = len(paragraphs) // 3
                paragraphs.insert(insertion_point, integration_text)
                return "\n\n".join(paragraphs)
            else:
                # If short discussion, append to end
                return section_content + integration_text
                
        else:
            # Default to appending
            return section_content + integration_text
            
    def _identify_integration_points(self, section_title: str, section_content: str) -> List[Dict[str, Any]]:
        """
        Identify potential integration points in a section.
        
        Args:
            section_title: Section title
            section_content: Section content
            
        Returns:
            List of potential integration points
        """
        points = []
        
        # Split into paragraphs
        paragraphs = section_content.split("\n\n")
        
        # Section-specific integration points
        section_lower = section_title.lower()
        
        if "introduction" in section_lower:
            # Add point after first paragraph
            if len(paragraphs) > 1:
                points.append({
                    "type": "context",
                    "position": 1,
                    "context": paragraphs[0][:100] + "..." if len(paragraphs[0]) > 100 else paragraphs[0]
                })
                
        elif "background" in section_lower or "literature" in section_lower:
            # Add points throughout the section
            for i in range(len(paragraphs)):
                if i % 2 == 1:  # Every other paragraph
                    points.append({
                        "type": "background",
                        "position": i,
                        "context": paragraphs[i][:100] + "..." if len(paragraphs[i]) > 100 else paragraphs[i]
                    })
                    
        elif "discussion" in section_lower:
            # Add points for contrasting views
            for i, para in enumerate(paragraphs):
                if "however" in para.lower() or "although" in para.lower() or "argue" in para.lower():
                    points.append({
                        "type": "contrasting_view",
                        "position": i,
                        "context": para[:100] + "..." if len(para) > 100 else para
                    })
                    
        elif "conclusion" in section_lower:
            # Add point for future directions
            points.append({
                "type": "future_direction",
                "position": len(paragraphs) - 1,
                "context": paragraphs[-1][:100] + "..." if paragraphs and len(paragraphs[-1]) > 100 else "End of conclusion"
            })
            
        return points
        
    def _match_research_to_point(self, integration_point: Dict[str, Any], research_data: ResearchData) -> List[Dict[str, Any]]:
        """
        Match related research to an integration point.
        
        Args:
            integration_point: Integration point data
            research_data: Research data
            
        Returns:
            List of matched topics
        """
        point_type = integration_point["type"]
        matched_topics = []
        
        for topic, topic_data in research_data.related.items():
            if point_type == "context" and topic_data["relevance"] > 0.8:
                matched_topics.append({
                    "topic": topic,
                    "sources": topic_data["sources"][:1],
                    "relevance": topic_data["relevance"]
                })
                
            elif point_type == "background":
                if "background" in topic.lower() or "history" in topic.lower():
                    matched_topics.append({
                        "topic": topic,
                        "sources": topic_data["sources"][:2],
                        "relevance": topic_data["relevance"]
                    })
                    
            elif point_type == "contrasting_view":
                if topic_data["relationship"] == "contrasts with":
                    matched_topics.append({
                        "topic": topic,
                        "sources": topic_data["sources"][:1],
                        "relevance": topic_data["relevance"]
                    })
                    
            elif point_type == "future_direction":
                if "future" in topic.lower() or "emerging" in topic.lower():
                    matched_topics.append({
                        "topic": topic,
                        "sources": topic_data["sources"][:1],
                        "relevance": topic_data["relevance"]
                    })
                    
        # Sort by relevance and limit
        matched_topics.sort(key=lambda x: x["relevance"], reverse=True)
        return matched_topics[:2]  # Return top 2 matches
        
    def _get_relationship_phrase(self, relationship_type: str) -> str:
        """
        Get a phrase describing the relationship to primary topic.
        
        Args:
            relationship_type: Type of relationship
            
        Returns:
            Relationship phrase
        """
        phrases = {
            "background": "provides important context for",
            "methodology_comparison": "offers methodological insights relevant to",
            "contrasting_view": "presents an alternative perspective on",
            "future_direction": "suggests future directions related to",
            "contextual_reference": "relates to"
        }
        return phrases.get(relationship_type, "relates to")
        
    def _get_comparison_phrase(self) -> str:
        """
        Get a phrase for methodology comparison.
        
        Returns:
            Comparison phrase
        """
        phrases = ["differs from", "complements", "extends", "parallels", "contrasts with"]
        return random.choice(phrases)
        
    def _get_similarity_phrase(self) -> str:
        """
        Get a phrase describing methodological similarity.
        
        Returns:
            Similarity phrase
        """
        phrases = [
            "address similar research questions",
            "employ comparable data collection techniques",
            "aim to control for similar variables",
            "follow comparable analytical frameworks",
            "share fundamental epistemological assumptions"
        ]
        return random.choice(phrases)


class CitationSynthesizer:
    """Manages citations for integrated related research."""
    
    def __init__(self, citation_service: CitationService = None):
        """
        Initialize citation synthesizer.
        
        Args:
            citation_service: Citation service instance
        """
        self.citation_service = citation_service
        
    def generate_citations(self, integrated_content: str, integration_plan: IntegrationPlan) -> Dict[str, Any]:
        """
        Generate citations for integrated research.
        
        Args:
            integrated_content: Document with integrated research
            integration_plan: Integration plan
            
        Returns:
            Citation data
        """
        citations = {
            "new_sources": [],
            "citation_keys": {},
            "citation_map": {}
        }
        
        # Extract sources from integration plan
        for section, integrations in integration_plan.sections.items():
            for integration in integrations:
                for source in integration["sources"]:
                    self._add_source_to_citations(source, citations, section)
                    
        # Add sources from overall integrations
        for integration in integration_plan.overall:
            for source in integration["sources"]:
                for point in integration["integration_points"]:
                    self._add_source_to_citations(source, citations, point)
                    
        # Generate citation keys if citation service is available
        if self.citation_service:
            for source in citations["new_sources"]:
                if not hasattr(source, "citation_key") or not source.citation_key:
                    source_data = self._convert_to_citation_source(source)
                    source_id = self.citation_service.register_source(source_data)
                    source.citation_key = source_id
                    citations["citation_keys"][source_id] = source
                    
        return citations
        
    def _add_source_to_citations(self, source: ResearchSource, citations: Dict[str, Any], section: str) -> None:
        """
        Add a source to the citations data structure.
        
        Args:
            source: Research source
            citations: Citations data structure
            section: Document section
        """
        # Check if source is already in new_sources
        if not any(s.title == source.title for s in citations["new_sources"]):
            citations["new_sources"].append(source)
            
        # Add to citation map
        if section not in citations["citation_map"]:
            citations["citation_map"][section] = []
            
        if not any(s.title == source.title for s in citations["citation_map"][section]):
            citations["citation_map"][section].append(source)
            
    def _convert_to_citation_source(self, source: ResearchSource) -> Dict[str, Any]:
        """
        Convert internal source format to citation service format.
        
        Args:
            source: Research source
            
        Returns:
            Citation source data dictionary
        """
        # Parse authors string into list of authors
        author_names = source.authors.split(", ")
        authors = []
        
        for author_name in author_names:
            parts = author_name.split()
            if len(parts) >= 2:
                # Assume last part is last name, rest is first name
                last_name = parts[-1]
                first_name = " ".join(parts[:-1])
                authors.append({"first_name": first_name, "last_name": last_name})
            else:
                # Handle single name
                authors.append({"first_name": "", "last_name": author_name})
        
        return {
            "title": source.title,
            "authors": authors,
            "year": source.year,
            "journal": source.journal or "",
            "doi": source.doi or "",
            "url": source.url or "",
            "publisher": source.publisher or "",
            "source_type": source.source_type or "article"
        }


# -----------------------------------------------------------------------------
# Research Provider Classes
# -----------------------------------------------------------------------------

class AcademicDatabaseProvider:
    """Provides research from academic databases."""
    
    def __init__(self):
        """Initialize academic database provider."""
        self.name = "academic_database"
        
    def search(self, topic: str, max_results: int = 3) -> List[ResearchSource]:
        """
        Search for academic papers on a topic.
        
        Args:
            topic: Research topic
            max_results: Maximum results to return
            
        Returns:
            List of research sources
        """
        # This would query academic databases via API
        # For now, return mock data
        sources = []
        
        for i in range(min(max_results, 3)):
            sources.append(ResearchSource(
                title=f"Academic Study on {topic}",
                authors=f"Author{i+1}, A. & Researcher{i+1}, B.",
                year=2022 - i,
                journal="Journal of Research Studies",
                abstract=f"This paper explores various aspects of {topic} with focus on academic implications.",
                doi=f"10.1000/journal.{i+1}",
                key_finding=f"Key academic finding about {topic}",
                methodology="Quantitative analysis",
                relevance=0.9 - (i * 0.05),
                source_type="academic_paper",
                citation_key=f"author{i+1}2022{topic.split()[0].lower()}"
            ))
            
        return sources


class JournalProvider:
    """Provides research from scientific journals."""
    
    def __init__(self):
        """Initialize journal provider."""
        self.name = "journal"
        
    def search(self, topic: str, max_results: int = 3) -> List[ResearchSource]:
        """
        Search for journal articles on a topic.
        
        Args:
            topic: Research topic
            max_results: Maximum results to return
            
        Returns:
            List of research sources
        """
        # This would query journal APIs
        # For now, return mock data
        sources = []
        
        for i in range(min(max_results, 3)):
            sources.append(ResearchSource(
                title=f"Journal Article on {topic}",
                authors=f"Scientist{i+1}, C. & Expert{i+1}, D.",
                year=2023 - i,
                journal="Scientific Journal",
                abstract=f"This article presents new findings on {topic} with empirical evidence.",
                doi=f"10.2000/science.{i+1}",
                key_finding=f"Empirical finding about {topic} with statistical significance",
                methodology="Experimental design",
                relevance=0.85 - (i * 0.05),
                source_type="journal_article",
                citation_key=f"scientist{i+1}2023{topic.split()[0].lower()}"
            ))
            
        return sources


class ReportProvider:
    """Provides research from technical reports."""
    
    def __init__(self):
        """Initialize report provider."""
        self.name = "report"
        
    def search(self, topic: str, max_results: int = 3) -> List[ResearchSource]:
        """
        Search for technical reports on a topic.
        
        Args:
            topic: Research topic
            max_results: Maximum results to return
            
        Returns:
            List of research sources
        """
        # This would query report repositories
        # For now, return mock data
        sources = []
        
        for i in range(min(max_results, 3)):
            sources.append(ResearchSource(
                title=f"Technical Report on {topic}",
                authors=f"Organization{i+1}",
                year=2021 - i,
                publisher="Technical Institute",
                abstract=f"This report provides a comprehensive overview of {topic} with practical applications.",
                url=f"https://tech.org/reports/{topic.replace(' ', '_').lower()}_{i+1}.pdf",
                key_finding=f"Practical insight about {topic} for real-world applications",
                methodology="Case study",
                relevance=0.8 - (i * 0.05),
                source_type="technical_report",
                citation_key=f"org{i+1}2021{topic.split()[0].lower()}"
            ))
            
        return sources


# -----------------------------------------------------------------------------
# Main Service Class
# -----------------------------------------------------------------------------

class ContextManager:
    """Simple ContextManager implementation for the Related Research System."""
    
    def __init__(self):
        """Initialize the context manager."""
        self.context = {}
    
    def update(self, key: str, value: Any) -> None:
        """
        Update specific context data.
        
        Args:
            key: Context key
            value: Context value
        """
        self.context[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Retrieve specific context data.
        
        Args:
            key: Context key
            default: Default value if key not found
            
        Returns:
            Context value or default
        """
        return self.context.get(key, default)


class RelatedResearchService(Service):
    """Main service for integrating related research into documents."""
    
    def __init__(self, research_providers: List[Any] = None, citation_service: CitationService = None,
                 service_id: str = None, name: str = None, description: str = None):
        """
        Initialize related research service.
        
        Args:
            research_providers: List of research provider instances
            citation_service: Citation service instance
            service_id: Optional service ID
            name: Optional service name
            description: Optional service description
        """
        super().__init__(service_id, name or "RelatedResearchService", 
                        description or "Service for integrating related research")
        
        self.topic_identifier = TopicIdentifier()
        self.research_aggregator = ResearchAggregator(research_providers)
        self.relevance_classifier = RelevanceClassifier()
        self.research_integrator = ResearchIntegrator()
        self.citation_synthesizer = CitationSynthesizer(citation_service)
        
    def initialize(self, context_manager: ContextManager) -> bool:
        """
        Initialize the service with the context manager.
        
        Args:
            context_manager: ContextManager instance
            
        Returns:
            True if initialization successful
        """
        # Get configuration from context
        config = context_manager.get("config", {})
        
        # Initialize related research storage in context if not present
        if "related_research" not in context_manager.context:
            context_manager.update("related_research", {
                "topic_maps": {},
                "research_data": {},
                "integration_plans": {},
                "cross_discipline_connections": {},
                "research_gaps": {}
            })
            
        return super().initialize(context_manager)
        
    def identify_related_topics(self, primary_topic: str, depth: int = 2, breadth: int = 3) -> TopicMap:
        """
        Identify topics related to the primary research topic.
        
        Args:
            primary_topic: Primary research topic
            depth: Depth of related topic exploration (layers of relation)
            breadth: Number of related topics to identify per layer
            
        Returns:
            TopicMap with hierarchical map of related topics
        """
        return self.topic_identifier.identify_topics(
            primary_topic, depth, breadth
        )
        
    def retrieve_related_research(self, related_topics: TopicMap, max_sources_per_topic: int = 3) -> ResearchData:
        """
        Retrieve research summaries for related topics.
        
        Args:
            related_topics: Map of related topics
            max_sources_per_topic: Maximum sources to retrieve per topic
            
        Returns:
            ResearchData with research organized by topic
        """
        return self.research_aggregator.retrieve_research(
            related_topics, max_sources_per_topic
        )
        
    def evaluate_relevance(self, research_data: ResearchData, primary_topic: str, threshold: float = 0.7) -> ResearchData:
        """
        Evaluate and filter research based on relevance to primary topic.
        
        Args:
            research_data: Retrieved research data
            primary_topic: Primary research topic
            threshold: Minimum relevance score threshold
            
        Returns:
            Filtered and ranked research data
        """
        return self.relevance_classifier.evaluate(
            research_data, primary_topic, threshold
        )
        
    def generate_integration_plan(self, document_structure: Dict[str, Any], research_data: ResearchData) -> IntegrationPlan:
        """
        Generate a plan for integrating related research into document.
        
        Args:
            document_structure: Document structure
            research_data: Relevant research data
            
        Returns:
            IntegrationPlan with research mapped to document sections
        """
        return self.research_integrator.generate_plan(
            document_structure, research_data
        )
        
    def integrate_related_research(self, document_content: str, integration_plan: IntegrationPlan) -> Dict[str, Any]:
        """
        Integrate related research into document content.
        
        Args:
            document_content: Document content
            integration_plan: Integration plan
            
        Returns:
            Dictionary with updated document and citation data
        """
        integrated_content = self.research_integrator.integrate(
            document_content, integration_plan
        )
        
        citation_data = self.citation_synthesizer.generate_citations(
            integrated_content, integration_plan
        )
        
        return {
            "content": integrated_content,
            "citations": citation_data
        }
        
    def generate_research_recommendations(self, document_content: str, primary_topic: str) -> List[Dict[str, Any]]:
        """
        Generate recommendations for further research.
        
        Args:
            document_content: Document content
            primary_topic: Primary research topic
            
        Returns:
            List of recommendations for further research
        """
        return self.topic_identifier.generate_recommendations(
            document_content, primary_topic
        )
        
    def suggest_integration_points(self, document_content: str, research_data: ResearchData) -> List[IntegrationPoint]:
        """
        Suggest optimal points for integrating related research.
        
        Args:
            document_content: Document content
            research_data: Related research data
            
        Returns:
            List of suggested integration points
        """
        return self.research_integrator.suggest_integration_points(
            document_content, research_data
        )
        
    def identify_cross_discipline_connections(self, topic_map: TopicMap) -> List[CrossDisciplineConnection]:
        """
        Identify connections between different research disciplines.
        
        Args:
            topic_map: Hierarchical map of research topics
            
        Returns:
            List of cross-discipline connections
        """
        return self.topic_identifier.identify_cross_discipline_connections(topic_map)
        
    def add_research_provider(self, provider: Any) -> None:
        """
        Add a custom research provider.
        
        Args:
            provider: Research provider instance
        """
        self.research_aggregator.add_provider(provider)
        
    def remove_research_provider(self, provider_name: str) -> None:
        """
        Remove a research provider by name.
        
        Args:
            provider_name: Name of the research provider to remove
        """
        self.research_aggregator.remove_provider(provider_name)


# -----------------------------------------------------------------------------
# Pipeline Integration Module
# -----------------------------------------------------------------------------

class RelatedResearchModule(Module):
    """Module for integrating related research into the content generation pipeline."""
    
    def __init__(self, related_research_service: RelatedResearchService, citation_service: CitationService):
        """
        Initialize related research module.
        
        Args:
            related_research_service: Related research service instance
            citation_service: Citation service instance
        """
        super().__init__("related_research")
        self.related_research_service = related_research_service
        self.citation_service = citation_service
        
    def validate_input(self, input_data: Any) -> bool:
        """
        Validate input data before processing.
        
        Args:
            input_data: Input data to validate
            
        Returns:
            True if input is valid, False otherwise
        """
        # Accept various input types
        if hasattr(input_data, "original_query"):
            return True
        elif isinstance(input_data, str):
            return True
        elif isinstance(input_data, dict) and "topic" in input_data:
            return True
        return False
        
    def process(self, input_data: Any, **kwargs) -> Dict[str, Any]:
        """
        Process input data to integrate related research.
        
        Args:
            input_data: Input data containing document content and structure
            **kwargs: Additional keyword arguments
            
        Returns:
            Dictionary with updated document and related research data
        """
        # Extract primary topic
        primary_topic = self._extract_primary_topic(input_data)
        
        # Extract document content and structure
        document_content, document_structure = self._extract_document_data(input_data)
        
        # Identify related topics
        topic_map = self.related_research_service.identify_related_topics(
            primary_topic, depth=2, breadth=3
        )
        
        # Retrieve related research
        research_data = self.related_research_service.retrieve_related_research(
            topic_map, max_sources_per_topic=3
        )
        
        # Evaluate relevance
        filtered_research = self.related_research_service.evaluate_relevance(
            research_data, primary_topic, threshold=0.7
        )
        
        # Generate integration plan
        integration_plan = self.related_research_service.generate_integration_plan(
            document_structure, filtered_research
        )
        
        # Integrate related research
        integration_result = self.related_research_service.integrate_related_research(
            document_content, integration_plan
        )
        
        # Generate recommendations for further research
        recommendations = self.related_research_service.generate_research_recommendations(
            document_content, primary_topic
        )
        
        # Identify cross-discipline connections
        connections = self.related_research_service.identify_cross_discipline_connections(
            topic_map
        )
        
        # Return results
        return {
            "content": integration_result["content"],
            "citations": integration_result["citations"],
            "topic_map": topic_map,
            "research_data": filtered_research,
            "integration_plan": integration_plan,
            "recommendations": recommendations,
            "cross_discipline_connections": connections,
            "original_query": primary_topic
        }
        
    def reflect(self, output_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform self-reflection on the output.
        
        Args:
            output_data: Output data from processing
            
        Returns:
            Dictionary with reflection data
        """
        # Basic reflection
        reflection = {
            "score": 0,
            "strengths": [],
            "weaknesses": [],
            "issues": [],
            "suggested_actions": [],
            "confidence": 0.0,
            "rerun": False
        }
        
        # Check if citations were generated
        if output_data.get("citations", {}).get("new_sources"):
            reflection["strengths"].append("Successfully integrated related research with proper citations")
            reflection["score"] += 2
            reflection["confidence"] += 0.2
        else:
            reflection["weaknesses"].append("No citations were generated for related research")
            reflection["suggested_actions"].append({
                "action": "Review citation generation",
                "priority": "high"
            })
            reflection["rerun"] = True
            
        # Check cross-discipline connections
        if output_data.get("cross_discipline_connections"):
            reflection["strengths"].append("Identified cross-discipline connections")
            reflection["score"] += 1
            reflection["confidence"] += 0.1
        else:
            reflection["weaknesses"].append("No cross-discipline connections identified")
            
        # Check research recommendations
        if output_data.get("recommendations"):
            reflection["strengths"].append("Generated research recommendations")
            reflection["score"] += 1
            reflection["confidence"] += 0.1
