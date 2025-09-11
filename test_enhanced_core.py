"""
Test module for the enhanced_core architecture.

This module provides a simple test to validate that the core architecture is functioning
correctly by creating a minimal implementation of the required components and services.
"""

import logging
from typing import Any, Dict, List, Optional, Type
from enhanced_core import (
    Component, Service, Plugin, PipelinePhase,
    ContextManager, Registry, Pipeline,
    TokenService, ConfigurationService
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("test_enhanced_core")


# Define a simple test token service implementation
class SimpleTokenService(TokenService):
    """A simple implementation of TokenService for testing."""
    
    def initialize(self, context_manager: ContextManager) -> bool:
        logger.info("Initializing SimpleTokenService")
        return super().initialize(context_manager)
    
    def allocate_budget(self, page_count: int, complexity: str = "medium") -> Dict[str, int]:
        """Calculate token budgets for all modules based on page count."""
        tokens_per_page = 600
        total_tokens = page_count * tokens_per_page
        
        # Allocate budget to each phase based on simple percentages
        budgets = {
            PipelinePhase.RESEARCH.value: int(total_tokens * 0.2),
            PipelinePhase.PLANNING.value: int(total_tokens * 0.1),
            PipelinePhase.WRITING.value: int(total_tokens * 0.4),
            PipelinePhase.ENHANCEMENT.value: int(total_tokens * 0.15),
            PipelinePhase.GRAMMAR_STYLE.value: int(total_tokens * 0.1),
            PipelinePhase.FINAL_PROCESSING.value: int(total_tokens * 0.05)
        }
        
        logger.info(f"Allocated token budget for {page_count} pages: {budgets}")
        return budgets
    
    def estimate_page_length(self, text: str) -> float:
        """Estimate page length from token count."""
        # Simple approximation: 1 token ≈ 0.75 words, 400 words per page
        word_count = len(text.split())
        return word_count / 400
    
    def adjust_budget_for_phase(self, phase: str, current_text: str, target_pages: float) -> int:
        """Dynamically adjust token budget for a phase."""
        current_length = self.estimate_page_length(current_text)
        tokens_per_page = 600
        
        if current_length >= target_pages:
            # Already at target length, minimal budget
            return tokens_per_page
        else:
            # Allocate based on remaining pages
            pages_remaining = target_pages - current_length
            return int(pages_remaining * tokens_per_page)


# Define test components for each phase
class ResearchComponent(Component):
    """Simple research component for testing."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.phase = PipelinePhase.RESEARCH
        self.requires = [TokenService]
    
    def initialize(self, context_manager: ContextManager) -> bool:
        logger.info("Initializing ResearchComponent")
        return super().initialize(context_manager)
    
    def validate_input(self, input_data: Any, context: ContextManager) -> bool:
        """Validate that the input is a string query."""
        return isinstance(input_data, str) and len(input_data) > 0
    
    def process(self, input_data: str, context: ContextManager) -> Dict[str, Any]:
        """Process the research query."""
        logger.info(f"Researching topic: {input_data}")
        
        # Get token service
        token_service = context.get_service(TokenService)
        if token_service:
            # Allocate budget for a 5-page document
            token_budget = token_service.allocate_budget(5)
            context.update("token_budget", token_budget)
        
        # Simulate research results
        research_results = {
            "query": input_data,
            "sources": [
                {"id": "src1", "title": "Test Source 1", "content": f"Information about {input_data}"}
            ],
            "summary": f"Research findings about {input_data}"
        }
        
        # Update context with research results
        context.update("research_results", research_results)
        context.update("topics", [input_data])
        
        return research_results


class PlanningComponent(Component):
    """Simple planning component for testing."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.phase = PipelinePhase.PLANNING
        self.requires = [TokenService]
    
    def initialize(self, context_manager: ContextManager) -> bool:
        logger.info("Initializing PlanningComponent")
        return super().initialize(context_manager)
    
    def validate_input(self, input_data: Any, context: ContextManager) -> bool:
        """Validate that the input contains research results."""
        return (isinstance(input_data, dict) and 
                "query" in input_data and 
                "sources" in input_data)
    
    def process(self, input_data: Dict[str, Any], context: ContextManager) -> Dict[str, Any]:
        """Create a content plan based on research."""
        logger.info(f"Planning content for: {input_data['query']}")
        
        # Create a simple outline
        outline = [
            {"title": f"Introduction to {input_data['query']}", "content_goals": ["Explain the topic", "Provide context"]},
            {"title": "Main Section", "content_goals": ["Discuss key aspects", "Analyze implications"]},
            {"title": "Conclusion", "content_goals": ["Summarize findings", "Suggest further research"]}
        ]
        
        # Create a mapping of sections to sources
        section_source_map = {
            "Introduction to " + input_data['query']: ["src1"],
            "Main Section": ["src1"],
            "Conclusion": []
        }
        
        # Update context
        context.update("outline", outline)
        context.update("section_source_map", section_source_map)
        
        planning_output = {
            "outline": outline,
            "section_source_map": section_source_map,
            "original_query": input_data['query']
        }
        
        return planning_output


class WritingComponent(Component):
    """Simple writing component for testing."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.phase = PipelinePhase.WRITING
        self.requires = [TokenService]
    
    def initialize(self, context_manager: ContextManager) -> bool:
        logger.info("Initializing WritingComponent")
        return super().initialize(context_manager)
    
    def validate_input(self, input_data: Any, context: ContextManager) -> bool:
        """Validate that the input contains an outline."""
        return (isinstance(input_data, dict) and 
                "outline" in input_data and 
                isinstance(input_data["outline"], list))
    
    def process(self, input_data: Dict[str, Any], context: ContextManager) -> Dict[str, Any]:
        """Generate draft content based on outline."""
        logger.info(f"Writing content based on outline with {len(input_data['outline'])} sections")
        
        # Generate simple content for each section
        sections = []
        for section in input_data['outline']:
            title = section['title']
            content = f"# {title}\n\n"
            content += f"This section addresses the following goals: {', '.join(section['content_goals'])}.\n\n"
            content += f"Detailed content for {title} would be written here.\n\n"
            sections.append(content)
        
        # Combine all sections
        draft_text = "\n".join(sections)
        
        # Record claimed facts for later verification
        claimed_facts = [
            {"statement": f"Statement about {input_data['original_query']}", "source": "src1"}
        ]
        
        # Create citation map
        citation_map = {
            "src1": [1, 2]  # Source 1 is cited in paragraphs 1 and 2
        }
        
        # Update context
        context.update("draft_text", draft_text)
        context.update("claimed_facts", claimed_facts)
        context.update("citation_map", citation_map)
        
        writing_output = {
            "draft_text": draft_text,
            "claimed_facts": claimed_facts,
            "citation_map": citation_map,
            "original_query": input_data['original_query']
        }
        
        return writing_output


class EnhancementComponent(Component):
    """Simple enhancement component for testing."""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.phase = PipelinePhase.ENHANCEMENT
    
    def initialize(self, context_manager: ContextManager) -> bool:
        logger.info("Initializing EnhancementComponent")
        return super().initialize(context_manager)
    
    def validate_input(self, input_data: Any, context: ContextManager) -> bool:
        """Validate that the input contains draft text."""
        return (isinstance(input_data, dict) and 
                "draft_text" in input_data and 
                isinstance(input_data["draft_text"], str))
    
    def process(self, input_data: Dict[str, Any], context: ContextManager) -> Dict[str, Any]:
        """Enhance the draft content."""
        logger.info(f"Enhancing content with {len(input_data['draft_text'])} characters")
        
        # Simple enhancement: add an introduction and improve formatting
        improved_text = "# " + input_data['original_query'] + "\n\n"
        improved_text += "## Abstract\n\n"
        improved_text += f"This document explores {input_data['original_query']} in detail.\n\n"
        improved_text += input_data['draft_text']
        
        # Record changes made
        changes_log = [
            {"type": "addition", "description": "Added document title"},
            {"type": "addition", "description": "Added abstract section"}
        ]
        
        # Update context
        context.update("improved_text", improved_text)
        context.update("changes_log", changes_log)
        
        enhancement_output = {
            "improved_text": improved_text,
            "changes_log": changes_log,
            "original_query": input_data['original_query']
        }
        
        return enhancement_output


# Define a test plugin
class TestPlugin(Plugin):
    """Test plugin providing basic components and services."""
    
    def get_components(self) -> List[Type[Component]]:
        """Get the component classes provided by this plugin."""
        return [ResearchComponent, PlanningComponent, WritingComponent, EnhancementComponent]
    
    def get_services(self) -> List[Type[Service]]:
        """Get the service classes provided by this plugin."""
        return [SimpleTokenService]
    
    def initialize(self, registry: Registry) -> bool:
        """Initialize the plugin with the registry."""
        logger.info("Initializing TestPlugin")
        return True
    
    def get_metadata(self) -> Dict[str, Any]:
        """Get plugin metadata."""
        return {
            "id": "test-plugin",
            "name": "Test Plugin",
            "description": "A test plugin providing basic components and services",
            "version": "1.0.0",
            "author": "Test Author"
        }


def test_pipeline():
    """Test the enhanced core pipeline functionality."""
    logger.info("Starting pipeline test")
    
    # Initialize core components
    context_manager = ContextManager()
    registry = Registry(context_manager)
    
    # Register the plugin
    plugin = TestPlugin()
    registry.register_plugin(plugin)
    
    # Create service instances
    token_service = SimpleTokenService()
    registry.register_service(token_service)
    
    config_service = ConfigurationService()
    registry.register_service(config_service)
    
    # Create component instances
    research_component = ResearchComponent()
    registry.register_component(research_component)
    
    planning_component = PlanningComponent()
    registry.register_component(planning_component)
    
    writing_component = WritingComponent()
    registry.register_component(writing_component)
    
    enhancement_component = EnhancementComponent()
    registry.register_component(enhancement_component)
    
    # Create and execute the pipeline
    pipeline = Pipeline(registry, context_manager)
    
    # Add a progress callback
    def progress_callback(phase, progress, data):
        logger.info(f"Pipeline progress: {phase} - {progress:.1f}% - {data}")
    
    pipeline.add_progress_callback(progress_callback)
    
    # Execute the pipeline with a test query
    test_query = "Artificial Intelligence in Healthcare"
    results = pipeline.execute(test_query)
    
    # Print the final result
    if PipelinePhase.ENHANCEMENT.value in results:
        enhancement_result = results[PipelinePhase.ENHANCEMENT.value]
        if enhancement_result["error"] is None:
            logger.info("Pipeline executed successfully!")
            logger.info(f"Final document length: {len(enhancement_result['output']['improved_text'])} characters")
        else:
            logger.error(f"Pipeline error in enhancement phase: {enhancement_result['error']}")
    else:
        logger.error("Pipeline did not complete all phases")
    
    return results


if __name__ == "__main__":
    test_pipeline()