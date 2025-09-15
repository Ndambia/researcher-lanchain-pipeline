"""
Executive Summary Manager

This module implements a manager for standardizing executive summary presentation at the beginning
of documents. It ensures consistent formatting, length constraints, and proper positioning
of executive summaries according to document type and style guidelines.
"""

from typing import Dict, Any, List, Optional
import re


class ExecutiveSummaryManager:
    """
    Manages the standardized presentation of executive summaries at the beginning of documents.
    """
    
    def __init__(self):
        """Initialize the executive summary manager."""
        self.templates = {
            "standard": {
                "title": "Executive Summary",
                "level": 1,
                "max_words": 300,
                "min_words": 150,
                "sections": ["purpose", "methods", "key_findings", "conclusions"],
                "section_format": "paragraph",  # Options: paragraph, bullets, numbered
                "recommendation_section": True,
                "include_metrics": True
            },
            "brief": {
                "title": "Executive Summary",
                "level": 1,
                "max_words": 150,
                "min_words": 100,
                "sections": ["purpose", "key_findings", "conclusions"],
                "section_format": "paragraph",
                "recommendation_section": False,
                "include_metrics": False
            },
            "comprehensive": {
                "title": "Executive Summary",
                "level": 1,
                "max_words": 500,
                "min_words": 250,
                "sections": ["context", "purpose", "methods", "key_findings", "implications", "conclusions", "recommendations"],
                "section_format": "section_headings",  # Use subsections with headings
                "recommendation_section": True,
                "include_metrics": True
            },
            "technical": {
                "title": "Technical Summary",
                "level": 1,
                "max_words": 400,
                "min_words": 200,
                "sections": ["problem_statement", "approach", "methodology", "results", "conclusions"],
                "section_format": "paragraph",
                "recommendation_section": True,
                "include_metrics": True
            }
        }
        
        self.section_descriptions = {
            "context": "Background and context for the document",
            "purpose": "Purpose and objectives of the work",
            "problem_statement": "Statement of the problem or challenge addressed",
            "methods": "Methods, approach, or processes used",
            "approach": "Approach taken to address the problem",
            "methodology": "Detailed methodology and techniques employed",
            "key_findings": "Key findings, results, and discoveries",
            "results": "Specific results, data, and outcomes",
            "implications": "Implications and significance of the findings",
            "conclusions": "Conclusions drawn from the work",
            "recommendations": "Recommendations for action or further steps"
        }
        
        self.current_template = "standard"
    
    def set_template(self, template_name: str) -> None:
        """
        Set the executive summary template to use.
        
        Args:
            template_name: Name of the template to use
        """
        if template_name in self.templates:
            self.current_template = template_name
        else:
            raise ValueError(f"Template '{template_name}' not found. Available templates: {', '.join(self.templates.keys())}")
    
    def create_custom_template(self, name: str, template_config: Dict[str, Any]) -> None:
        """
        Create a custom executive summary template.
        
        Args:
            name: Name for the new template
            template_config: Template configuration
        """
        required_keys = ["title", "level", "max_words", "min_words", "sections"]
        
        # Validate required keys
        for key in required_keys:
            if key not in template_config:
                raise ValueError(f"Missing required key '{key}' in template configuration")
        
        self.templates[name] = template_config
    
    def generate_summary_structure(self, template_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate the structure for an executive summary based on the selected template.
        
        Args:
            template_name: Optional template name to use (defaults to current template)
            
        Returns:
            Dictionary with executive summary structure
        """
        template = self.templates[template_name or self.current_template]
        
        structure = {
            "title": template["title"],
            "level": template["level"],
            "sections": []
        }
        
        # Add sections based on template
        for section in template["sections"]:
            section_obj = {
                "name": section,
                "description": self.section_descriptions.get(section, f"Content for {section} section"),
                "content": ""
            }
            structure["sections"].append(section_obj)
            
        # Add recommendations section if specified
        if template.get("recommendation_section", False) and "recommendations" not in template["sections"]:
            structure["sections"].append({
                "name": "recommendations",
                "description": self.section_descriptions.get("recommendations", "Recommendations for action"),
                "content": ""
            })
            
        return structure
    
    def format_executive_summary(self, summary_content: str, template_name: Optional[str] = None) -> str:
        """
        Format an executive summary according to the specified template.
        
        Args:
            summary_content: Raw executive summary content
            template_name: Optional template name to use (defaults to current template)
            
        Returns:
            Formatted executive summary
        """
        template = self.templates[template_name or self.current_template]
        
        # Check length constraints
        words = summary_content.split()
        word_count = len(words)
        
        if word_count < template["min_words"]:
            print(f"Warning: Executive summary is too short ({word_count} words). "
                  f"Recommended minimum: {template['min_words']} words.")
        elif word_count > template["max_words"]:
            print(f"Warning: Executive summary is too long ({word_count} words). "
                  f"Recommended maximum: {template['max_words']} words.")
        
        # Generate heading
        level_marker = "#" * template["level"]
        formatted_lines = [f"{level_marker} {template['title']}", ""]
        
        # Format based on section_format
        if template["section_format"] == "paragraph":
            # Format as a single paragraph or multiple paragraphs
            formatted_lines.append(summary_content)
            
        elif template["section_format"] == "bullets":
            # Extract sections and format as bullet points
            sections = self._extract_sections(summary_content, template["sections"])
            
            for section_name, content in sections.items():
                if content:
                    display_name = section_name.replace("_", " ").title()
                    formatted_lines.append(f"**{display_name}:**")
                    formatted_lines.append("")
                    
                    # Split into bullet points
                    sentences = re.split(r'(?<=[.!?])\s+', content)
                    for sentence in sentences:
                        if sentence.strip():
                            formatted_lines.append(f"* {sentence.strip()}")
                    
                    formatted_lines.append("")
                    
        elif template["section_format"] == "numbered":
            # Extract sections and format as numbered points
            sections = self._extract_sections(summary_content, template["sections"])
            
            for section_name, content in sections.items():
                if content:
                    display_name = section_name.replace("_", " ").title()
                    formatted_lines.append(f"**{display_name}:**")
                    formatted_lines.append("")
                    
                    # Split into numbered points
                    sentences = re.split(r'(?<=[.!?])\s+', content)
                    for i, sentence in enumerate(sentences):
                        if sentence.strip():
                            formatted_lines.append(f"{i+1}. {sentence.strip()}")
                    
                    formatted_lines.append("")
                    
        elif template["section_format"] == "section_headings":
            # Format with subsection headings
            sections = self._extract_sections(summary_content, template["sections"])
            
            for section_name, content in sections.items():
                if content:
                    display_name = section_name.replace("_", " ").title()
                    formatted_lines.append(f"### {display_name}")
                    formatted_lines.append("")
                    formatted_lines.append(content)
                    formatted_lines.append("")
        
        # Add metrics section if specified
        if template.get("include_metrics", False) and "metrics" in summary_content.lower():
            formatted_lines.append("")
            formatted_lines.append("### Key Metrics")
            formatted_lines.append("")
            
            # Extract metrics from content
            metrics_pattern = r'(?:key metrics?|important metrics?|key figures?):?\s*(.*?)(?=##|\Z)'
            metrics_match = re.search(metrics_pattern, summary_content, re.IGNORECASE | re.DOTALL)
            
            if metrics_match:
                metrics_text = metrics_match.group(1).strip()
                
                # Try to format metrics as a list
                metrics_items = re.findall(r'[-*•]?\s*(.*?)(?=[-*•]|\Z)', metrics_text)
                if metrics_items:
                    for item in metrics_items:
                        item = item.strip()
                        if item:
                            formatted_lines.append(f"* {item}")
            
        return "\n".join(formatted_lines)
    
    def insert_executive_summary(self, document_content: str, summary: str) -> str:
        """
        Insert the executive summary into the document at the appropriate position.
        
        Args:
            document_content: Full document content
            summary: Formatted executive summary
            
        Returns:
            Document content with inserted executive summary
        """
        lines = document_content.split("\n")
        
        # Find appropriate position
        # After title page, after document title, or before first content section
        
        # Check for title page marker
        title_page_end = -1
        for i, line in enumerate(lines):
            if line.strip() == "<!-- END TITLE PAGE -->":
                title_page_end = i
                break
        
        # Look for first heading
        first_heading = -1
        second_heading = -1
        for i, line in enumerate(lines):
            if line.startswith("# "):
                if first_heading == -1:
                    first_heading = i
                else:
                    second_heading = i
                    break
        
        # Look for TOC
        toc_start = -1
        toc_end = -1
        for i, line in enumerate(lines):
            if line.strip() == "# Table of Contents":
                toc_start = i
            elif toc_start != -1 and line.startswith("#") and "Table of Contents" not in line:
                toc_end = i - 1
                break
        
        # Determine insertion point
        if title_page_end != -1:
            # After title page
            insertion_point = title_page_end + 1
        elif toc_end != -1:
            # After TOC
            insertion_point = toc_end + 1
        elif first_heading != -1 and second_heading != -1:
            # Between first and second heading
            insertion_point = first_heading + 1
            
            # Skip any front matter content
            while insertion_point < second_heading:
                if not lines[insertion_point].strip() or lines[insertion_point].startswith("**"):
                    insertion_point += 1
                else:
                    break
        else:
            # Fallback: at beginning
            insertion_point = 0
        
        # Insert the executive summary
        result = lines[:insertion_point]
        result.append("")
        result.extend(summary.split("\n"))
        result.append("")
        result.extend(lines[insertion_point:])
        
        return "\n".join(result)
    
    def _extract_sections(self, content: str, section_names: List[str]) -> Dict[str, str]:
        """
        Extract sections from content based on section names.
        
        Args:
            content: Summary content
            section_names: List of section names to extract
            
        Returns:
            Dictionary of section name to content
        """
        sections = {}
        
        # First try to extract based on headings
        for name in section_names:
            display_name = name.replace("_", " ").title()
            pattern = rf'#{{{1,3}}}\s+{display_name}\s*\n+(.*?)(?=#{{{1,3}}}\s+|\Z)'
            match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
            
            if match:
                sections[name] = match.group(1).strip()
        
        # If no headings found, try to extract based on section markers
        if not sections:
            for name in section_names:
                display_name = name.replace("_", " ").title()
                pattern = rf'\*\*{display_name}:?\*\*\s*(.*?)(?=\*\*|$)'
                match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
                
                if match:
                    sections[name] = match.group(1).strip()
        
        # If still no sections found or not all sections found, divide content equally
        if not sections or len(sections) < len(section_names):
            # Divide content into approximately equal parts
            paragraphs = [p for p in content.split("\n\n") if p.strip()]
            sections_count = len(section_names)
            
            if paragraphs and sections_count > 0:
                paragraphs_per_section = max(1, len(paragraphs) // sections_count)
                
                for i, name in enumerate(section_names):
                    if name not in sections:
                        start_idx = i * paragraphs_per_section
                        end_idx = start_idx + paragraphs_per_section
                        
                        if i == sections_count - 1:
                            # Last section gets all remaining paragraphs
                            end_idx = len(paragraphs)
                        
                        if start_idx < len(paragraphs):
                            section_content = "\n\n".join(paragraphs[start_idx:end_idx])
                            sections[name] = section_content
        
        return sections
    
    def generate_summary_prompts(self, document_content: str, template_name: Optional[str] = None) -> Dict[str, str]:
        """
        Generate prompts for creating an executive summary based on document content.
        
        Args:
            document_content: Full document content
            template_name: Optional template name to use (defaults to current template)
            
        Returns:
            Dictionary of section prompts
        """
        template = self.templates[template_name or self.current_template]
        
        # Extract document title and key sections
        title_match = re.search(r'^#\s+(.+)$', document_content, re.MULTILINE)
        title = title_match.group(1) if title_match else "Document"
        
        # Create prompts for each section
        prompts = {}
        word_budget = template["max_words"]
        section_count = len(template["sections"])
        
        # Divide word budget among sections
        words_per_section = word_budget // section_count
        
        for section in template["sections"]:
            description = self.section_descriptions.get(section, "")
            
            if section == "purpose":
                prompts[section] = (
                    f"Write a concise purpose statement for the executive summary of '{title}'. "
                    f"Explain the main objectives and goals. Keep it under {words_per_section} words."
                )
            elif section == "context" or section == "problem_statement":
                prompts[section] = (
                    f"Provide context or problem statement for the executive summary of '{title}'. "
                    f"Explain the background and need for this work. Keep it under {words_per_section} words."
                )
            elif section in ["methods", "approach", "methodology"]:
                prompts[section] = (
                    f"Describe the methods or approach used in '{title}'. "
                    f"Focus on the key techniques and processes. Keep it under {words_per_section} words."
                )
            elif section in ["key_findings", "results"]:
                prompts[section] = (
                    f"Summarize the key findings or results from '{title}'. "
                    f"Focus on the most important discoveries and outcomes. Keep it under {words_per_section} words."
                )
            elif section == "implications":
                prompts[section] = (
                    f"Explain the implications and significance of the findings in '{title}'. "
                    f"What do these results mean for stakeholders? Keep it under {words_per_section} words."
                )
            elif section == "conclusions":
                prompts[section] = (
                    f"Provide the key conclusions from '{title}'. "
                    f"What are the main takeaways and insights? Keep it under {words_per_section} words."
                )
            elif section == "recommendations":
                prompts[section] = (
                    f"Offer concrete recommendations based on '{title}'. "
                    f"What actions should be taken as a result? Keep it under {words_per_section} words."
                )
        
        # Add overall summary prompt
        prompts["complete_summary"] = (
            f"Create a comprehensive executive summary for '{title}' covering: "
            f"{', '.join(template['sections'])}. Keep it under {word_budget} words total."
        )
        
        return prompts
        
    def generate_executive_summary(self, document_content: str, template_name: Optional[str] = None) -> str:
        """
        Automatically generate an executive summary based on document content.
        
        Args:
            document_content: Full document content
            template_name: Optional template name to use (defaults to current template)
            
        Returns:
            Formatted executive summary
        """
        template = self.templates[template_name or self.current_template]
        
        # Extract document title and key sections
        title_match = re.search(r'^#\s+(.+)$', document_content, re.MULTILINE)
        title = title_match.group(1) if title_match else "Document"
        
        # Extract main document sections with validation
        sections = {}
        section_patterns = {
            "introduction": r'#+\s+(?:\d+(?:\.\d+)*)?\s*Introduction\s*\n+',
            "methods": r'#+\s+(?:\d+(?:\.\d+)*)?\s*(?:Methodology|Methods)\s*\n+',
            "results": r'#+\s+(?:\d+(?:\.\d+)*)?\s*(?:Results|Findings)\s*\n+',
            "discussion": r'#+\s+(?:\d+(?:\.\d+)*)?\s*Discussion\s*\n+',
            "conclusion": r'#+\s+(?:\d+(?:\.\d+)*)?\s*Conclusion\s*\n+'
        }
        
        # Extract each section with validation
        for section_name, pattern in section_patterns.items():
            section_match = re.search(pattern + r'(.*?)(?=#+\s+|\Z)',
                                    document_content, re.IGNORECASE | re.DOTALL)
            if section_match:
                content = section_match.group(1).strip()
                # Validate section content
                if not content:
                    raise ValueError(f"Empty {section_name} section found")
                if len(content.split()) < 10:
                    raise ValueError(f"{section_name} section too short (less than 10 words)")
                sections[section_name] = content
            else:
                # Raise error for missing required sections
                if section_name in ["introduction", "methods", "results", "conclusion"]:
                    raise ValueError(f"Required section '{section_name}' not found in document")
        
        # Generate executive summary content based on template sections
        summary_parts = []
        summary_parts.append(f"# {template['title']}\n")
        
        # Validate and extract summary sections based on the template
        required_sections = template["sections"]
        if not required_sections:
            raise ValueError("Template must specify required sections")
            
        # Initialize section content with validation
        section_content = {}
        min_section_words = 20  # Minimum words per section
        
        for section in required_sections:
            if section == "purpose":
                # Extract purpose from introduction
                if "introduction" in sections:
                    intro_text = sections["introduction"]
                    # Take first paragraph or first 2-3 sentences
                    first_para = intro_text.split("\n\n")[0] if "\n\n" in intro_text else intro_text
                    sentences = re.split(r'(?<=[.!?])\s+', first_para)
                    purpose_text = " ".join(sentences[:min(3, len(sentences))])
                    section_content["purpose"] = f"**Purpose:** {purpose_text}"
            
            elif section in ["methods", "methodology", "approach"]:
                # Extract methods from methodology section
                if "methods" in sections:
                    methods_text = sections["methods"]
                    # Take first paragraph or summarize
                    first_para = methods_text.split("\n\n")[0] if "\n\n" in methods_text else methods_text
                    sentences = re.split(r'(?<=[.!?])\s+', first_para)
                    methods_text = " ".join(sentences[:min(3, len(sentences))])
                    section_content["methods"] = f"**Methods:** {methods_text}"
            
            elif section in ["key_findings", "results"]:
                # Extract findings from results section
                if "results" in sections:
                    results_text = sections["results"]
                    # Look for key statements
                    sentences = re.split(r'(?<=[.!?])\s+', results_text)
                    # Take sentences that might contain key results
                    key_sentences = [s for s in sentences if re.search(r'(significant|important|key|main|notable|found|showed|demonstrated)', s, re.IGNORECASE)]
                    if key_sentences:
                        findings_text = " ".join(key_sentences[:min(3, len(key_sentences))])
                    else:
                        findings_text = " ".join(sentences[:min(3, len(sentences))])
                    section_content["key_findings"] = f"**Key Findings:** {findings_text}"
            
            elif section in ["conclusions", "conclusion"]:
                # Extract conclusions from conclusion section
                if "conclusion" in sections:
                    conclusion_text = sections["conclusion"]
                    # Take first paragraph or summarize
                    first_para = conclusion_text.split("\n\n")[0] if "\n\n" in conclusion_text else conclusion_text
                    sentences = re.split(r'(?<=[.!?])\s+', first_para)
                    conclusion_text = " ".join(sentences[:min(3, len(sentences))])
                    section_content["conclusions"] = f"**Conclusions:** {conclusion_text}"
                # Fallback to discussion if no conclusion section
                elif "discussion" in sections:
                    discussion_text = sections["discussion"]
                    # Look for concluding statements
                    sentences = re.split(r'(?<=[.!?])\s+', discussion_text)
                    concluding_sentences = [s for s in sentences if re.search(r'(conclude|conclusion|summary|summarize|overall|therefore|thus|in summary)', s, re.IGNORECASE)]
                    if concluding_sentences:
                        conclusion_text = " ".join(concluding_sentences[:min(2, len(concluding_sentences))])
                    else:
                        # Take last few sentences as conclusion
                        conclusion_text = " ".join(sentences[-min(2, len(sentences)):])
                    section_content["conclusions"] = f"**Conclusions:** {conclusion_text}"
            
            elif section == "recommendations" and template.get("recommendation_section", False):
                # Look for recommendations in conclusion or discussion
                recommendation_text = ""
                for source_section in ["conclusion", "discussion"]:
                    if source_section in sections:
                        source_text = sections[source_section]
                        sentences = re.split(r'(?<=[.!?])\s+', source_text)
                        recommendation_sentences = [s for s in sentences if re.search(r'(recommend|suggest|propose|advise|future|should|could|might|consider)', s, re.IGNORECASE)]
                        if recommendation_sentences:
                            recommendation_text = " ".join(recommendation_sentences[:min(2, len(recommendation_sentences))])
                            break
                
                if recommendation_text:
                    section_content["recommendations"] = f"**Recommendations:** {recommendation_text}"
        
        # Assemble and validate the executive summary
        if template["section_format"] == "paragraph":
            # Format as a single paragraph or multiple paragraphs
            for section in required_sections:
                if section not in section_content:
                    raise ValueError(f"Required section '{section}' missing from summary")
                summary_parts.append(section_content[section])
            
            summary_content = "\n\n".join(summary_parts)
            
            # Validate total length
            total_words = len(summary_content.split())
            if total_words < template["min_words"]:
                raise ValueError(f"Summary too short ({total_words} words, minimum {template['min_words']})")
            if total_words > template["max_words"]:
                raise ValueError(f"Summary too long ({total_words} words, maximum {template['max_words']})")
            
        elif template["section_format"] in ["bullets", "numbered"]:
            # Format with bullet points or numbers
            summary_parts.append("")
            for section in required_sections:
                if section in section_content:
                    display_name = section.replace("_", " ").title()
                    summary_parts.append(f"**{display_name}:**")
                    summary_parts.append("")
                    
                    # Get content without the bold header
                    content = section_content[section].split(": ", 1)[1] if ": " in section_content[section] else section_content[section]
                    
                    # Split into points
                    sentences = re.split(r'(?<=[.!?])\s+', content)
                    for i, sentence in enumerate(sentences):
                        if sentence.strip():
                            if template["section_format"] == "bullets":
                                summary_parts.append(f"* {sentence.strip()}")
                            else:  # numbered
                                summary_parts.append(f"{i+1}. {sentence.strip()}")
                    
                    summary_parts.append("")
            
            summary_content = "\n".join(summary_parts)
            
        elif template["section_format"] == "section_headings":
            # Format with subsection headings
            summary_parts.append("")
            for section in required_sections:
                if section in section_content:
                    display_name = section.replace("_", " ").title()
                    summary_parts.append(f"### {display_name}")
                    summary_parts.append("")
                    
                    # Get content without the bold header
                    content = section_content[section].split(": ", 1)[1] if ": " in section_content[section] else section_content[section]
                    summary_parts.append(content)
                    summary_parts.append("")
            
            summary_content = "\n".join(summary_parts)
        
        # Format using the template
        return self.format_executive_summary(summary_content, template_name)