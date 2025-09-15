"""
Enhanced Table of Contents Generator

This module implements an enhanced table of contents generator that supports:
1. Page numbers
2. Hierarchical formatting for different heading levels
3. Clickable links to sections
"""

import re
from typing import Dict, Any, List, Optional, Tuple
from document_structure_system import TOCGenerator, Heading


class EnhancedTOCGenerator(TOCGenerator):
    """
    Enhanced table of contents generator that extends the base TOCGenerator
    with additional formatting options and page number support.
    """
    
    def __init__(self):
        """Initialize the enhanced TOC generator."""
        super().__init__()
        self.page_number_map = {}  # Mapping of heading IDs to page numbers
        self.style_config = {
            "indent_char": "  ",
            "bullet_style": "-",
            "level_prefixes": {
                1: "",
                2: "",
                3: "",
                4: "",
                5: "",
                6: ""
            },
            "include_dots": True,
            "max_dots": 40,
            "include_page_numbers": True,
            "include_links": True,
            "heading_numbering": True
        }
    
    def set_style_config(self, config: Dict[str, Any]) -> None:
        """
        Set custom styling configuration for the TOC.
        
        Args:
            config: Dictionary with styling options
        """
        self.style_config.update(config)
    
    def estimate_page_numbers(self, document_content: str, chars_per_page: int = 3000) -> Dict[str, int]:
        """
        Estimate page numbers for headings based on character count.
        
        Args:
            document_content: Full document content
            chars_per_page: Estimated characters per page
            
        Returns:
            Dictionary mapping heading IDs to estimated page numbers
        """
        lines = document_content.split("\n")
        page_number_map = {}
        current_position = 0
        current_page = 1
        
        # First pass: find all headings and their positions
        heading_positions = []
        for i, line in enumerate(lines):
            heading_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            if heading_match:
                level = len(heading_match.group(1))
                text = heading_match.group(2).strip()
                # Remove section numbers if present
                text = re.sub(r'^\d+(\.\d+)*\s+', '', text)
                link_target = self._create_link_target(text)
                position = current_position
                heading_positions.append((link_target, position))
            
            # Update character position
            current_position += len(line) + 1  # +1 for newline
        
        # Second pass: assign page numbers based on position
        for link_target, position in heading_positions:
            page = (position // chars_per_page) + 1
            page_number_map[link_target] = page
        
        self.page_number_map = page_number_map
        return page_number_map
    
    def set_page_numbers(self, page_number_map: Dict[str, int]) -> None:
        """
        Set page numbers for headings manually.
        
        Args:
            page_number_map: Dictionary mapping heading IDs to page numbers
        """
        self.page_number_map = page_number_map
    
    def generate(self, headings: List[Heading], max_depth: int = 3, include_numbers: bool = True) -> str:
        """
        Generate enhanced table of contents from headings list.
        
        Args:
            headings: List of heading objects
            max_depth: Maximum heading level to include
            include_numbers: Whether to include section numbers
            
        Returns:
            Formatted table of contents
        """
        toc_lines = ["# Table of Contents", ""]
        
        for heading in headings:
            level = heading.level
            
            # Skip headings deeper than max_depth
            if level > max_depth:
                continue
            
            # Create indent based on level
            indent = self.style_config["indent_char"] * (level - 1)
            
            # Format the entry
            title = heading.text
            section_number = ""
            if include_numbers and heading.number and self.style_config["heading_numbering"]:
                section_number = f"{heading.number} "
            
            # Create link target
            link_target = self._create_link_target(title)
            
            # Format with dots and page number if enabled
            if self.style_config["include_dots"] and level > 1:
                # Calculate dots
                prefix_length = len(indent) + len(self.style_config["bullet_style"]) + 1 + len(section_number) + len(title)
                suffix_length = 4  # Space + page number
                if link_target in self.page_number_map and self.style_config["include_page_numbers"]:
                    suffix_length += len(str(self.page_number_map[link_target]))
                
                dots_count = min(self.style_config["max_dots"], max(2, 70 - prefix_length - suffix_length))
                dots = " " + "." * dots_count + " "
            else:
                dots = " "
            
            # Add page number if available
            page_num = ""
            if link_target in self.page_number_map and self.style_config["include_page_numbers"]:
                page_num = f" {self.page_number_map[link_target]}"
            
            # Apply custom level prefix if set
            level_prefix = self.style_config["level_prefixes"].get(level, "")
            
            # Create final TOC entry with bullet style, level prefix, and formatting
            bullet = self.style_config["bullet_style"]
            
            if self.style_config["include_links"]:
                if self.style_config["include_dots"] and level > 1:
                    toc_lines.append(f"{indent}{bullet} {level_prefix}{section_number}[{title}](#{link_target}){dots}{page_num}")
                else:
                    toc_lines.append(f"{indent}{bullet} {level_prefix}{section_number}[{title}](#{link_target}){page_num}")
            else:
                toc_lines.append(f"{indent}{bullet} {level_prefix}{section_number}{title}{dots}{page_num}")
        
        return "\n".join(toc_lines)
    
    def generate_hierarchical_toc(self, headings: List[Heading], max_depth: int = 3) -> str:
        """
        Generate a hierarchically nested table of contents.
        
        Args:
            headings: List of heading objects
            max_depth: Maximum heading level to include
            
        Returns:
            Hierarchically formatted table of contents
        """
        # Build hierarchical structure
        root_headings = []
        current_path = [None] * max_depth  # Track current heading at each level
        
        for heading in headings:
            level = heading.level
            
            if level > max_depth:
                continue
                
            # Create TOC item
            link_target = self._create_link_target(heading.text)
            page_num = ""
            if link_target in self.page_number_map and self.style_config["include_page_numbers"]:
                page_num = f" (p. {self.page_number_map[link_target]})"
                
            section_number = ""
            if heading.number and self.style_config["heading_numbering"]:
                section_number = f"{heading.number} "
                
            toc_item = {
                "title": heading.text,
                "link": link_target,
                "level": level,
                "number": section_number,
                "page": page_num,
                "children": []
            }
            
            # Add to appropriate level in hierarchy
            if level == 1:
                root_headings.append(toc_item)
                current_path[0] = toc_item
                # Reset deeper levels
                for i in range(1, max_depth):
                    current_path[i] = None
            else:
                # Find parent
                parent = current_path[level - 2]
                if parent:
                    parent["children"].append(toc_item)
                    current_path[level - 1] = toc_item
                    # Reset deeper levels
                    for i in range(level, max_depth):
                        current_path[i] = None
        
        # Generate TOC from hierarchical structure
        toc_lines = ["# Table of Contents", ""]
        
        def format_toc_items(items, level=0):
            result = []
            for item in items:
                indent = self.style_config["indent_char"] * level
                bullet = self.style_config["bullet_style"]
                
                if self.style_config["include_links"]:
                    entry = f"{indent}{bullet} {item['number']}[{item['title']}](#{item['link']}){item['page']}"
                else:
                    entry = f"{indent}{bullet} {item['number']}{item['title']}{item['page']}"
                    
                result.append(entry)
                
                if item["children"]:
                    result.extend(format_toc_items(item["children"], level + 1))
            
            return result
        
        toc_lines.extend(format_toc_items(root_headings))
        return "\n".join(toc_lines)
    
    def generate_html_toc(self, headings: List[Heading], max_depth: int = 3) -> str:
        """
        Generate an HTML-formatted table of contents with enhanced styling.
        
        Args:
            headings: List of heading objects
            max_depth: Maximum heading level to include
            
        Returns:
            HTML-formatted table of contents
        """
        html_lines = [
            "<div class=\"toc-container\">",
            "<h2>Table of Contents</h2>",
            "<div class=\"toc-content\">",
            "<ul>"
        ]
        
        for heading in headings:
            level = heading.level
            
            # Skip headings deeper than max_depth
            if level > max_depth:
                continue
                
            # Format the entry
            title = heading.text
            section_number = ""
            if heading.number and self.style_config["heading_numbering"]:
                section_number = f"{heading.number} "
                
            # Create link target
            link_target = self._create_link_target(title)
            
            # Add page number if available
            page_num = ""
            if link_target in self.page_number_map and self.style_config["include_page_numbers"]:
                page_num = f"<span class=\"toc-page\">{self.page_number_map[link_target]}</span>"
                
            # Determine CSS class based on heading level
            css_class = f"toc-level-{level}"
            
            # Create HTML entry
            html_lines.append(
                f"<li class=\"{css_class}\">"
                f"<a href=\"#{link_target}\">"
                f"<span class=\"toc-number\">{section_number}</span>"
                f"<span class=\"toc-text\">{title}</span>"
                f"</a>"
                f"{page_num}"
                f"</li>"
            )
        
        html_lines.extend([
            "</ul>",
            "</div>",
            "</div>"
        ])
        
        # Add CSS styles
        css_styles = """
<style>
.toc-container {
    margin: 2em 0;
    padding: 1em;
    border: 1px solid #ddd;
    border-radius: 4px;
    background-color: #f8f8f8;
}
.toc-content ul {
    list-style-type: none;
    padding-left: 0;
}
.toc-level-1 {
    font-weight: bold;
    margin-top: 0.8em;
}
.toc-level-2 {
    padding-left: 1.5em;
    margin-top: 0.5em;
}
.toc-level-3 {
    padding-left: 3em;
    font-size: 0.95em;
    margin-top: 0.3em;
}
.toc-level-4 {
    padding-left: 4.5em;
    font-size: 0.9em;
}
.toc-page {
    float: right;
    color: #666;
}
.toc-number {
    color: #444;
    margin-right: 0.3em;
}
.toc-text {
    color: #000;
}
</style>
"""
        
        return css_styles + "\n".join(html_lines)