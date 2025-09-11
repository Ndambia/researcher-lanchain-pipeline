"""
Test script for the Related Research Integration System.

This script tests the functionality of the Related Research System components:
1. Topic identification
2. Research aggregation
3. Relevance classification
4. Research integration
5. Citation synthesis
6. Complete end-to-end workflow
"""

import os
from dotenv import load_dotenv
import sys
from related_research_system import (
    TopicIdentifier,
    ResearchAggregator, 
    RelevanceClassifier,
    ResearchIntegrator,
    CitationSynthesizer,
    RelatedResearchService,
    TopicMap,
    ResearchData,
    ResearchSource,
    IntegrationPlan,
    ContextManager,
    AcademicDatabaseProvider,
    JournalProvider,
    ReportProvider
)
from citation_system import CitationService

def main():
    # Load environment variables
    load_dotenv()
    
    # Parse command line arguments
    component = "all"  # Default to test all components
    if len(sys.argv) > 1:
        component = sys.argv[1].lower()
    
    test_topic = "Artificial Intelligence in Healthcare"  # Default test topic
    if len(sys.argv) > 2:
        test_topic = sys.argv[2]
    
    print(f"\n===== Testing Related Research System =====")
    
    if component == "all":
        # Test all components
        test_topic_identifier(test_topic)
        test_research_aggregator(test_topic)
        test_relevance_classifier(test_topic)
        test_research_integrator(test_topic)
        test_citation_synthesizer(test_topic)
        test_complete_service(test_topic)
    elif component == "topic":
        test_topic_identifier(test_topic)
    elif component == "aggregator":
        test_research_aggregator(test_topic)
    elif component == "classifier":
        test_relevance_classifier(test_topic)
    elif component == "integrator":
        test_research_integrator(test_topic)
    elif component == "citation":
        test_citation_synthesizer(test_topic)
    elif component == "service":
        test_complete_service(test_topic)
    else:
        print(f"Unknown component: {component}")
        print("Available options: topic, aggregator, classifier, integrator, citation, service, all")

def test_topic_identifier(topic):
    """Test the TopicIdentifier component"""
    print("\n----- Testing Topic Identifier -----")
    
    try:
        # Create a TopicIdentifier instance
        identifier = TopicIdentifier()
        
        # Test topic identification
        print(f"Identifying topics related to: '{topic}'")
        topic_map = identifier.identify_topics(topic, depth=2, breadth=3)
        
        # Display results
        print(f"Primary topic: {topic_map.primary}")
        print(f"Key concepts: {', '.join(topic_map.key_concepts)}")
        print(f"Found {len(topic_map.related_topics)} related topics:")
        
        for related_topic, data in topic_map.related_topics.items():
            print(f"- {related_topic} (Relevance: {data.relevance:.2f}, Relationship: {data.relationship})")
            if data.subtopics:
                print(f"  With {len(data.subtopics)} subtopics:")
                for subtopic, subdata in data.subtopics.items():
                    print(f"  - {subtopic} (Relevance: {subdata.relevance:.2f})")
        
        # Test recommendation generation
        sample_document = f"This is a sample document about {topic}. It discusses various aspects and implications."
        recommendations = identifier.generate_recommendations(sample_document, topic)
        
        print(f"\nGenerated {len(recommendations)} research recommendations:")
        for i, rec in enumerate(recommendations[:3], 1):  # Show top 3
            print(f"Recommendation {i}: {rec['topic']} - {rec['description']}")
        
        # Test cross-discipline connections
        connections = identifier.identify_cross_discipline_connections(topic_map)
        print(f"\nIdentified {len(connections)} cross-discipline connections:")
        for i, conn in enumerate(connections, 1):
            print(f"Connection {i}: {conn.source_discipline} → {conn.target_discipline} ({conn.connection_type})")
            print(f"  {conn.description}")
        
        print("Topic identifier test completed successfully!")
    except Exception as e:
        print(f"Error testing topic identifier: {e}")

