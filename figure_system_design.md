# Figure and Image Integration System

## Overview

The Figure and Image Integration System enables the automatic generation, management, and integration of visual elements in research documents. It supports various types of figures, diagrams, and images, ensuring they are properly formatted, numbered, referenced, and integrated within the document structure.

## System Architecture

```mermaid
graph TD
    FIS[Figure Integration Service]
    
    subgraph Core Components
        FM[Figure Manager]
        FG[Figure Generator]
        FR[Figure Reference Manager]
        FC[Figure Captioning]
        FL[Figure List Generator]
    end
    
    subgraph Figure Types
        CH[Charts & Graphs]
        DG[Diagrams]
        IM[Images]
        TB[Tables]
        EQ[Equations]
    end
    
    subgraph Services
        DV[Data Visualization]
        AI[AI Image Generation]
        MP[Mermaid Processor]
        CR[Chart Renderer]
        IG[Image Gateway]
    end
    
    FIS --> FM
    FIS --> FG
    FIS --> FR
    FIS --> FC
    FIS --> FL
    
    FG --> CH
    FG --> DG
    FG --> IM
    FG --> TB
    FG --> EQ
    
    CH <--> DV
    CH <--> CR
    DG <--> MP
    IM <--> AI
    IM <--> IG
```

## Figure Integration Service API

```python
class FigureIntegrationService:
    """Main service for managing figures and images in documents."""
    
    def __init__(self):
        """Initialize figure integration service."""
        self.figure_manager = FigureManager()
        self.figure_generator = FigureGenerator()
        self.reference_manager = FigureReferenceManager()
        self.caption_manager = FigureCaptioning()
        self.list_generator = FigureListGenerator()
        
    def register_figure(self, figure_data):
        """
        Register a figure in the document.
        
        Args:
            figure_data (dict): Figure metadata containing:
                - type: Type of figure (chart, diagram, image, table, equation)
                - title: Figure title
                - caption: Figure caption
                - source: Source data or reference
                - placement: Preferred placement in document
                - size: Size parameters
                
        Returns:
            str: Unique figure identifier
        """
        return self.figure_manager.add_figure(figure_data)
        
    def generate_figure(self, figure_type, data, parameters=None):
        """
        Generate a figure based on provided data.
        
        Args:
            figure_type (str): Type of figure to generate
            data (dict): Data needed for figure generation
            parameters (dict, optional): Generation parameters
            
        Returns:
            dict: Generated figure data including ID and markdown representation
        """
        figure = self.figure_generator.generate(figure_type, data, parameters)
        figure_id = self.figure_manager.add_figure(figure)
        figure["id"] = figure_id
        return figure
        
    def generate_chart(self, chart_type, data, title, caption, parameters=None):
        """
        Generate a chart or graph.
        
        Args:
            chart_type (str): Type of chart (bar, line, scatter, pie, etc.)
            data (dict): Chart data
            title (str): Chart title
            caption (str): Chart caption
            parameters (dict, optional): Chart parameters
            
        Returns:
            dict: Generated chart data
        """
        return self.figure_generator.generate_chart(
            chart_type, data, title, caption, parameters
        )
        
    def generate_diagram(self, diagram_type, content, title, caption, parameters=None):
        """
        Generate a diagram using specified format.
        
        Args:
            diagram_type (str): Type of diagram (flowchart, sequence, class, etc.)
            content (str): Diagram definition
            title (str): Diagram title
            caption (str): Diagram caption
            parameters (dict, optional): Diagram parameters
            
        Returns:
            dict: Generated diagram data
        """
        return self.figure_generator.generate_diagram(
            diagram_type, content, title, caption, parameters
        )
        
    def generate_ai_image(self, description, title, caption, parameters=None):
        """
        Generate an image using AI based on description.
        
        Args:
            description (str): Image description for AI generation
            title (str): Image title
            caption (str): Image caption
            parameters (dict, optional): Generation parameters
            
        Returns:
            dict: Generated image data
        """
        return self.figure_generator.generate_ai_image(
            description, title, caption, parameters
        )
        
    def create_figure_reference(self, figure_id, context=None):
        """
        Create a reference to a figure for insertion in text.
        
        Args:
            figure_id (str): Figure identifier
            context (str, optional): Context where reference is used
            
        Returns:
            str: Formatted figure reference
        """
        return self.reference_manager.create_reference(figure_id, context)
        
    def insert_figure(self, document_content, figure_id, placement=None):
        """
        Insert a figure into document content.
        
        Args:
            document_content (str): Document content
            figure_id (str): Figure identifier
            placement (str, optional): Placement instruction
            
        Returns:
            str: Document content with inserted figure
        """
        figure = self.figure_manager.get_figure(figure_id)
        return self.figure_manager.insert_figure(
            document_content, figure, placement
        )
        
    def generate_figure_list(self, document_content):
        """
        Generate a list of figures from document content.
        
        Args:
            document_content (str): Document content
            
        Returns:
            str: Formatted list of figures
        """
        figures = self.figure_manager.extract_figures(document_content)
        return self.list_generator.generate(figures)
        
    def update_figure_numbers(self, document_content):
        """
        Update figure numbers throughout document.
        
        Args:
            document_content (str): Document content
            
        Returns:
            str: Document with updated figure numbers
        """
        figures = self.figure_manager.extract_figures(document_content)
        numbered_figures = self.figure_manager.number_figures(figures)
        return self.reference_manager.update_references(
            document_content, numbered_figures
        )
```

