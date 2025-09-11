"""
Figure and Image Integration System

This module implements a comprehensive figure and image integration system that enables 
the automatic generation, management, and integration of visual elements in research documents.
It supports various types of figures, diagrams, and images, ensuring they are properly formatted,
numbered, referenced, and integrated within the document structure.

Key features:
1. Generation of various figure types (charts, diagrams, images, tables, equations)
2. Figure management and placement optimization
3. Automatic caption generation and formatting
4. Figure numbering and cross-referencing
5. Figure list generation for document front matter
6. Integration with document structure system
7. Integration with the content generation pipeline

The system ensures visual content is properly placed, referenced, and enhances the overall 
document quality with relevant visual representations of data and concepts.
"""

import re
import uuid
import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union, Set
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from copy import deepcopy
import logging

# Import base classes from document structure system
from document_structure_system import Service, ContextManager, CrossReference


# -----------------------------------------------------------------------------
# Data Structures
# -----------------------------------------------------------------------------

@dataclass
class Figure:
    """Represents a figure in the document with all metadata."""
    id: str
    type: str  # "chart", "diagram", "image", "table", "equation"
    title: str
    caption: str
    content: str  # Markdown representation or path to image
    date_added: datetime = field(default_factory=datetime.now)
    number: Optional[str] = None  # e.g., "Figure 1"
    placement: Optional[str] = None  # Preferred placement in document
    parameters: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    references: List[str] = field(default_factory=list)  # List of source references
    
    def to_markdown(self) -> str:
        """Convert figure to markdown representation."""
        if self.type == "image":
            path = self.content
            return f"![{self.title}]({path})\n\n**{self.number or 'Figure'}**: {self.caption}"
        
        elif self.type == "chart":
            return f"<div class='chart'>\n{self.content}\n</div>\n\n**{self.number or 'Figure'}**: {self.caption}"
        
        elif self.type == "diagram":
            diagram_type = self.parameters.get("diagram_type", "mermaid")
            return f"```{diagram_type}\n{self.content}\n```\n\n**{self.number or 'Figure'}**: {self.caption}"
        
        elif self.type == "table":
            return f"{self.content}\n\n**{self.number or 'Table'}**: {self.caption}"
        
        elif self.type == "equation":
            return f"$$\n{self.content}\n$$\n\n**{self.number or 'Equation'}**: {self.caption}"
        
        return ""


@dataclass
class ChartData:
    """Data structure for chart generation."""
    chart_type: str  # "bar", "line", "pie", etc.
    title: str
    labels: List[str]
    datasets: List[Dict[str, Any]]
    sections: List[Dict[str, Any]] = field(default_factory=list)  # For pie charts


@dataclass
class DiagramData:
    """Data structure for diagram generation."""
    diagram_type: str  # "flowchart", "sequence", "class", etc.
    content: str
    title: str
    direction: str = "TB"  # Top to Bottom
    theme: str = "default"


@dataclass
class TableData:
    """Data structure for table generation."""
    headers: List[str]
    rows: List[List[Any]]
    title: str
    alignment: str = "left"  # "left", "center", "right"
    has_header: bool = True


@dataclass
class EquationData:
    """Data structure for equation generation."""
    content: str  # LaTeX equation
    title: str
    numbered: bool = True
    alignment: str = "center"


@dataclass
class ImageData:
    """Data structure for image generation."""
    path: str
    title: str
    description: str = ""
    width: int = 600
    height: int = 400
    alt_text: str = ""


@dataclass
class AIImageData:
    """Data structure for AI-generated image."""
    description: str
    title: str
    style: str = "realistic"
    width: int = 512
    height: int = 512


@dataclass
class FigureReference:
    """Represents a reference to a figure."""
    figure_id: str
    context: str = ""  # Surrounding text for relevance
    position: int = 0  # Position in document


# -----------------------------------------------------------------------------
# Core Components
# -----------------------------------------------------------------------------