def test_research_aggregator(topic):
    """Test the ResearchAggregator component with the default providers"""
    print("\n----- Testing Research Aggregator -----")
    
    try:
        # Create a ResearchAggregator instance with default providers
        aggregator = ResearchAggregator()
        
        # Create a simple topic map for testing
        identifier = TopicIdentifier()
        topic_map = identifier.identify_topics(topic, depth=1, breadth=2)
        
        # Test research retrieval
        print(f"Retrieving research for topic: '{topic}'")
        research_data = aggregator.retrieve_research(topic_map, max_sources_per_topic=2)
        
        # Display results
        print(f"Retrieved {len(research_data.primary)} primary sources:")
        for i, source in enumerate(research_data.primary, 1):
            print(f"Source {i}: {source.title} by {source.authors} ({source.year})")
            print(f"  Key finding: {source.key_finding[:100]}...")
        
        print(f"\nRetrieved related research for {len(research_data.related)} topics:")
        for related_topic, data in research_data.related.items():
            print(f"- {related_topic} sources: {len(data['sources'])}")
            for i, source in enumerate(data['sources'][:1], 1):  # Show first source only
                print(f"  Source {i}: {source.title} ({source.relevance:.2f})")
        
        # Test provider management
        print("\nTesting provider management:")
        print(f"Initial providers: {[p.name for p in aggregator.providers]}")
        
        # Add a custom provider
        custom_provider = AcademicDatabaseProvider()
        custom_provider.name = "custom_academic"
        aggregator.add_provider(custom_provider)
        print(f"After adding custom provider: {[p.name for p in aggregator.providers]}")
        
        # Remove a provider
        aggregator.remove_provider("custom_academic")
        print(f"After removing custom provider: {[p.name for p in aggregator.providers]}")
        
        print("Research aggregator test completed successfully!")
    except Exception as e:
        print(f"Error testing research aggregator: {e}")

def test_relevance_classifier(topic):
    """Test the RelevanceClassifier component"""
    print("\n----- Testing Relevance Classifier -----")
    
    try:
        # Create necessary components
        identifier = TopicIdentifier()
        aggregator = ResearchAggregator()
        classifier = RelevanceClassifier()
        
        # Generate test data
        topic_map = identifier.identify_topics(topic, depth=1, breadth=3)
        research_data = aggregator.retrieve_research(topic_map, max_sources_per_topic=3)
        
        # Test relevance classification
        print(f"Evaluating relevance of research for: '{topic}'")
        print(f"Before filtering: {len(research_data.primary)} primary sources, {len(research_data.related)} related topics")
        
        # Apply different thresholds to demonstrate filtering
        thresholds = [0.5, 0.7, 0.9]
        for threshold in thresholds:
            filtered_data = classifier.evaluate(research_data, topic, threshold)
            print(f"\nWith threshold {threshold}:")
            print(f"- Filtered primary sources: {len(filtered_data.primary)}/{len(research_data.primary)}")
            print(f"- Filtered related topics: {len(filtered_data.related)}/{len(research_data.related)}")
            
            # Show sample relevance scores
            if filtered_data.primary:
                print(f"- Sample primary source relevance: {filtered_data.primary[0].relevance:.2f}")
            
            if filtered_data.related:
                first_topic = next(iter(filtered_data.related))
                print(f"- Sample related topic relevance: {filtered_data.related[first_topic]['relevance']:.2f}")
        
        print("\nRelevance classifier test completed successfully!")
    except Exception as e:
        print(f"Error testing relevance classifier: {e}")