## Core Components

### Figure Manager

```python
class FigureManager:
    """Manages figure storage, retrieval, and placement."""
    
    def __init__(self):
        """Initialize figure manager."""
        self.figures = {}
        self.next_id = 1
        
    def add_figure(self, figure_data):
        """
        Add a figure to the registry.
        
        Args:
            figure_data (dict): Figure metadata
            
        Returns:
            str: Unique figure identifier
        """
        figure_id = f"fig-{self.next_id}"
        self.next_id += 1
        
        # Ensure figure has required fields
        figure_data["id"] = figure_id
        if "date_added" not in figure_data:
            figure_data["date_added"] = datetime.now()
            
        self.figures[figure_id] = figure_data
        return figure_id
        
    def get_figure(self, figure_id):
        """
        Retrieve figure data by ID.
        
        Args:
            figure_id (str): Figure identifier
            
        Returns:
            dict: Figure data
        """
        return self.figures.get(figure_id)
        
    def update_figure(self, figure_id, updated_data):
        """
        Update figure information.
        
        Args:
            figure_id (str): Figure identifier
            updated_data (dict): Updated figure data
            
        Returns:
            dict: Updated figure data
        """
        if figure_id in self.figures:
            self.figures[figure_id].update(updated_data)
            return self.figures[figure_id]
        return None
        
    def delete_figure(self, figure_id):
        """
        Remove a figure from the registry.
        
        Args:
            figure_id (str): Figure identifier
            
        Returns:
            bool: Success status
        """
        if figure_id in self.figures:
            del self.figures[figure_id]
            return True
        return False
        
    def extract_figures(self, document_content):
        """
        Extract all figures from document content.
        
        Args:
            document_content (str): Document content
            
        Returns:
            list: List of figure dictionaries
        """
        figures = []
        # Extract figure blocks from markdown
        # This would use regex to find markdown figure syntax
        # For example, finding patterns like:
        # ![Figure X: Caption](path/to/image)
        # <figure>...</figure>
        # ```mermaid ... ```
        return figures
        
    def number_figures(self, figures):
        """
        Apply sequential numbering to figures.
        
        Args:
            figures (list): List of figures
            
        Returns:
            list: Figures with sequential numbers
        """
        figure_types = {
            "chart": "Figure",
            "diagram": "Figure",
            "image": "Figure",
            "table": "Table",
            "equation": "Equation"
        }
        
        # Group figures by type
        typed_figures = {}
        for fig in figures:
            fig_type = fig.get("type", "image")
            if fig_type not in typed_figures:
                typed_figures[fig_type] = []
            typed_figures[fig_type].append(fig)
            
        # Apply numbers by type
        numbered_figures = []
        for fig_type, figs in typed_figures.items():
            prefix = figure_types.get(fig_type, "Figure")
            for i, fig in enumerate(figs, 1):
                fig["number"] = f"{prefix} {i}"
                numbered_figures.append(fig)
                
        return numbered_figures
        
    def insert_figure(self, document_content, figure, placement=None):
        """
        Insert a figure into document content.
        
        Args:
            document_content (str): Document content
            figure (dict): Figure data
            placement (str, optional): Placement instruction
            
        Returns:
            str: Document with inserted figure
        """
        # Convert figure to markdown representation
        figure_markdown = self._figure_to_markdown(figure)
        
        if placement:
            # Place figure at specified location
            return self._place_figure(document_content, figure_markdown, placement)
        else:
            # Default placement after paragraph mentioning the figure
            reference_pattern = f"\\[{figure['id']}\\]"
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
                
    def _figure_to_markdown(self, figure):
        """Convert figure data to markdown representation."""
        figure_type = figure.get("type", "image")
        
        if figure_type == "image":
            return f"![{figure.get('title', '')}]({figure.get('path', '')})\n\n**{figure.get('number', '')}**: {figure.get('caption', '')}"
            
        elif figure_type == "chart":
            return f"<div class='chart'>\n{figure.get('content', '')}\n</div>\n\n**{figure.get('number', '')}**: {figure.get('caption', '')}"
            
        elif figure_type == "diagram":
            return f"```{figure.get('diagram_type', 'mermaid')}\n{figure.get('content', '')}\n```\n\n**{figure.get('number', '')}**: {figure.get('caption', '')}"
            
        elif figure_type == "table":
            return f"{figure.get('content', '')}\n\n**{figure.get('number', '')}**: {figure.get('caption', '')}"
            
        elif figure_type == "equation":
            return f"$$\n{figure.get('content', '')}\n$$\n\n**{figure.get('number', '')}**: {figure.get('caption', '')}"
            
        return ""
        
    def _place_figure(self, document_content, figure_markdown, placement):
        """Place figure according to placement instruction."""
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
```