class FigureManager:
    """Manages figure storage, retrieval, and placement."""
    
    def __init__(self):
        """Initialize figure manager."""
        self.figures: Dict[str, Figure] = {}
        self.next_id: int = 1
        
    def add_figure(self, figure_data: Dict[str, Any]) -> str:
        """
        Add a figure to the registry.
        
        Args:
            figure_data: Figure metadata containing required fields
            
        Returns:
            Unique figure identifier
        """
        figure_id = figure_data.get("id", f"fig-{self.next_id}")
        
        # Ensure figure_id doesn't have an id yet if we're generating a new one
        if "id" not in figure_data:
            self.next_id += 1
            figure_data["id"] = figure_id
        
        # Ensure figure has required fields
        if "date_added" not in figure_data:
            figure_data["date_added"] = datetime.now()
            
        # Convert to Figure object if it's a dict
        if isinstance(figure_data, dict):
            figure_obj = Figure(
                id=figure_data["id"],
                type=figure_data.get("type", "image"),
                title=figure_data.get("title", ""),
                caption=figure_data.get("caption", ""),
                content=figure_data.get("content", ""),
                date_added=figure_data.get("date_added", datetime.now()),
                number=figure_data.get("number"),
                placement=figure_data.get("placement"),
                parameters=figure_data.get("parameters", {}),
                metadata=figure_data.get("metadata", {}),
                references=figure_data.get("references", [])
            )
            self.figures[figure_id] = figure_obj
        else:
            # Already a Figure object
            self.figures[figure_id] = figure_data
            
        return figure_id
        
    def get_figure(self, figure_id: str) -> Optional[Figure]:
        """
        Retrieve figure data by ID.
        
        Args:
            figure_id: Figure identifier
            
        Returns:
            Figure data if found, None otherwise
        """
        return self.figures.get(figure_id)
        
    def update_figure(self, figure_id: str, updated_data: Dict[str, Any]) -> Optional[Figure]:
        """
        Update figure information.
        
        Args:
            figure_id: Figure identifier
            updated_data: Updated figure data
            
        Returns:
            Updated figure data if successful, None otherwise
        """
        if figure_id in self.figures:
            figure = self.figures[figure_id]
            
            # Update figure attributes
            for key, value in updated_data.items():
                if hasattr(figure, key):
                    setattr(figure, key, value)
            
            return figure
        return None
        
    def delete_figure(self, figure_id: str) -> bool:
        """
        Remove a figure from the registry.
        
        Args:
            figure_id: Figure identifier
            
        Returns:
            True if figure was deleted, False otherwise
        """
        if figure_id in self.figures:
            del self.figures[figure_id]
            return True
        return False
        
    def extract_figures(self, document_content: str) -> List[Figure]:
        """
        Extract all figures from document content.
        
        Args:
            document_content: Document content
            
        Returns:
            List of extracted Figure objects
        """
        figures = []
        
        # Extract image figures
        # Format: ![Figure title](path/to/image)
        image_pattern = r'!\[(.*?)\]\((.*?)\)\s*\n\s*\*\*(Figure\s+\d+|\w+)\**\s*:\s*(.*?)$'
        for match in re.finditer(image_pattern, document_content, re.MULTILINE):
            title = match.group(1)
            path = match.group(2)
            number = match.group(3)
            caption = match.group(4)
            
            figure = Figure(
                id=f"fig-{self.next_id}",
                type="image",
                title=title,
                caption=caption,
                content=path,
                number=number
            )
            self.next_id += 1
            figures.append(figure)
        
        # Extract diagram figures
        # Format: ```mermaid ... ```
        diagram_pattern = r'```(mermaid|flowchart|sequence|class)\n(.*?)```\s*\n\s*\*\*(Figure\s+\d+|\w+)\**\s*:\s*(.*?)$'
        for match in re.finditer(diagram_pattern, document_content, re.MULTILINE | re.DOTALL):
            diagram_type = match.group(1)
            content = match.group(2)
            number = match.group(3)
            caption = match.group(4)
            
            figure = Figure(
                id=f"fig-{self.next_id}",
                type="diagram",
                title=caption,  # Use caption as title for diagrams
                caption=caption,
                content=content,
                number=number,
                parameters={"diagram_type": diagram_type}
            )
            self.next_id += 1
            figures.append(figure)
        
        # Extract table figures
        # Look for markdown tables followed by a caption
        table_pattern = r'(\|.*?\|\n\|[-:|\s]+\|\n(?:\|.*?\|\n)+)\s*\n\s*\*\*(Table\s+\d+|\w+)\**\s*:\s*(.*?)$'
        for match in re.finditer(table_pattern, document_content, re.MULTILINE | re.DOTALL):
            content = match.group(1)
            number = match.group(2)
            caption = match.group(3)
            
            figure = Figure(
                id=f"fig-{self.next_id}",
                type="table",
                title=caption,  # Use caption as title for tables
                caption=caption,
                content=content,
                number=number
            )
            self.next_id += 1
            figures.append(figure)
        
        # Extract equation figures
        # Format: $$...$$
        equation_pattern = r'\$\$(.*?)\$\$\s*\n\s*\*\*(Equation\s+\d+|\w+)\**\s*:\s*(.*?)$'
        for match in re.finditer(equation_pattern, document_content, re.MULTILINE | re.DOTALL):
            content = match.group(1)
            number = match.group(2)
            caption = match.group(3)
            
            figure = Figure(
                id=f"fig-{self.next_id}",
                type="equation",
                title=caption,  # Use caption as title for equations
                caption=caption,
                content=content,
                number=number
            )
            self.next_id += 1
            figures.append(figure)
            
        return figures
        
    def number_figures(self, figures: List[Figure]) -> List[Figure]:
        """
        Apply sequential numbering to figures.
        
        Args:
            figures: List of figures
            
        Returns:
            Figures with sequential numbers
        """
        figure_types = {
            "chart": "Figure",
            "diagram": "Figure",
            "image": "Figure",
            "table": "Table",
            "equation": "Equation"
        }
        
        # Group figures by type
        typed_figures: Dict[str, List[Figure]] = {}
        for fig in figures:
            fig_type = fig.type
            if fig_type not in typed_figures:
                typed_figures[fig_type] = []
            typed_figures[fig_type].append(fig)
            
        # Apply numbers by type
        numbered_figures = []
        for fig_type, figs in typed_figures.items():
            prefix = figure_types.get(fig_type, "Figure")
            for i, fig in enumerate(figs, 1):
                fig.number = f"{prefix} {i}"
                numbered_figures.append(fig)
                
        return numbered_figures
        
    def insert_figure(self, document_content: str, figure: Figure, placement: Optional[str] = None) -> str:
        """
        Insert a figure into document content.
        
        Args:
            document_content: Document content
            figure: Figure data
            placement: Placement instruction
            
        Returns:
            Document with inserted figure
        """
        # Convert figure to markdown representation
        figure_markdown = figure.to_markdown()
        
        # Use figure's placement if not explicitly provided
        placement = placement or figure.placement
        
        if placement:
            # Place figure at specified location
            return self._place_figure(document_content, figure_markdown, placement)
        else:
            # Default placement after paragraph mentioning the figure
            reference_pattern = f"\\[{figure.id}\\]"
            match = re.search(reference_pattern, document_content)
            
            if match:
                # Find the end of the paragraph containing the reference
                paragraph_end = document_content.find("\n\n", match.end())
                if paragraph_end == -1:
                    paragraph_end = len(document_content)
                    
                # Insert after paragraph
                return (
                    document_content[:paragraph_end] + 
                    "\n\n" + figure_markdown + "\n\n" + 
                    document_content[paragraph_end:]
                )
            else:
                # If no reference found, append to the end
                return document_content + "\n\n" + figure_markdown
                
    def _place_figure(self, document_content: str, figure_markdown: str, placement: str) -> str:
        """
        Place figure according to placement instruction.
        
        Args:
            document_content: Document content
            figure_markdown: Markdown representation of figure
            placement: Placement instruction
            
        Returns:
            Document with placed figure
        """
        if placement == "here":
            # Use a placeholder if it exists
            placeholder = "[FIGURE_PLACEHOLDER]"
            if placeholder in document_content:
                return document_content.replace(placeholder, figure_markdown, 1)
                
        elif placement == "top":
            # Place at the top of the document, after title/abstract
            lines = document_content.split("\n")
            # Find the first heading
            for i, line in enumerate(lines):
                if re.match(r"^# ", line):
                    # Insert after the first heading and a blank line
                    return "\n".join(lines[:i+2] + ["", figure_markdown] + lines[i+2:])
                    
        elif placement == "bottom":
            # Place at the end of the document
            return document_content + "\n\n" + figure_markdown
            
        elif placement.startswith("section:"):
            # Place after specific section heading
            section_name = placement.split(":", 1)[1]
            section_pattern = f"^# {section_name}"
            match = re.search(section_pattern, document_content, re.MULTILINE)
            
            if match:
                section_end = document_content.find("\n# ", match.end())
                if section_end == -1:
                    section_end = len(document_content)
                    
                # Insert at the end of the section
                return (
                    document_content[:section_end] + 
                    "\n\n" + figure_markdown + 
                    document_content[section_end:]
                )
                
        # Default to appending at the end
        return document_content + "\n\n" + figure_markdown