def test_research_integrator(topic):
    """Test the ResearchIntegrator component"""
    print("\n----- Testing Research Integrator -----")
    
    try:
        # Create necessary components and test data
        identifier = TopicIdentifier()
        aggregator = ResearchAggregator()
        classifier = RelevanceClassifier()
        integrator = ResearchIntegrator()
        
        # Generate test data
        topic_map = identifier.identify_topics(topic, depth=1, breadth=2)
        research_data = aggregator.retrieve_research(topic_map, max_sources_per_topic=2)
        filtered_data = classifier.evaluate(research_data, topic, threshold=0.7)
        
        # Create a sample document structure
        document_structure = {
            "title": f"Research on {topic}",
            "sections": [
                {"title": "Introduction", "content": ""},
                {"title": "Background and Literature Review", "content": ""},
                {"title": "Methodology", "content": ""},
                {"title": "Discussion", "content": ""},
                {"title": "Conclusion", "content": ""}
            ]
        }
        
        # Test integration plan generation
        print(f"Generating integration plan for document on: '{topic}'")
        integration_plan = integrator.generate_plan(document_structure, filtered_data)
        
        # Display integration plan
        print(f"Generated integration plan with {len(integration_plan.sections)} section targets:")
        for section, items in integration_plan.sections.items():
            if items:
                print(f"- Section '{section}': {len(items)} integration points")
                for item in items[:1]:  # Show first integration only
                    print(f"  → {item['integration_type']} for topic '{item['topic']}'")
        
        print(f"\nOverall integrations: {len(integration_plan.overall)}")
        
        # Test content integration
        sample_content = """
# Introduction
This document explores the topic of {topic} and its implications.

# Background and Literature Review
The field of {topic} has seen significant developments in recent years.

# Methodology
This research employed a mixed-methods approach to investigate {topic}.

# Discussion
The findings suggest several important implications for {topic}.

# Conclusion
In conclusion, {topic} represents an important area for further investigation.
""".format(topic=topic)

        print("\nIntegrating related research into sample document...")
        integrated_content = integrator.integrate(sample_content, integration_plan)
        
        # Count added content
        original_words = len(sample_content.split())
        integrated_words = len(integrated_content.split())
        print(f"Original document: {original_words} words")
        print(f"Integrated document: {integrated_words} words")
        print(f"Added approximately {integrated_words - original_words} words of related research content")
        
        # Test integration point suggestion
        suggested_points = integrator.suggest_integration_points(sample_content, filtered_data)
        print(f"\nSuggested {len(suggested_points)} potential integration points:")
        for i, point in enumerate(suggested_points[:3], 1):
            print(f"{i}. In section '{point.section}': {point.integration_type} integration")
            print(f"   Context: '{point.context}'")
            print(f"   Suggested topics: {len(point.suggested_topics)}")
        
        print("\nResearch integrator test completed successfully!")
    except Exception as e:
        print(f"Error testing research integrator: {e}")

def test_citation_synthesizer(topic):
    """Test the CitationSynthesizer component"""
    print("\n----- Testing Citation Synthesizer -----")
    
    try:
        # Create a simple mock CitationService
        class MockCitationService:
            def __init__(self):
                self.sources = {}
                self.next_id = 1
            
            def register_source(self, source_data):
                source_id = f"cite{self.next_id}"
                self.sources[source_id] = source_data
                self.next_id += 1
                return source_id
        
        # Create necessary components and test data
        identifier = TopicIdentifier()
        aggregator = ResearchAggregator()
        classifier = RelevanceClassifier()
        integrator = ResearchIntegrator()
        citation_service = MockCitationService()
        synthesizer = CitationSynthesizer(citation_service)
        
        # Generate test data
        topic_map = identifier.identify_topics(topic, depth=1, breadth=2)
        research_data = aggregator.retrieve_research(topic_map, max_sources_per_topic=2)
        filtered_data = classifier.evaluate(research_data, topic, threshold=0.7)
        
        # Create document structure and integration plan
        document_structure = {
            "sections": [
                {"title": "Introduction", "content": ""},
                {"title": "Literature Review", "content": ""},
                {"title": "Conclusion", "content": ""}
            ]
        }
        integration_plan = integrator.generate_plan(document_structure, filtered_data)
        
        # Create sample integrated content
        integrated_content = f"This is a sample document about {topic} with integrated research."
        
        # Test citation generation
        print(f"Generating citations for document on: '{topic}'")
        citation_data = synthesizer.generate_citations(integrated_content, integration_plan)
        
        # Display citation data
        print(f"Generated {len(citation_data['new_sources'])} new citation sources")
        
        if citation_data['citation_keys']:
            print(f"Registered {len(citation_data['citation_keys'])} citation keys:")
            for key, source in list(citation_data['citation_keys'].items())[:3]:  # Show first 3
                print(f"- {key}: {source.title} by {source.authors}")
        
        print(f"\nGenerated citation map with {len(citation_data['citation_map'])} sections:")
        for section, sources in citation_data['citation_map'].items():
            print(f"- Section '{section}': {len(sources)} citations")
        
        print("\nCitation synthesizer test completed successfully!")
    except Exception as e:
        print(f"Error testing citation synthesizer: {e}")

