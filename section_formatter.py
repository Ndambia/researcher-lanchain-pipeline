"""
Section Formatter

This module implements a section formatter that standardizes the formatting of section headers with:
1. Proper hierarchical numbering (1, 1.1, 1.1.1, etc.)
2. Consistent styling and indentation
3. Clear visual hierarchy
"""

import re
from typing import Dict, Any, List, Optional, Tuple
from document_structure_system import Heading, HeadingManager


class SectionFormatter:
    """
    Standardizes the formatting of section headers throughout a document.
    """
    
    def __init__(self):
        """Initialize the section formatter."""
        self.heading_manager = HeadingManager()
        self.style_config = {
            "numbering_scheme": "hierarchical",  # Options: hierarchical, decimal, roman, none
            "prefix_separator": " ",  # Space between number and heading text
            "level_styles": {
                1: {"prefix": "", "suffix": "", "uppercase": False, "bold": True},
                2: {"prefix": "", "suffix": "", "uppercase": False, "bold": True},
                3: {"prefix": "", "suffix": "", "uppercase": False, "bold": True},
                4: {"prefix": "", "suffix": "", "uppercase": False, "bold": False},
                5: {"prefix": "", "suffix": "", "uppercase": False, "bold": False},
                6: {"prefix": "", "suffix": "", "uppercase": False, "bold": False}
            },
            "consistent_case": True,  # Enforce consistent capitalization
            "capitalization": "title",  # Options: title, sentence, uppercase, lowercase
            "heading_spacing": {
                "before": 1,  # Empty lines before heading
                "after": 1    # Empty lines after heading
            }
        }
    
    def set_style_config(self, config: Dict[str, Any]) -> None:
        """
        Set custom styling configuration for section headers.
        
        Args:
            config: Dictionary with styling options
        """
        # Update top-level settings
        for key, value in config.items():
            if key != "level_styles":
                self.style_config[key] = value
                
        # Update level styles if provided
        if "level_styles" in config:
            for level, style in config["level_styles"].items():
                if level in self.style_config["level_styles"]:
                    self.style_config["level_styles"][level].update(style)
                else:
                    self.style_config["level_styles"][level] = style
    
    def apply_numbering_scheme(self, headings: List[Heading]) -> List[Heading]:
        """
        Apply the selected numbering scheme to headings.
        
        Args:
            headings: List of heading objects
            
        Returns:
            Updated headings with applied numbering scheme
        """
        numbered_headings = headings.copy()
        scheme = self.style_config["numbering_scheme"]
        
        if scheme == "none":
            # Remove any existing numbers
            for heading in numbered_headings:
                heading.number = None
            return numbered_headings
        
        # Track numbers at each level
        current_numbers = [0] * 10  # Support up to 10 levels
        
        for heading in numbered_headings:
            level = heading.level
            
            # Store original number if present
            if heading.number:
                heading.original_number = heading.number
            
            # Increment the current level
            current_numbers[level - 1] += 1
            
            # Reset all deeper levels
            for i in range(level, len(current_numbers)):
                current_numbers[i] = 0
            
            # Apply the selected numbering scheme
            if scheme == "hierarchical":
                # Create a hierarchical number using only the active numbers up to current level
                # Filter out zeros to avoid empty/trailing numbers
                active_numbers = [str(current_numbers[i]) for i in range(level)]
                # Join with dots to create proper hierarchical numbering (e.g., "1.2.3")
                heading.number = ".".join(active_numbers)
                
                # Validate the numbering format
                if not re.match(r'^\d+(\.\d+)*$', heading.number):
                    raise ValueError(f"Invalid hierarchical number format: {heading.number}")
            elif scheme == "decimal":
                heading.number = str(current_numbers[level - 1])
            elif scheme == "roman":
                heading.number = self._to_roman(current_numbers[level - 1])
            
        return numbered_headings
    
    def apply_capitalization(self, heading_text: str) -> str:
        """
        Apply consistent capitalization to heading text.
        
        Args:
            heading_text: Original heading text
            
        Returns:
            Heading text with applied capitalization
        """
        if not self.style_config["consistent_case"]:
            return heading_text
            
        capitalization = self.style_config["capitalization"]
        
        if capitalization == "title":
            # Title case: Capitalize first letter of each significant word
            # Skip small words like 'a', 'an', 'the', 'and', 'but', 'or', 'for', 'nor', 'on', 'at', 'to', 'from', 'by', 'with'
            small_words = {'a', 'an', 'the', 'and', 'but', 'or', 'for', 'nor', 'on', 'at', 'to', 'from', 'by', 'with', 'in', 'of'}
            words = heading_text.split()
            result = []
            
            for i, word in enumerate(words):
                if i == 0 or i == len(words) - 1 or word.lower() not in small_words:
                    result.append(word[0].upper() + word[1:] if word else '')
                else:
                    result.append(word.lower())
                    
            return ' '.join(result)
        elif capitalization == "sentence":
            # Sentence case: Capitalize first letter of the heading
            if heading_text:
                return heading_text[0].upper() + heading_text[1:].lower()
            return heading_text
        elif capitalization == "uppercase":
            # All uppercase
            return heading_text.upper()
        elif capitalization == "lowercase":
            # All lowercase
            return heading_text.lower()
        else:
            return heading_text
    
    def format_heading(self, heading: Heading) -> str:
        """
        Format a single heading according to style configuration.
        
        Args:
            heading: Heading object
            
        Returns:
            Formatted heading string
        """
        level = heading.level
        text = heading.text
        number = heading.number
        
        # Get level-specific style
        level_style = self.style_config["level_styles"].get(level, {})
        prefix = level_style.get("prefix", "")
        suffix = level_style.get("suffix", "")
        
        # Apply capitalization
        text = self.apply_capitalization(text)
        
        # Apply uppercase if specified for this level
        if level_style.get("uppercase", False):
            text = text.upper()
        
        # Construct the heading
        md_prefix = "#" * level
        number_str = f"{number}{self.style_config['prefix_separator']}" if number else ""
        
        # Apply bold if specified for this level
        if level_style.get("bold", False) and level > 1:  # Level 1 is already bold in markdown
            text = f"**{text}**"
        
        return f"{md_prefix} {prefix}{number_str}{text}{suffix}"
    
    def format_document_headings(self, document_content: str) -> str:
        """
        Format all headings in a document according to style configuration.
        
        Args:
            document_content: Document content with headings
            
        Returns:
            Document with formatted headings
            
        Raises:
            ValueError: If heading structure or numbering is invalid
        """
        # Extract headings
        headings = self.heading_manager.extract_headings(document_content)
        
        # Apply numbering scheme
        if self.style_config["numbering_scheme"] != "none":
            headings = self.apply_numbering_scheme(headings)
            
        # Validate heading structure and numbering
        self.validate_heading_structure(headings)
        
        # Format document content
        lines = document_content.split("\n")
        
        # Process in reverse order to avoid position shifts
        for heading in sorted(headings, key=lambda h: h.line, reverse=True):
            line_idx = heading.line
            
            # Skip if line index is out of bounds
            if line_idx >= len(lines):
                continue
            
            # Format this heading
            formatted_heading = self.format_heading(heading)
            
            # Replace the heading line
            lines[line_idx] = formatted_heading
            
            # Apply spacing before and after
            spaces_before = self.style_config["heading_spacing"]["before"]
            spaces_after = self.style_config["heading_spacing"]["after"]
            
            # Add empty lines after heading (in reverse order)
            for i in range(spaces_after):
                if line_idx + 1 + i < len(lines):
                    if lines[line_idx + 1 + i].strip():  # Only if not already empty
                        lines.insert(line_idx + 1 + i, "")
            
            # Add empty lines before heading (in reverse order)
            for i in range(spaces_before):
                if line_idx > i:
                    if lines[line_idx - 1 - i].strip():  # Only if not already empty
                        lines.insert(line_idx - i, "")
        
        return "\n".join(lines)
    
    def _to_roman(self, num: int) -> str:
        """
        Convert an integer to a Roman numeral.
        
        Args:
            num: Integer to convert
            
        Returns:
            Roman numeral as string
        """
        val = [
            1000, 900, 500, 400,
            100, 90, 50, 40,
            10, 9, 5, 4,
            1
        ]
        syms = [
            "M", "CM", "D", "CD",
            "C", "XC", "L", "XL",
            "X", "IX", "V", "IV",
            "I"
        ]
        roman_num = ''
        i = 0
        while num > 0:
            for _ in range(num // val[i]):
                roman_num += syms[i]
                num -= val[i]
            i += 1
        return roman_num

    def validate_heading_structure(self, headings: List[Heading]) -> bool:
        """
        Validate the heading structure and numbering.
        
        Args:
            headings: List of heading objects
            
        Returns:
            bool: True if structure is valid, False otherwise
            
        Raises:
            ValueError: If invalid structure or numbering is detected
        """
        if not headings:
            return True
            
        # Track the current level stack for validation
        level_stack = []
        current_numbers = [0] * 10  # Support up to 10 levels
        
        for heading in headings:
            level = heading.level
            
            # Validate level jumps (can't skip levels)
            if not level_stack or level <= level_stack[-1]:
                level_stack = [level]
            elif level > level_stack[-1] + 1:
                raise ValueError(f"Invalid heading structure: Level jump from {level_stack[-1]} to {level}")
            else:
                level_stack.append(level)
            
            # Validate numbering if scheme is hierarchical
            if self.style_config["numbering_scheme"] == "hierarchical" and heading.number:
                # Update current numbers at this level
                current_numbers[level - 1] += 1
                
                # Reset deeper levels
                for i in range(level, len(current_numbers)):
                    current_numbers[i] = 0
                    
                # Generate expected number
                expected_numbers = [str(current_numbers[i]) for i in range(level)]
                expected_number = ".".join(expected_numbers)
                
                if heading.number != expected_number:
                    raise ValueError(
                        f"Invalid section number: Got {heading.number}, expected {expected_number}"
                    )
        
        return True
    
    def generate_section_styles_css(self) -> str:
        """
        Generate CSS styles for section headers.
        
        Returns:
            CSS styles as string
        """
        css_lines = [
            "<style>",
            "/* Section Header Styles */"
        ]
        
        for level in range(1, 7):
            level_style = self.style_config["level_styles"].get(level, {})
            css_lines.append(f"h{level} {{")
            
            if level_style.get("bold", False):
                css_lines.append("  font-weight: bold;")
            
            # Add more styling based on level
            if level == 1:
                css_lines.append("  font-size: 2em;")
                css_lines.append("  margin-top: 1em;")
                css_lines.append("  margin-bottom: 0.5em;")
                css_lines.append("  border-bottom: 2px solid #333;")
                css_lines.append("  padding-bottom: 0.2em;")
            elif level == 2:
                css_lines.append("  font-size: 1.5em;")
                css_lines.append("  margin-top: 1em;")
                css_lines.append("  margin-bottom: 0.5em;")
                css_lines.append("  border-bottom: 1px solid #666;")
                css_lines.append("  padding-bottom: 0.1em;")
            elif level == 3:
                css_lines.append("  font-size: 1.3em;")
                css_lines.append("  margin-top: 0.8em;")
                css_lines.append("  margin-bottom: 0.4em;")
            elif level == 4:
                css_lines.append("  font-size: 1.1em;")
                css_lines.append("  margin-top: 0.6em;")
                css_lines.append("  margin-bottom: 0.3em;")
            else:
                css_lines.append("  font-size: 1em;")
                css_lines.append("  margin-top: 0.5em;")
                css_lines.append("  margin-bottom: 0.2em;")
            
            if level_style.get("uppercase", False):
                css_lines.append("  text-transform: uppercase;")
                
            css_lines.append("}")
        
        css_lines.append("</style>")
        return "\n".join(css_lines)