### Figure Generator

```python
class FigureGenerator:
    """Generates various types of figures and visualizations."""
    
    def __init__(self):
        """Initialize figure generator."""
        self.generators = {
            "chart": self.generate_chart,
            "diagram": self.generate_diagram,
            "image": self.generate_ai_image,
            "table": self.generate_table,
            "equation": self.generate_equation
        }
        
    def generate(self, figure_type, data, parameters=None):
        """
        Generate a figure of the specified type.
        
        Args:
            figure_type (str): Type of figure to generate
            data (dict): Data needed for figure generation
            parameters (dict, optional): Generation parameters
            
        Returns:
            dict: Generated figure data
        """
        generator = self.generators.get(figure_type)
        if generator:
            return generator(data, parameters)
        else:
            raise ValueError(f"Unsupported figure type: {figure_type}")
            
    def generate_chart(self, chart_type, data, title, caption, parameters=None):
        """
        Generate a chart or graph.
        
        Args:
            chart_type (str): Type of chart
            data (dict): Chart data
            title (str): Chart title
            caption (str): Chart caption
            parameters (dict, optional): Chart parameters
            
        Returns:
            dict: Generated chart data
        """
        # This would call a charting library or service
        # For now, we'll generate a mermaid chart as a placeholder
        
        # Default parameters
        params = {
            "width": 600,
            "height": 400,
            "theme": "default"
        }
        if parameters:
            params.update(parameters)
            
        # Generate chart content based on type
        if chart_type == "bar":
            chart_content = self._generate_bar_chart(data, params)
        elif chart_type == "line":
            chart_content = self._generate_line_chart(data, params)
        elif chart_type == "pie":
            chart_content = self._generate_pie_chart(data, params)
        else:
            chart_content = f"Unsupported chart type: {chart_type}"
            
        return {
            "type": "chart",
            "chart_type": chart_type,
            "title": title,
            "caption": caption,
            "content": chart_content,
            "parameters": params
        }
        
    def generate_diagram(self, diagram_type, content, title, caption, parameters=None):
        """
        Generate a diagram using specified format.
        
        Args:
            diagram_type (str): Type of diagram
            content (str): Diagram definition
            title (str): Diagram title
            caption (str): Diagram caption
            parameters (dict, optional): Diagram parameters
            
        Returns:
            dict: Generated diagram data
        """
        # Default parameters
        params = {
            "theme": "default",
            "direction": "TB"  # Top to Bottom
        }
        if parameters:
            params.update(parameters)
            
        return {
            "type": "diagram",
            "diagram_type": diagram_type,
            "title": title,
            "caption": caption,
            "content": content,
            "parameters": params
        }
        
    def generate_ai_image(self, description, title, caption, parameters=None):
        """
        Generate an image using AI based on description.
        
        Args:
            description (str): Image description
            title (str): Image title
            caption (str): Image caption
            parameters (dict, optional): Generation parameters
            
        Returns:
            dict: Generated image data
        """
        # This would call an AI image generation service
        # For now, return a placeholder
        
        # Default parameters
        params = {
            "width": 512,
            "height": 512,
            "style": "realistic"
        }
        if parameters:
            params.update(parameters)
            
        return {
            "type": "image",
            "title": title,
            "caption": caption,
            "description": description,
            "path": f"generated_image_{title.lower().replace(' ', '_')}.png",
            "parameters": params
        }
        
    def generate_table(self, data, title, caption, parameters=None):
        """
        Generate a formatted table.
        
        Args:
            data (dict): Table data
            title (str): Table title
            caption (str): Table caption
            parameters (dict, optional): Table parameters
            
        Returns:
            dict: Generated table data
        """
        # Default parameters
        params = {
            "header": True,
            "alignment": "left"
        }
        if parameters:
            params.update(parameters)
            
        # Generate markdown table
        table_content = self._generate_markdown_table(data, params)
            
        return {
            "type": "table",
            "title": title,
            "caption": caption,
            "content": table_content,
            "parameters": params
        }
        
    def generate_equation(self, equation, title, caption, parameters=None):
        """
        Generate a formatted mathematical equation.
        
        Args:
            equation (str): LaTeX equation
            title (str): Equation title
            caption (str): Equation caption
            parameters (dict, optional): Equation parameters
            
        Returns:
            dict: Generated equation data
        """
        # Default parameters
        params = {
            "numbered": True,
            "alignment": "center"
        }
        if parameters:
            params.update(parameters)
            
        return {
            "type": "equation",
            "title": title,
            "caption": caption,
            "content": equation,
            "parameters": params
        }
        
    def _generate_bar_chart(self, data, params):
        """Generate a bar chart using mermaid."""
        chart = "```mermaid\nbar\n"
        chart += f"    title {data.get('title', '')}\n"
        
        # Add x-axis
        chart += "    x-axis\n"
        for label in data.get("labels", []):
            chart += f"        \"{label}\"\n"
            
        # Add y-axis
        chart += "    y-axis\n"
        
        # Add datasets
        for dataset in data.get("datasets", []):
            chart += f"    {dataset['name']}\n"
            for value in dataset["values"]:
                chart += f"        {value}\n"
                
        chart += "```"
        return chart
        
    def _generate_line_chart(self, data, params):
        """Generate a line chart using mermaid."""
        chart = "```mermaid\nline\n"
        chart += f"    title {data.get('title', '')}\n"
        
        # Add x-axis
        chart += "    x-axis\n"
        for label in data.get("labels", []):
            chart += f"        \"{label}\"\n"
            
        # Add datasets
        for dataset in data.get("datasets", []):
            chart += f"    {dataset['name']}\n"
            for value in dataset["values"]:
                chart += f"        {value}\n"
                
        chart += "```"
        return chart
        
    def _generate_pie_chart(self, data, params):
        """Generate a pie chart using mermaid."""
        chart = "```mermaid\npie\n"
        chart += f"    title {data.get('title', '')}\n"
        
        # Add sections
        for section in data.get("sections", []):
            chart += f"    \"{section['name']}\" : {section['value']}\n"
                
        chart += "```"
        return chart
        
    def _generate_markdown_table(self, data, params):
        """Generate a markdown table from data."""
        table = ""
        
        # Add headers if requested
        if params.get("header", True) and "headers" in data:
            table += "| " + " | ".join(data["headers"]) + " |\n"
            
            # Add alignment row
            alignment = params.get("alignment", "left")
            if alignment == "left":
                align_row = "|:" + "----|:" * (len(data["headers"]) - 1) + "----:|"
            elif alignment == "center":
                align_row = "|:" + "----:|:" * (len(data["headers"]) - 1) + "----:|"
            elif alignment == "right":
                align_row = "|:" + "----:|:" * (len(data["headers"]) - 1) + "----:|"
            table += align_row + "\n"
            
        # Add rows
        for row in data.get("rows", []):
            table += "| " + " | ".join(str(cell) for cell in row) + " |\n"
            
        return table