def test_complete_service(topic):
    """Test the complete RelatedResearchService end-to-end workflow"""
    print("\n----- Testing Complete Related Research Service -----")
    
    try:
        # Create a simple mock CitationService
        class MockCitationService:
            def __init__(self):
                self.sources = {}
                self.next_id = 1
            
            def register_source(self, source_data):
                source_id = f"cite{self.next_id}"
                self.sources[source_id] = source_data
                self.next_id += 1
                return source_id
        
        # Create a context manager
        context_manager = ContextManager()
        
        # Create the service
        citation_service = MockCitationService()
        service = RelatedResearchService(citation_service=citation_service)
        
        # Initialize the service
        service.initialize(context_manager)
        
        print(f"Testing full workflow for topic: '{topic}'")
        
        # Step 1: Identify related topics
        print("\nStep 1: Identifying related topics...")
        topic_map = service.identify_related_topics(topic, depth=1, breadth=2)
        print(f"Identified {len(topic_map.related_topics)} related topics")
        
        # Step 2: Retrieve related research
        print("\nStep 2: Retrieving related research...")
        research_data = service.retrieve_related_research(topic_map, max_sources_per_topic=2)
        print(f"Retrieved {len(research_data.primary)} primary sources and research for {len(research_data.related)} related topics")
        
        # Step 3: Evaluate relevance
        print("\nStep 3: Evaluating research relevance...")
        filtered_data = service.evaluate_relevance(research_data, topic, threshold=0.7)
        print(f"After filtering: {len(filtered_data.primary)} primary sources and {len(filtered_data.related)} related topics")
        
        # Step 4: Generate integration plan
        document_structure = {
            "title": f"Research on {topic}",
            "sections": [
                {"title": "Introduction", "content": ""},
                {"title": "Background", "content": ""},
                {"title": "Methodology", "content": ""},
                {"title": "Discussion", "content": ""},
                {"title": "Conclusion", "content": ""}
            ]
        }
        
        print("\nStep 4: Generating integration plan...")
        integration_plan = service.generate_integration_plan(document_structure, filtered_data)
        total_integrations = sum(len(items) for items in integration_plan.sections.values()) + len(integration_plan.overall)
        print(f"Generated plan with {total_integrations} total integration points")
        
        # Step 5: Integrate related research
        sample_content = """
# Introduction
This document explores the topic of {topic} and its implications.

# Background
The field of {topic} has seen significant developments in recent years.

# Methodology
This research employed a mixed-methods approach to investigate {topic}.

# Discussion
The findings suggest several important implications for {topic}.

# Conclusion
In conclusion, {topic} represents an important area for further investigation.
""".format(topic=topic)
        
        print("\nStep 5: Integrating related research into document...")
        integration_result = service.integrate_related_research(sample_content, integration_plan)
        
        # Count added content
        original_words = len(sample_content.split())
        integrated_words = len(integration_result["content"].split())
        print(f"Original document: {original_words} words")
        print(f"Integrated document: {integrated_words} words")
        print(f"Added approximately {integrated_words - original_words} words of related research")
        print(f"Generated {len(integration_result['citations']['new_sources'])} citation sources")
        
        # Step 6: Generate research recommendations
        print("\nStep 6: Generating research recommendations...")
        recommendations = service.generate_research_recommendations(integration_result["content"], topic)
        print(f"Generated {len(recommendations)} research recommendations")
        
        # Step 7: Identify cross-discipline connections
        print("\nStep 7: Identifying cross-discipline connections...")
        connections = service.identify_cross_discipline_connections(topic_map)
        print(f"Identified {len(connections)} cross-discipline connections")
        
        print("\nComplete service test finished successfully!")
        print("All components of the Related Research Integration System are working properly.")
    except Exception as e:
        print(f"Error testing complete service: {e}")

if __name__ == "__main__":
    main()