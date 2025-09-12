"""
Title Page Generator

This module implements a standalone title page generator for the document structure system.
It creates professionally formatted title pages with document title, author information,
date, and institution/organization information.
"""

from typing import Dict, Any, List, Optional
import datetime


class TitlePageGenerator:
    """
    Generates standalone title pages for documents with proper formatting.
    """
    
    def __init__(self):
        """Initialize the title page generator."""
        self.default_styles = {
            "title_font_size": "large",
            "author_font_size": "medium",
            "date_format": "%B %d, %Y",  # e.g., September 12, 2025
            "alignment": "center",
            "spacing": "double"
        }
    
    def generate_title_page(self, 
                           title: str, 
                           authors: List[str] = None, 
                           date: str = None, 
                           institution: str = None,
                           additional_info: Dict[str, str] = None,
                           styles: Dict[str, str] = None) -> str:
        """
        Generate a standalone title page with the specified information.
        
        Args:
            title: Document title
            authors: List of author names
            date: Document date (if None, current date is used)
            institution: Institution or organization name
            additional_info: Additional information to include (e.g., course, supervisor)
            styles: Custom styling options
            
        Returns:
            Formatted title page content in Markdown
        """
        # Merge custom styles with defaults
        merged_styles = self.default_styles.copy()
        if styles:
            merged_styles.update(styles)
        
        # Format date
        if date is None:
            date = datetime.datetime.now().strftime(merged_styles["date_format"])
            
        # Start building the title page
        title_page_lines = []
        
        # Add document title with appropriate formatting
        title_page_lines.extend([
            "<div align=\"center\">",
            "",
            f"# {title}",
            "",
        ])
        
        # Add authors if provided
        if authors:
            authors_str = ", ".join(authors)
            title_page_lines.extend([
                f"## {authors_str}",
                "",
            ])
        
        # Add institution if provided
        if institution:
            title_page_lines.extend([
                f"### {institution}",
                "",
            ])
        
        # Add date
        title_page_lines.extend([
            f"#### {date}",
            "",
        ])
        
        # Add any additional information
        if additional_info:
            title_page_lines.append("<div class=\"additional-info\">")
            for key, value in additional_info.items():
                title_page_lines.append(f"**{key}**: {value}  ")
            title_page_lines.append("</div>")
            title_page_lines.append("")
        
        # Close alignment div
        title_page_lines.append("</div>")
        title_page_lines.extend(["", "", ""])  # Add space after title page
        
        return "\n".join(title_page_lines)
    
    def generate_title_page_html(self,
                                title: str,
                                authors: List[str] = None,
                                date: str = None,
                                institution: str = None,
                                additional_info: Dict[str, str] = None) -> str:
        """
        Generate a title page with HTML formatting for richer presentation options.
        
        Args:
            title: Document title
            authors: List of author names
            date: Document date (if None, current date is used)
            institution: Institution or organization name
            additional_info: Additional information to include
            
        Returns:
            HTML-formatted title page content
        """
        # Format date
        if date is None:
            date = datetime.datetime.now().strftime(self.default_styles["date_format"])
        
        # Build HTML title page
        html_content = [
            "<div class=\"title-page\" style=\"text-align: center; padding: 2em;\">",
            f"<h1 style=\"font-size: 2em; margin-bottom: 1em;\">{title}</h1>"
        ]
        
        # Add authors
        if authors:
            authors_str = ", ".join(authors)
            html_content.append(f"<h2 style=\"font-size: 1.5em; margin-bottom: 1em;\">{authors_str}</h2>")
        
        # Add institution
        if institution:
            html_content.append(f"<h3 style=\"font-size: 1.3em; margin-bottom: 1em;\">{institution}</h3>")
        
        # Add date
        html_content.append(f"<h4 style=\"font-size: 1.1em; margin-bottom: 2em;\">{date}</h4>")
        
        # Add additional info
        if additional_info:
            html_content.append("<div class=\"additional-info\" style=\"margin-top: 2em;\">")
            for key, value in additional_info.items():
                html_content.append(f"<p><strong>{key}:</strong> {value}</p>")
            html_content.append("</div>")
        
        # Close main div
        html_content.append("</div>")
        html_content.append("<div style=\"page-break-after: always;\"></div>")  # Force page break
        
        return "\n".join(html_content)