```

### Figure Reference Manager

```python
class FigureReferenceManager:
    """Manages references to figures within text."""
    
    def create_reference(self, figure_id, context=None):
        """
        Create a reference to a figure.
        
        Args:
            figure_id (str): Figure identifier
            context (str, optional): Context where reference is used
            
        Returns:
            str: Formatted figure reference
        """
        # Create a markdown reference that can be updated later
        return f"[{figure_id}]"
        
    def update_references(self, document_content, numbered_figures):
        """
        Update figure references with proper numbers.
        
        Args:
            document_content (str): Document content
            numbered_figures (list): Figures with assigned numbers
            
        Returns:
            str: Document with updated references
        """
        updated_content = document_content
        
        # Create a mapping of figure IDs to numbers
        figure_numbers = {fig["id"]: fig["number"] for fig in numbered_figures}
        
        # Replace all references with proper numbers
        for fig_id, number in figure_numbers.items():
            # Match reference pattern [fig-X]
            pattern = f"\\[{fig_id}\\]"
            replacement = f"[{number}]"
            updated_content = re.sub(pattern, replacement, updated_content)
            
        return updated_content
        
    def extract_references(self, document_content):
        """
        Extract all figure references from document.
        
        Args:
            document_content (str): Document content
            
        Returns:
            list: List of reference dictionaries
        """
        references = []
        
        # Find all figure references [fig-X]
        reference_pattern = r"\[(fig-\d+)\]"
        for match in re.finditer(reference_pattern, document_content):
            figure_id = match.group(1)
            references.append({
                "id": figure_id,
                "position": match.start(),
                "context": self._extract_context(document_content, match.start())
            })
            
        return references
        
    def _extract_context(self, document_content, position, context_size=100):
        """Extract text context around a reference."""
        start = max(0, position - context_size // 2)
        end = min(len(document_content), position + context_size // 2)
        return document_content[start:end]
```

### Figure Captioning

```python
class FigureCaptioning:
    """Manages captions for figures."""
    
    def generate_caption(self, figure_type, content, context=None):
        """
        Generate a descriptive caption for a figure.
        
        Args:
            figure_type (str): Type of figure
            content (dict): Figure content/data
            context (str, optional): Document context
            
        Returns:
            str: Generated caption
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
        
    def format_caption(self, caption, figure_number=None, style="default"):
        """
        Format a caption according to style guidelines.
        
        Args:
            caption (str): Raw caption text
            figure_number (str, optional): Figure number
            style (str): Caption style
            
        Returns:
            str: Formatted caption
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
```

### Figure List Generator

```python
class FigureListGenerator:
    """Generates list of figures for document front matter."""
    
    def generate(self, figures):
        """
        Generate a formatted list of figures.
        
        Args:
            figures (list): List of figure dictionaries
            
        Returns:
            str: Formatted list of figures
        """
        # Group figures by type
        figure_types = {}
        for fig in figures:
            fig_type = fig.get("type", "image")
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
        
    def _generate_table_list(self, tables):
        """Generate list of tables."""
        lines = ["# List of Tables", ""]
        
        for table in sorted(tables, key=lambda t: t.get("number", "")):
            number = table.get("number", "").replace("Table ", "")
            title = table.get("title", "")
            caption = table.get("caption", "")
            page = table.get("page", "")
            
            # Create table entry with page number
            if page:
                lines.append(f"Table {number}: {title} - {caption} ..... {page}")
            else:
                lines.append(f"Table {number}: {title} - {caption}")
                
        return "\n".join(lines)
        
    def _generate_figure_list(self, figures):
        """Generate list of figures."""
        lines = ["# List of Figures", ""]
        
        for figure in sorted(figures, key=lambda f: f.get("number", "")):
            number = figure.get("number", "").replace("Figure ", "")
            title = figure.get("title", "")
            caption = figure.get("caption", "")
            page = figure.get("page", "")
            
            # Create figure entry with page number
            if page:
                lines.append(f"Figure {number}: {title} - {caption} ..... {page}")
            else:
                lines.append(f"Figure {number}: {title} - {caption}")
                
        return "\n".join(lines)
        
    def _generate_equation_list(self, equations):
        """Generate list of equations."""
        lines = ["# List of Equations", ""]
        
        for equation in sorted(equations, key=lambda e: e.get("number", "")):
            number = equation.get("number", "").replace("Equation ", "")
            title = equation.get("title", "")
            page = equation.get("page", "")
            
            # Create equation entry with page number
            if page:
                lines.append(f"Equation {number}: {title} ..... {page}")
            else:
                lines.append(f"Equation {number}: {title}")
                
        return "\n".join(lines)
```

## Figure Types and Formats

The system supports various types of figures and visualizations:

1. **Charts and Graphs**
   - Bar charts
   - Line charts
   - Scatter plots
   - Pie charts
   - Area charts
   - Histograms

2. **Diagrams**
   - Flowcharts
   - Sequence diagrams
   - Entity-relationship diagrams
   - UML diagrams
   - Network diagrams
   - Mind maps

3. **Images**
   - Photographs
   - Illustrations
   - Screenshots
   - AI-generated images
   - Infographics

4. **Tables**
   - Data tables
   - Comparison tables
   - Matrix tables
   - Timeline tables

5. **Equations**
   - Mathematical equations
   - Formulas
   - Chemical equations
   - Physical models

## Integration with Content Generation Pipeline

The Figure Integration Service connects with the content generation pipeline at several key points:

1. **Research Phase**:
   - Identify potential visualizations from research data
   - Extract and catalog figures from sources

2. **Planning Phase**:
   - Plan figure distribution throughout the document
   - Allocate figures to specific sections

3. **Writing Phase**:
   - Generate placeholder references
   - Create figure descriptions for later generation

4. **Enhancement Phase**:
   - Generate actual figures based on content
   - Insert figures at appropriate locations

5. **Final Processing**:
   - Update figure numbers and references
   - Generate list of figures
   - Validate figure placement and formatting

## AI-Powered Figure Generation

The system leverages AI for advanced figure generation:

1. **Chart Generation from Data**: Automatically create appropriate charts from data tables
2. **Diagram Generation from Text**: Create diagrams based on textual descriptions
3. **Image Generation from Descriptions**: Generate visual illustrations based on detailed descriptions
4. **Caption Generation**: Create descriptive captions for figures
5. **Placement Optimization**: Suggest optimal placement for figures within the document

## Figure Placement Strategies

The system supports several figure placement strategies:

1. **Proximity-based**: Place figures near their first reference
2. **Section-based**: Group figures at the end of relevant sections
3. **Floating**: Allow figures to float to optimal positions
4. **Fixed**: Place figures at exact specified locations
5. **Appendix**: Place detailed figures in appendices with simple versions in-text

## Future Extensions

1. **Interactive Figures**: Support for interactive/clickable figures in digital formats
2. **3D Model Integration**: Support for 3D models and visualizations
3. **Animation Support**: Support for animated figures and GIFs
4. **Accessibility Features**: Enhanced alt text and screen reader support
5. **Version Tracking**: Track changes to figures across document versions
6. **Figure Citation**: Properly cite the source of figures from external sources