class FigureGenerator:
    """Generates various types of figures and visualizations."""
    
    def __init__(self):
        """Initialize figure generator."""
        self.generators = {
            "chart": self.generate_chart,
            "diagram": self.generate_diagram,
            "image": self.generate_image,
            "ai_image": self.generate_ai_image,
            "table": self.generate_table,
            "equation": self.generate_equation
        }
        
    def generate(self, figure_type: str, data: Dict[str, Any], parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Generate a figure of the specified type.
        
        Args:
            figure_type: Type of figure to generate
            data: Data needed for figure generation
            parameters: Generation parameters
            
        Returns:
            Generated figure data
        """
        generator = self.generators.get(figure_type)
        if generator:
            return generator(data, parameters)
        else:
            raise ValueError(f"Unsupported figure type: {figure_type}")
            
    def generate_chart(self, data: Union[Dict[str, Any], ChartData], parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Generate a chart or graph.
        
        Args:
            data: Chart data (either dict or ChartData)
            parameters: Chart parameters
            
        Returns:
            Generated chart Figure
        """
        # Default parameters
        params = {
            "width": 600,
            "height": 400,
            "theme": "default"
        }
        if parameters:
            params.update(parameters)
            
        # Convert dict to ChartData if needed
        if isinstance(data, dict):
            chart_data = ChartData(
                chart_type=data.get("chart_type", "bar"),
                title=data.get("title", ""),
                labels=data.get("labels", []),
                datasets=data.get("datasets", []),
                sections=data.get("sections", [])
            )
        else:
            chart_data = data
            
        # Generate chart content based on type
        if chart_data.chart_type == "bar":
            chart_content = self._generate_bar_chart(chart_data, params)
        elif chart_data.chart_type == "line":
            chart_content = self._generate_line_chart(chart_data, params)
        elif chart_data.chart_type == "pie":
            chart_content = self._generate_pie_chart(chart_data, params)
        else:
            chart_content = f"Unsupported chart type: {chart_data.chart_type}"
            
        return Figure(
            id=f"fig-chart-{uuid.uuid4().hex[:8]}",
            type="chart",
            title=chart_data.title,
            caption=f"{chart_data.title}: A {chart_data.chart_type} chart showing data relationships.",
            content=chart_content,
            parameters=params
        )
        
    def generate_diagram(self, 
                         data: Union[Dict[str, Any], DiagramData], 
                         parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Generate a diagram using specified format.
        
        Args:
            data: Diagram data (either dict or DiagramData)
            parameters: Diagram parameters
            
        Returns:
            Generated diagram Figure
        """
        # Default parameters
        params = {
            "theme": "default",
            "direction": "TB"  # Top to Bottom
        }
        if parameters:
            params.update(parameters)
            
        # Convert dict to DiagramData if needed
        if isinstance(data, dict):
            diagram_data = DiagramData(
                diagram_type=data.get("diagram_type", "flowchart"),
                content=data.get("content", ""),
                title=data.get("title", ""),
                direction=data.get("direction", "TB"),
                theme=data.get("theme", "default")
            )
        else:
            diagram_data = data
            
        return Figure(
            id=f"fig-diagram-{uuid.uuid4().hex[:8]}",
            type="diagram",
            title=diagram_data.title,
            caption=f"{diagram_data.title}: A {diagram_data.diagram_type} diagram illustrating the structure or process.",
            content=diagram_data.content,
            parameters={
                "diagram_type": diagram_data.diagram_type,
                "direction": diagram_data.direction,
                "theme": diagram_data.theme
            }
        )
        
    def generate_image(self, 
                      data: Union[Dict[str, Any], ImageData], 
                      parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Include an existing image.
        
        Args:
            data: Image data (either dict or ImageData)
            parameters: Image parameters
            
        Returns:
            Generated image Figure
        """
        # Default parameters
        params = {
            "width": 600,
            "height": 400
        }
        if parameters:
            params.update(parameters)
            
        # Convert dict to ImageData if needed
        if isinstance(data, dict):
            image_data = ImageData(
                path=data.get("path", ""),
                title=data.get("title", ""),
                description=data.get("description", ""),
                width=data.get("width", 600),
                height=data.get("height", 400),
                alt_text=data.get("alt_text", "")
            )
        else:
            image_data = data
            
        return Figure(
            id=f"fig-image-{uuid.uuid4().hex[:8]}",
            type="image",
            title=image_data.title,
            caption=image_data.description or image_data.title,
            content=image_data.path,
            parameters={
                "width": image_data.width,
                "height": image_data.height,
                "alt_text": image_data.alt_text or image_data.title
            }
        )
        
    def generate_ai_image(self, 
                          data: Union[Dict[str, Any], AIImageData], 
                          parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Generate an image using AI based on description.
        
        Args:
            data: AI image data (either dict or AIImageData)
            parameters: Generation parameters
            
        Returns:
            Generated AI image Figure
        """
        # Default parameters
        params = {
            "width": 512,
            "height": 512,
            "style": "realistic"
        }
        if parameters:
            params.update(parameters)
            
        # Convert dict to AIImageData if needed
        if isinstance(data, dict):
            ai_image_data = AIImageData(
                description=data.get("description", ""),
                title=data.get("title", ""),
                style=data.get("style", "realistic"),
                width=data.get("width", 512),
                height=data.get("height", 512)
            )
        else:
            ai_image_data = data
            
        # This would call an AI image generation service
        # For now, return a placeholder
        image_path = f"generated_image_{ai_image_data.title.lower().replace(' ', '_')}.png"
            
        return Figure(
            id=f"fig-ai-image-{uuid.uuid4().hex[:8]}",
            type="image",
            title=ai_image_data.title,
            caption=ai_image_data.description,
            content=image_path,
            parameters={
                "width": ai_image_data.width,
                "height": ai_image_data.height,
                "style": ai_image_data.style,
                "generated": True
            }
        )
        
    def generate_table(self, 
                       data: Union[Dict[str, Any], TableData], 
                       parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Generate a formatted table.
        
        Args:
            data: Table data (either dict or TableData)
            parameters: Table parameters
            
        Returns:
            Generated table Figure
        """
        # Default parameters
        params = {
            "header": True,
            "alignment": "left"
        }
        if parameters:
            params.update(parameters)
            
        # Convert dict to TableData if needed
        if isinstance(data, dict):
            table_data = TableData(
                headers=data.get("headers", []),
                rows=data.get("rows", []),
                title=data.get("title", ""),
                alignment=data.get("alignment", "left"),
                has_header=data.get("has_header", True)
            )
        else:
            table_data = data
            
        # Generate markdown table
        table_content = self._generate_markdown_table(table_data, params)
            
        return Figure(
            id=f"fig-table-{uuid.uuid4().hex[:8]}",
            type="table",
            title=table_data.title,
            caption=f"{table_data.title}: Table summarizing key data points.",
            content=table_content,
            parameters={
                "has_header": table_data.has_header,
                "alignment": table_data.alignment
            }
        )
        
    def generate_equation(self, 
                          data: Union[Dict[str, Any], EquationData], 
                          parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Generate a formatted mathematical equation.
        
        Args:
            data: Equation data (either dict or EquationData)
            parameters: Equation parameters
            
        Returns:
            Generated equation Figure
        """
        # Default parameters
        params = {
            "numbered": True,
            "alignment": "center"
        }
        if parameters:
            params.update(parameters)
            
        # Convert dict to EquationData if needed
        if isinstance(data, dict):
            equation_data = EquationData(
                content=data.get("content", ""),
                title=data.get("title", ""),
                numbered=data.get("numbered", True),
                alignment=data.get("alignment", "center")
            )
        else:
            equation_data = data
            
        return Figure(
            id=f"fig-equation-{uuid.uuid4().hex[:8]}",
            type="equation",
            title=equation_data.title,
            caption=f"{equation_data.title}: Mathematical representation of the relationship.",
            content=equation_data.content,
            parameters={
                "numbered": equation_data.numbered,
                "alignment": equation_data.alignment
            }
        )
        
    def _generate_bar_chart(self, data: ChartData, params: Dict[str, Any]) -> str:
        """Generate a bar chart using mermaid."""
        chart = "```mermaid\nbar\n"
        chart += f"    title {data.title}\n"
        
        # Add x-axis
        chart += "    x-axis\n"
        for label in data.labels:
            chart += f"        \"{label}\"\n"
            
        # Add y-axis
        chart += "    y-axis\n"
        
        # Add datasets
        for dataset in data.datasets:
            chart += f"    {dataset.get('name', 'Dataset')}\n"
            for value in dataset.get("values", []):
                chart += f"        {value}\n"
                
        chart += "```"
        return chart
        
    def _generate_line_chart(self, data: ChartData, params: Dict[str, Any]) -> str:
        """Generate a line chart using mermaid."""
        chart = "```mermaid\nline\n"
        chart += f"    title {data.title}\n"
        
        # Add x-axis
        chart += "    x-axis\n"
        for label in data.labels:
            chart += f"        \"{label}\"\n"
            
        # Add datasets
        for dataset in data.datasets:
            chart += f"    {dataset.get('name', 'Dataset')}\n"
            for value in dataset.get("values", []):
                chart += f"        {value}\n"
                
        chart += "```"
        return chart
        
    def _generate_pie_chart(self, data: ChartData, params: Dict[str, Any]) -> str:
        """Generate a pie chart using mermaid."""
        chart = "```mermaid\npie\n"
        chart += f"    title {data.title}\n"
        
        # Add sections
        for section in data.sections:
            chart += f"    \"{section.get('name', 'Section')}\" : {section.get('value', 0)}\n"
                
        chart += "```"
        return chart
        
    def _generate_markdown_table(self, data: TableData, params: Dict[str, Any]) -> str:
        """Generate a markdown table from data."""
        table = ""
        
        # Add headers if requested
        if data.has_header and data.headers:
            table += "| " + " | ".join(data.headers) + " |\n"
            
            # Add alignment row
            alignment = data.alignment
            if alignment == "left":
                align_row = "|:" + "----|:" * (len(data.headers) - 1) + "----:|"
            elif alignment == "center":
                align_row = "|:" + "----:|:" * (len(data.headers) - 1) + "----:|"
            elif alignment == "right":
                align_row = "|:" + "----:|:" * (len(data.headers) - 1) + "----:|"
            table += align_row + "\n"
            
        # Add rows
        for row in data.rows:
            table += "| " + " | ".join(str(cell) for cell in row) + " |\n"
            
        return table


class FigureReferenceManager:
    """Manages references to figures within text."""
    
    def __init__(self):
        """Initialize reference manager."""
        self.references: Dict[str, FigureReference] = {}
        
    def create_reference(self, figure_id: str, context: Optional[str] = None) -> str:
        """
        Create a reference to a figure.
        
        Args:
            figure_id: Figure identifier
            context: Context where reference is used
            
        Returns:
            Formatted figure reference
        """
        # Create a markdown reference that can be updated later
        ref = FigureReference(figure_id=figure_id, context=context or "")
        self.references[figure_id] = ref
        return f"[{figure_id}]"
        
    def update_references(self, document_content: str, numbered_figures: List[Figure]) -> str:
        """
        Update figure references with proper numbers.
        
        Args:
            document_content: Document content
            numbered_figures: Figures with assigned numbers
            
        Returns:
            Document with updated references
        """
        updated_content = document_content
        
        # Create a mapping of figure IDs to numbers
        figure_numbers = {fig.id: fig.number for fig in numbered_figures}
        
        # Replace all references with proper numbers
        for fig_id, number in figure_numbers.items():
            # Match reference pattern [fig-X]
            pattern = f"\\[{fig_id}\\]"
            replacement = f"[{number}]"
            updated_content = re.sub(pattern, replacement, updated_content)
            
        return updated_content
        
    def extract_references(self, document_content: str) -> List[FigureReference]:
        """
        Extract all figure references from document.
        
        Args:
            document_content: Document content
            
        Returns:
            List of FigureReference objects
        """
        references = []
        
        # Find all figure references [fig-X]
        reference_pattern = r"\[(fig-[^\]]+)\]"
        for match in re.finditer(reference_pattern, document_content):
            figure_id = match.group(1)
            references.append(FigureReference(
                figure_id=figure_id,
                position=match.start(),
                context=self._extract_context(document_content, match.start())
            ))
            
        return references
        
    def _extract_context(self, document_content: str, position: int, context_size: int = 100) -> str:
        """Extract text context around a reference."""
        start = max(0, position - context_size // 2)
        end = min(len(document_content), position + context_size // 2)
        return document_content[start:end]


class FigureCaptioning:
    """Manages captions for figures."""
    
    def generate_caption(self, figure_type: str, content: Dict[str, Any], context: Optional[str] = None) -> str:
        """
        Generate a descriptive caption for a figure.
        
        Args:
            figure_type: Type of figure
            content: Figure content/data
            context: Document context
            
        Returns:
            Generated caption
        """
        # This would use NLG or templates to generate appropriate captions
        # For now, use simple templates
        if figure_type == "chart":
            chart_type = content.get("chart_type", "")
            title = content.get("title", "")
            return f"{title}: A {chart_type} chart showing the relationship between variables."
            
        elif figure_type == "diagram":
            diagram_type = content.get("diagram_type", "")
            title = content.get("title", "")
            return f"{title}: A {diagram_type} diagram illustrating the structure or process."
            
        elif figure_type == "image":
            title = content.get("title", "")
            description = content.get("description", "")
            return f"{title}: {description}"
            
        elif figure_type == "table":
            title = content.get("title", "")
            return f"{title}: Table summarizing key data points."
            
        elif figure_type == "equation":
            title = content.get("title", "")
            return f"{title}: Mathematical representation of the relationship."
            
        return "Caption not available."
        
    def format_caption(self, caption: str, figure_number: Optional[str] = None, style: str = "default") -> str:
        """
        Format a caption according to style guidelines.
        
        Args:
            caption: Raw caption text
            figure_number: Figure number
            style: Caption style
            
        Returns:
            Formatted caption
        """
        if style == "apa":
            if figure_number:
                return f"*{figure_number}*. {caption}"
            else:
                return f"*Figure*. {caption}"
                
        elif style == "mla":
            if figure_number:
                return f"{figure_number}. {caption}"
            else:
                return f"Figure. {caption}"
                
        else:  # default
            if figure_number:
                return f"**{figure_number}**: {caption}"
            else:
                return f"**Figure**: {caption}"


class FigureListGenerator:
    """Generates list of figures for document front matter."""
    
    def generate(self, figures: List[Figure]) -> str:
        """
        Generate a formatted list of figures.
        
        Args:
            figures: List of figure dictionaries
            
        Returns:
            Formatted list of figures
        """
        # Group figures by type
        figure_types: Dict[str, List[Figure]] = {}
        for fig in figures:
            fig_type = fig.type
            if fig_type not in figure_types:
                figure_types[fig_type] = []
            figure_types[fig_type].append(fig)
            
        # Generate list sections for each type
        sections = []
        
        # Add tables if present
        if "table" in figure_types:
            sections.append(self._generate_table_list(figure_types["table"]))
            
        # Add figures (charts, diagrams, images)
        figure_list = []
        for fig_type in ["chart", "diagram", "image"]:
            if fig_type in figure_types:
                figure_list.extend(figure_types[fig_type])
        if figure_list:
            sections.append(self._generate_figure_list(figure_list))
            
        # Add equations if present
        if "equation" in figure_types:
            sections.append(self._generate_equation_list(figure_types["equation"]))
            
        return "\n\n".join(sections)
        
    def _generate_table_list(self, tables: List[Figure]) -> str:
        """Generate list of tables."""
        lines = ["# List of Tables", ""]
        
        for table in sorted(tables, key=lambda t: t.number or ""):
            number = (table.number or "").replace("Table ", "") if table.number else ""
            title = table.title
            caption = table.caption
            page = table.metadata.get("page", "")
            
            # Create table entry with page number
            if page:
                lines.append(f"Table {number}: {title} - {caption} ..... {page}")
            else:
                lines.append(f"Table {number}: {title} - {caption}")
                
        return "\n".join(lines)
        
    def _generate_figure_list(self, figures: List[Figure]) -> str:
        """Generate list of figures."""
        lines = ["# List of Figures", ""]
        
        for figure in sorted(figures, key=lambda f: f.number or ""):
            number = (figure.number or "").replace("Figure ", "") if figure.number else ""
            title = figure.title
            caption = figure.caption
            page = figure.metadata.get("page", "")
            
            # Create figure entry with page number
            if page:
                lines.append(f"Figure {number}: {title} - {caption} ..... {page}")
            else:
                lines.append(f"Figure {number}: {title} - {caption}")
                
        return "\n".join(lines)
        
    def _generate_equation_list(self, equations: List[Figure]) -> str:
        """Generate list of equations."""
        lines = ["# List of Equations", ""]
        
        for equation in sorted(equations, key=lambda e: e.number or ""):
            number = (equation.number or "").replace("Equation ", "") if equation.number else ""
            title = equation.title
            page = equation.metadata.get("page", "")
            
            # Create equation entry with page number
            if page:
                lines.append(f"Equation {number}: {title} ..... {page}")
            else:
                lines.append(f"Equation {number}: {title}")
                
        return "\n".join(lines)


# -----------------------------------------------------------------------------
# Figure Integration Service
# -----------------------------------------------------------------------------

class FigureService(Service):
    """Main service for managing figures and images in documents."""
    
    def __init__(self, service_id: Optional[str] = None, name: Optional[str] = None, 
                 description: Optional[str] = None):
        """
        Initialize figure integration service.
        
        Args:
            service_id: Optional service ID
            name: Optional service name
            description: Optional service description
        """
        super().__init__(service_id, name or "FigureService", 
                        description or "Manages figures and images in documents")
        self.figure_manager = FigureManager()
        self.figure_generator = FigureGenerator()
        self.reference_manager = FigureReferenceManager()
        self.caption_manager = FigureCaptioning()
        self.list_generator = FigureListGenerator()
        
    def initialize(self, context_manager: ContextManager) -> bool:
        """
        Initialize the service with the context manager.
        
        Args:
            context_manager: ContextManager instance
            
        Returns:
            True if initialization successful
        """
        # Initialize figure system storage in context
        if "figure_system" not in context_manager.context:
            context_manager.update("figure_system", {
                "figures": {},
                "references": {},
                "figure_list": None
            })
        
        return super().initialize(context_manager)
        
    def register_figure(self, figure_data: Dict[str, Any]) -> str:
        """
        Register a figure in the document.
        
        Args:
            figure_data: Figure metadata containing:
                - type: Type of figure (chart, diagram, image, table, equation)
                - title: Figure title
                - caption: Figure caption
                - source: Source data or reference
                - placement: Preferred placement in document
                - size: Size parameters
                
        Returns:
            Unique figure identifier
        """
        return self.figure_manager.add_figure(figure_data)
        
    def generate_figure(self, figure_type: str, data: Dict[str, Any], parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Generate a figure based on provided data.
        
        Args:
            figure_type: Type of figure to generate
            data: Data needed for figure generation
            parameters: Generation parameters
            
        Returns:
            Generated figure data including ID and markdown representation
        """
        figure = self.figure_generator.generate(figure_type, data, parameters)
        figure_id = self.figure_manager.add_figure(figure)
        return self.figure_manager.get_figure(figure_id)
        
    def generate_chart(self, chart_type: str, data: Dict[str, Any], title: str, caption: str, 
                       parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Generate a chart or graph.
        
        Args:
            chart_type: Type of chart (bar, line, scatter, pie, etc.)
            data: Chart data
            title: Chart title
            caption: Chart caption
            parameters: Chart parameters
            
        Returns:
            Generated chart data
        """
        chart_data = {
            "chart_type": chart_type,
            "title": title,
            "labels": data.get("labels", []),
            "datasets": data.get("datasets", []),
            "sections": data.get("sections", [])
        }
        
        figure = self.figure_generator.generate_chart(chart_data, parameters)
        figure.caption = caption or figure.caption
        figure_id = self.figure_manager.add_figure(figure)
        return self.figure_manager.get_figure(figure_id)
        
    def generate_diagram(self, diagram_type: str, content: str, title: str, caption: str, 
                         parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Generate a diagram using specified format.
        
        Args:
            diagram_type: Type of diagram (flowchart, sequence, class, etc.)
            content: Diagram definition
            title: Diagram title
            caption: Diagram caption
            parameters: Diagram parameters
            
        Returns:
            Generated diagram data
        """
        diagram_data = {
            "diagram_type": diagram_type,
            "content": content,
            "title": title
        }
        
        figure = self.figure_generator.generate_diagram(diagram_data, parameters)
        figure.caption = caption or figure.caption
        figure_id = self.figure_manager.add_figure(figure)
        return self.figure_manager.get_figure(figure_id)
        
    def generate_ai_image(self, description: str, title: str, caption: str, 
                          parameters: Optional[Dict[str, Any]] = None) -> Figure:
        """
        Generate an image using AI based on description.
        
        Args:
            description: Image description for AI generation
            title: Image title
            caption: Image caption
            parameters: Generation parameters
            
        Returns:
            Generated image data
        """
        ai_image_data = {
            "description": description,
            "title": title
        }
        
        figure = self.figure_generator.generate_ai_image(ai_image_data, parameters)
        figure.caption = caption or figure.caption
        figure_id = self.figure_manager.add_figure(figure)
        return self.figure_manager.get_figure(figure_id)
        
    def create_figure_reference(self, figure_id: str, context: Optional[str] = None) -> str:
        """
        Create a reference to a figure for insertion in text.
        
        Args:
            figure_id: Figure identifier
            context: Context where reference is used
            
        Returns:
            Formatted figure reference
        """
        return self.reference_manager.create_reference(figure_id, context)
        
    def insert_figure(self, document_content: str, figure_id: str, placement: Optional[str] = None) -> str:
        """
        Insert a figure into document content.
        
        Args:
            document_content: Document content
            figure_id: Figure identifier
            placement: Placement instruction
            
        Returns:
            Document content with inserted figure
        """
        figure = self.figure_manager.get_figure(figure_id)
        if not figure:
            logging.warning(f"Figure with ID {figure_id} not found")
            return document_content
            
        return self.figure_manager.insert_figure(document_content, figure, placement)
        
    def generate_figure_list(self, document_content: str) -> str:
        """
        Generate a list of figures from document content.
        
        Args:
            document_content: Document content
            
        Returns:
            Formatted list of figures
        """
        figures = self.figure_manager.extract_figures(document_content)
        return self.list_generator.generate(figures)
        
    def update_figure_numbers(self, document_content: str) -> str:
        """
        Update figure numbers throughout document.
        
        Args:
            document_content: Document content
            
        Returns:
            Document with updated figure numbers
        """
        figures = self.figure_manager.extract_figures(document_content)
        numbered_figures = self.figure_manager.number_figures(figures)
        return self.reference_manager.update_references(document_content, numbered_figures)
        
    def assess_visual_content_relevance(self, figure_id: str, document_content: str) -> Dict[str, Any]:
        """
        Assess the relevance of a figure to the document content.
        
        Args:
            figure_id: Figure identifier
            document_content: Document content
            
        Returns:
            Assessment results including relevance score and suggestions
        """
        figure = self.figure_manager.get_figure(figure_id)
        if not figure:
            return {
                "relevance_score": 0,
                "message": f"Figure with ID {figure_id} not found",
                "suggestions": []
            }
            
        # Extract references to this figure
        references = self.reference_manager.extract_references(document_content)
        fig_references = [ref for ref in references if ref.figure_id == figure_id]
        
        # Simple relevance assessment
        if not fig_references:
            return {
                "relevance_score": 0.2,
                "message": "Figure is not referenced in the document",
                "suggestions": ["Add a reference to this figure in the text"]
            }
            
        # In a real implementation, this would analyze the content more deeply
        # For now, use a simple heuristic based on reference count
        relevance_score = min(1.0, 0.5 + (len(fig_references) * 0.1))
        
        return {
            "relevance_score": relevance_score,
            "message": f"Figure has {len(fig_references)} references",
            "suggestions": []
        }
        
    def optimize_figure_placement(self, document_content: str) -> str:
        """
        Optimize the placement of figures in the document.
        
        Args:
            document_content: Document content
            
        Returns:
            Document content with optimized figure placement
        """
        # Extract all figures and references
        figures = self.figure_manager.extract_figures(document_content)
        references = self.reference_manager.extract_references(document_content)
        
        # Group references by figure ID
        ref_map = {}
        for ref in references:
            if ref.figure_id not in ref_map:
                ref_map[ref.figure_id] = []
            ref_map[ref.figure_id].append(ref)
            
        # For each figure, find the best placement
        updated_content = document_content
        for figure in figures:
            # Skip figures with no references
            if figure.id not in ref_map:
                continue
                
            # Find the first reference position
            refs = sorted(ref_map[figure.id], key=lambda r: r.position)
            first_ref_pos = refs[0].position
            
            # Find the paragraph end after the first reference
            paragraph_end = updated_content.find("\n\n", first_ref_pos)
            if paragraph_end == -1:
                paragraph_end = len(updated_content)
                
            # Create figure markdown
            figure_markdown = figure.to_markdown()
            
            # Remove existing figure from document
            updated_content = re.sub(
                re.escape(figure_markdown), 
                "", 
                updated_content
            )
            
            # Insert after the paragraph containing the first reference
            updated_content = (
                updated_content[:paragraph_end] + 
                "\n\n" + figure_markdown + "\n\n" + 
                updated_content[paragraph_end:]
            )
            
        return updated_content


# -----------------------------------------------------------------------------
# Pipeline Integration
# -----------------------------------------------------------------------------

def integrate_with_pipeline(pipeline, context_manager: ContextManager) -> None:
    """
    Integrate figure system with the content generation pipeline.
    
    Args:
        pipeline: Pipeline instance
        context_manager: ContextManager instance
    """
    # Create figure service
    figure_service = FigureService()
    
    # Initialize with context
    figure_service.initialize(context_manager)
    
    # Register callbacks for relevant pipeline phases
    
    def planning_callback(phase, progress, data):
        """Callback for planning phase to identify potential figures."""
        if phase == "planning" and progress >= 0.8:
            # Get topic information from context
            topic = context_manager.get("topic", {})
            title = topic.get("title", "Untitled Document")
            
            # Get research data that might contain visual elements
            research_data = context_manager.get("research_data", {})
            
            # Identify potential figures from research
            potential_figures = []
            
            # In a real implementation, this would analyze research data
            # For demonstration, just log the potential
            logging.info(f"Planning phase: Identified potential figures for topic '{title}'")
            
            # Store in context
            fig_system = context_manager.get("figure_system", {})
            fig_system["potential_figures"] = potential_figures
            context_manager.update("figure_system", fig_system)
    
    def writing_callback(phase, progress, data):
        """Callback for writing phase to insert figure placeholders."""
        if phase == "writing" and progress >= 0.4:
            # Get current section
            current_section = data.get("current_section", "")
            
            # In a real implementation, this would insert figure placeholders
            # at appropriate positions in the text
            logging.info(f"Writing phase: Inserting figure placeholders for section '{current_section}'")
    
    def enhancement_callback(phase, progress, data):
        """Callback for enhancement phase to generate and insert figures."""
        if phase == "enhancement" and progress >= 0.3:
            # Get current document
            document_content = context_manager.get("document_content", "")
            
            if document_content:
                # Extract figures mentioned in text but not yet generated
                references = figure_service.reference_manager.extract_references(document_content)
                
                # Generate figures as needed
                for ref in references:
                    if not figure_service.figure_manager.get_figure(ref.figure_id):
                        # In a real implementation, this would generate appropriate figures
                        logging.info(f"Enhancement phase: Need to generate figure for reference {ref.figure_id}")
                
                # Update figure numbers
                numbered_content = figure_service.update_figure_numbers(document_content)
                
                # Optimize figure placement
                optimized_content = figure_service.optimize_figure_placement(numbered_content)
                
                # Update document in context
                context_manager.update("document_content", optimized_content)
                
                # Generate list of figures
                figure_list = figure_service.generate_figure_list(optimized_content)
                
                # Store figure list in context
                fig_system = context_manager.get("figure_system", {})
                fig_system["figure_list"] = figure_list
                context_manager.update("figure_system", fig_system)
    
    def validation_callback(phase, progress, data):
        """Callback for validation phase to validate figures."""
        if phase == "validation" and progress >= 0.5:
            # Get current document
            document_content = context_manager.get("document_content", "")
            
            if document_content:
                # Extract all figures
                figures = figure_service.figure_manager.extract_figures(document_content)
                
                # Validate figure references
                references = figure_service.reference_manager.extract_references(document_content)
                
                # Check for unreferenced figures
                figure_ids = {fig.id for fig in figures}
                referenced_ids = {ref.figure_id for ref in references}
                unreferenced = figure_ids - referenced_ids
                
                # Check for references to non-existent figures
                nonexistent = referenced_ids - figure_ids
                
                # Store validation results in context
                fig_system = context_manager.get("figure_system", {})
                fig_system["validation"] = {
                    "figures_count": len(figures),
                    "references_count": len(references),
                    "unreferenced_figures": list(unreferenced),
                    "nonexistent_references": list(nonexistent),
                    "valid": len(unreferenced) == 0 and len(nonexistent) == 0
                }
                context_manager.update("figure_system", fig_system)
                
                # Update data with figure validation status
                data["figures_valid"] = len(unreferenced) == 0 and len(nonexistent) == 0
                data["figure_issues"] = [
                    {"type": "unreferenced", "figures": list(unreferenced)},
                    {"type": "nonexistent", "references": list(nonexistent)}
                ]
    
    # Register callbacks with pipeline
    pipeline.add_callback("planning", planning_callback)
    pipeline.add_callback("writing", writing_callback) 
    pipeline.add_callback("enhancement", enhancement_callback)
    pipeline.add_callback("validation", validation_callback)


# -----------------------------------------------------------------------------
# Document Structure System Integration
# -----------------------------------------------------------------------------

def integrate_with_document_structure(document_service, figure_service):
    """
    Integrate figure system with document structure system.
    
    Args:
        document_service: DocumentStructureService instance
        figure_service: FigureService instance
    """
    # Register document structure cross-reference handler
    original_process_cross_refs = document_service.process_cross_references
    
    def enhanced_process_cross_refs(document_content):
        """Enhanced cross-reference processor that handles figure references."""
        # First, process regular document cross-references
        content = original_process_cross_refs(document_content)
        
        # Then, process figure cross-references
        figures = figure_service.figure_manager.extract_figures(content)
        numbered_figures = figure_service.figure_manager.number_figures(figures)
        
        # Register figures with document cross-reference manager
        for figure in numbered_figures:
            document_service.cross_reference_manager.register_reference(
                "figure", figure.id, figure.title, figure.number
            )
            
        # Update figure references
        return figure_service.reference_manager.update_references(content, numbered_figures)
    
    # Replace the original method with our enhanced version
    document_service.process_cross_references = enhanced_process_cross_refs
    
    # Add figure list to TOC generation
    original_generate_toc = document_service.generate_toc
    
    def enhanced_generate_toc(document_content, max_depth=3, include_numbers=True):
        """Enhanced TOC generator that includes list of figures."""
        # Generate standard TOC
        toc = original_generate_toc(document_content, max_depth, include_numbers)
        
        # Check if there are figures
        figures = figure_service.figure_manager.extract_figures(document_content)
        if figures:
            # Add a link to the list of figures if present
            toc += "\n\n* [List of Figures](#list-of-figures)"
            
        return toc
    
    # Replace the original method with our enhanced version
    document_service.generate_toc = enhanced_generate_toc