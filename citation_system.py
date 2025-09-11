"""
Citation Management System

This module implements a comprehensive citation management system that integrates
with the enhanced content generation pipeline. It provides capabilities for:
1. Managing bibliographic sources
2. Generating properly formatted in-text citations
3. Creating bibliographies in various citation styles
4. Validating citations throughout documents
5. Extracting and normalizing existing citations

The system supports multiple citation styles (APA, MLA, Chicago, etc.) and
integrates with the Pipeline and ContextManager.
"""

import re
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple, Union
from enum import Enum
from dataclasses import dataclass, field

# Define our own classes for now since enhanced_core.py seems to have issues
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional

class ContextManager:
    """Simplified ContextManager for citation system."""
    
    def __init__(self):
        self.context = {}
    
    def update(self, key: str, value: Any) -> None:
        """Update specific context data."""
        self.context[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve specific context data."""
        return self.context.get(key, default)

class Service(ABC):
    """Base interface for all services."""
    
    def __init__(self, service_id: str = None, name: str = None, description: str = None):
        self.service_id = service_id or str(uuid.uuid4())
        self.name = name or self.__class__.__name__
        self.description = description or f"{self.name} service"
        self.initialized = False
    
    def initialize(self, context_manager: 'ContextManager') -> bool:
        """Initialize the service with the context manager."""
        self.initialized = True
        return True

# -----------------------------------------------------------------------------
# Data Structures
# -----------------------------------------------------------------------------

class SourceType(Enum):
    """Enumeration of supported source types."""
    BOOK = "book"
    ARTICLE = "article"
    JOURNAL = "journal"
    WEBSITE = "website"
    REPORT = "report"
    CONFERENCE = "conference"
    THESIS = "thesis"
    OTHER = "other"


@dataclass
class Author:
    """Represents an author of a source."""
    last_name: str
    first_name: str
    middle_name: Optional[str] = None
    
    @property
    def first_initial(self) -> str:
        """Get the first initial of the author."""
        return self.first_name[0] if self.first_name else ""
    
    @property
    def middle_initial(self) -> str:
        """Get the middle initial of the author."""
        return self.middle_name[0] if self.middle_name else ""
    
    @property
    def full_name(self) -> str:
        """Get the full name of the author."""
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"
    
    @property
    def apa_format(self) -> str:
        """Format the author name in APA style."""
        if self.middle_name:
            return f"{self.last_name}, {self.first_initial}. {self.middle_initial}."
        return f"{self.last_name}, {self.first_initial}."
    
    @property
    def mla_format(self) -> str:
        """Format the author name in MLA style."""
        return f"{self.last_name}, {self.first_name}"
    
    @property
    def chicago_format(self) -> str:
        """Format the author name in Chicago style."""
        if self.middle_name:
            return f"{self.last_name}, {self.first_name} {self.middle_name}"
        return f"{self.last_name}, {self.first_name}"


@dataclass
class Source:
    """Represents a bibliographic source."""
    source_id: str
    title: str
    authors: List[Author]
    year: Optional[int] = None
    source_type: SourceType = SourceType.OTHER
    publisher: Optional[str] = None
    journal: Optional[str] = None
    volume: Optional[str] = None
    issue: Optional[str] = None
    pages: Optional[str] = None
    url: Optional[str] = None
    doi: Optional[str] = None
    accessed_date: Optional[datetime] = None
    
    @property
    def author_list(self) -> List[str]:
        """Get list of author names."""
        return [author.full_name for author in self.authors]
    
    @property
    def primary_author(self) -> Optional[Author]:
        """Get the primary (first) author."""
        if self.authors:
            return self.authors[0]
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert source to dictionary."""
        return {
            "source_id": self.source_id,
            "title": self.title,
            "authors": [
                {
                    "first_name": author.first_name,
                    "middle_name": author.middle_name,
                    "last_name": author.last_name
                }
                for author in self.authors
            ],
            "year": self.year,
            "source_type": self.source_type.value if self.source_type else None,
            "publisher": self.publisher,
            "journal": self.journal,
            "volume": self.volume,
            "issue": self.issue,
            "pages": self.pages,
            "url": self.url,
            "doi": self.doi,
            "accessed_date": self.accessed_date.isoformat() if self.accessed_date else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Source':
        """Create a Source from a dictionary."""
        authors = [
            Author(
                first_name=author.get("first_name", ""),
                middle_name=author.get("middle_name"),
                last_name=author.get("last_name", "")
            )
            for author in data.get("authors", [])
        ]
        
        source_type = data.get("source_type")
        if source_type:
            try:
                source_type = SourceType(source_type)
            except ValueError:
                source_type = SourceType.OTHER
                
        accessed_date = data.get("accessed_date")
        if accessed_date and isinstance(accessed_date, str):
            try:
                accessed_date = datetime.fromisoformat(accessed_date)
            except ValueError:
                accessed_date = None
                
        return cls(
            source_id=data.get("source_id", str(uuid.uuid4())),
            title=data.get("title", ""),
            authors=authors,
            year=data.get("year"),
            source_type=source_type,
            publisher=data.get("publisher"),
            journal=data.get("journal"),
            volume=data.get("volume"),
            issue=data.get("issue"),
            pages=data.get("pages"),
            url=data.get("url"),
            doi=data.get("doi"),
            accessed_date=accessed_date
        )


@dataclass
class Citation:
    """Represents a citation instance."""
    citation_id: str
    source_id: str
    page: Optional[str] = None
    quote: Optional[str] = None
    context: Optional[str] = None
    formatted_text: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert citation to dictionary."""
        return {
            "citation_id": self.citation_id,
            "source_id": self.source_id,
            "page": self.page,
            "quote": self.quote,
            "context": self.context,
            "formatted_text": self.formatted_text
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Citation':
        """Create a Citation from a dictionary."""
        return cls(
            citation_id=data.get("citation_id", str(uuid.uuid4())),
            source_id=data.get("source_id", ""),
            page=data.get("page"),
            quote=data.get("quote"),
            context=data.get("context"),
            formatted_text=data.get("formatted_text")
        )


# -----------------------------------------------------------------------------
# Citation Style Templates
# -----------------------------------------------------------------------------

# APA Style (7th Edition)
APA_STYLE = {
    "in_text": {
        "single_author": "{author_last_name} ({year})",
        "two_authors": "{author1_last_name} & {author2_last_name} ({year})",
        "multiple_authors": "{first_author_last_name} et al. ({year})",
        "with_page": "{author_last_name} ({year}, p. {page})",
        "multiple_authors_with_page": "{first_author_last_name} et al. ({year}, p. {page})",
        "no_author": "({title}, {year})",
        "no_date": "{author_last_name} (n.d.)",
        "with_quote": "{author_last_name} ({year}, p. {page}) stated, \"{quote}\""
    },
    "bibliography": {
        "book": "{authors}. ({year}). {title}. {publisher}.",
        "article": "{authors}. ({year}). {title}. {journal}, {volume}({issue}), {pages}.",
        "website": "{authors}. ({year}). {title}. Retrieved from {url}",
        "journal": "{authors}. ({year}). {title}. {journal}, {volume}({issue}), {pages}. {doi}",
        "report": "{authors}. ({year}). {title} ({report_number}). {publisher}.",
        "chapter": "{authors}. ({year}). {title}. In {editor} (Ed.), {book_title} (pp. {pages}). {publisher}."
    },
    "author_format": {
        "single": "{last_name}, {first_initial}.",
        "two": "{last_name1}, {first_initial1}., & {last_name2}, {first_initial2}.",
        "multiple": "{last_name1}, {first_initial1}., {last_name2}, {first_initial2}., & {last_name3}, {first_initial3}.",
        "many": "{last_name1}, {first_initial1}., {last_name2}, {first_initial2}., ... {last_name_last}, {first_initial_last}."
    }
}

# MLA Style (8th Edition)
MLA_STYLE = {
    "in_text": {
        "standard": "({author_last_name} {page})",
        "author_in_text": "{page}",
        "no_author": "({title} {page})",
        "with_quote": "{author_last_name} states, \"{quote}\" ({page})."
    },
    "bibliography": {
        "book": "{authors}. {title}. {publisher}, {year}.",
        "article": "{authors}. \"{title}.\" {journal}, vol. {volume}, no. {issue}, {year}, pp. {pages}.",
        "website": "{authors}. \"{title}.\" {site_title}, {publisher}, {date}, {url}. Accessed {accessed_date}.",
        "journal": "{authors}. \"{title}.\" {journal}, vol. {volume}, no. {issue}, {year}, pp. {pages}."
    },
    "author_format": {
        "single": "{last_name}, {first_name}",
        "two": "{last_name1}, {first_name1}, and {first_name2} {last_name2}",
        "multiple": "{last_name1}, {first_name1}, et al."
    }
}

# Chicago Style (17th Edition)
CHICAGO_STYLE = {
    "in_text": {
        "note_single_author": "{author_first_name} {author_last_name}, {title} ({publisher}, {year}), {page}.",
        "note_two_authors": "{author1_first_name} {author1_last_name} and {author2_first_name} {author2_last_name}, {title} ({publisher}, {year}), {page}.",
        "note_multiple_authors": "{first_author_first_name} {first_author_last_name} et al., {title} ({publisher}, {year}), {page}.",
        "author_date": "({author_last_name} {year}, {page})"
    },
    "bibliography": {
        "book": "{authors}. {year}. {title}. {publisher_location}: {publisher}.",
        "article": "{authors}. {year}. \"{title}.\" {journal} {volume}, no. {issue} ({month}): {pages}.",
        "website": "{authors}. {year}. \"{title}.\" {site_title}. {publisher}. {url}."
    },
    "author_format": {
        "single": "{last_name}, {first_name}",
        "two": "{last_name1}, {first_name1}, and {first_name2} {last_name2}",
        "multiple": "{last_name1}, {first_name1}, {first_name2} {last_name2}, and {first_name3} {last_name3}",
        "many": "{last_name1}, {first_name1}, et al."
    }
}

# IEEE Style
IEEE_STYLE = {
    "in_text": {
        "standard": "[{citation_number}]",
        "with_page": "[{citation_number}, p. {page}]"
    },
    "bibliography": {
        "book": "[{citation_number}] {initials}. {last_names}, {title}. {publisher_location}: {publisher}, {year}.",
        "article": "[{citation_number}] {initials}. {last_names}, \"{title},\" {journal}, vol. {volume}, no. {issue}, pp. {pages}, {month} {year}.",
        "website": "[{citation_number}] {initials}. {last_names}, \"{title},\" {date}. [Online]. Available: {url}. [Accessed: {accessed_date}]."
    },
    "author_format": {
        "standard": "{first_initial}. {last_name}"
    }
}

# Dictionary of available citation styles
CITATION_STYLES = {
    "APA": APA_STYLE,
    "MLA": MLA_STYLE,
    "CHICAGO": CHICAGO_STYLE,
    "IEEE": IEEE_STYLE
}


# -----------------------------------------------------------------------------
# Core Components
# -----------------------------------------------------------------------------

class SourceManager:
    """Manages source metadata and persistent storage."""
    
    def __init__(self):
        """Initialize the source manager."""
        self.sources: Dict[str, Source] = {}
    
    def add_source(self, source_data: Dict[str, Any]) -> str:
        """
        Add a source to the database and return source ID.
        
        Args:
            source_data: Dictionary containing source metadata
            
        Returns:
            Source ID string
        """
        # Generate ID if not provided
        source_id = source_data.get("source_id", str(uuid.uuid4()))
        source_data["source_id"] = source_id
        
        # Process authors
        authors_data = source_data.get("authors", [])
        if isinstance(authors_data, list):
            # Convert any string authors to structured format
            authors = []
            for author in authors_data:
                if isinstance(author, str):
                    # Try to parse from string format
                    parts = author.split()
                    if len(parts) >= 2:
                        last_name = parts[-1]
                        first_name = parts[0]
                        middle_name = " ".join(parts[1:-1]) if len(parts) > 2 else None
                        authors.append({
                            "first_name": first_name,
                            "middle_name": middle_name,
                            "last_name": last_name
                        })
                else:
                    authors.append(author)
            source_data["authors"] = authors
        
        # Create source object
        source = Source.from_dict(source_data)
        self.sources[source_id] = source
        return source_id
    
    def get_source(self, source_id: str) -> Optional[Source]:
        """
        Retrieve source data by ID.
        
        Args:
            source_id: The unique identifier for the source
            
        Returns:
            Source object if found, None otherwise
        """
        return self.sources.get(source_id)
    
    def update_source(self, source_id: str, updated_data: Dict[str, Any]) -> bool:
        """
        Update source information.
        
        Args:
            source_id: The unique identifier for the source
            updated_data: Dictionary containing updated fields
            
        Returns:
            True if update successful, False otherwise
        """
        if source_id not in self.sources:
            return False
        
        # Get existing source data
        current_source = self.sources[source_id]
        current_data = current_source.to_dict()
        
        # Update with new data
        current_data.update(updated_data)
        
        # Create updated source
        updated_source = Source.from_dict(current_data)
        self.sources[source_id] = updated_source
        return True
    
    def delete_source(self, source_id: str) -> bool:
        """
        Remove a source from the database.
        
        Args:
            source_id: The unique identifier for the source
            
        Returns:
            True if deletion successful, False otherwise
        """
        if source_id in self.sources:
            del self.sources[source_id]
            return True
        return False
    
    def search_sources(self, query: Dict[str, Any]) -> List[Source]:
        """
        Search sources by metadata fields.
        
        Args:
            query: Dictionary of search criteria
            
        Returns:
            List of matching Source objects
        """
        results = []
        
        for source in self.sources.values():
            match = True
            source_dict = source.to_dict()
            
            for key, value in query.items():
                if key == "author":
                    # Special case for author search
                    author_match = False
                    for author in source.authors:
                        if (value.lower() in author.first_name.lower() or 
                            value.lower() in author.last_name.lower() or
                            value.lower() in author.full_name.lower()):
                            author_match = True
                            break
                    if not author_match:
                        match = False
                        break
                elif key in source_dict:
                    source_value = source_dict[key]
                    if isinstance(source_value, str) and isinstance(value, str):
                        if value.lower() not in source_value.lower():
                            match = False
                            break
                    elif source_value != value:
                        match = False
                        break
            
            if match:
                results.append(source)
                
        return results
    
    def import_sources(self, source_file: str, format: str = "bibtex") -> List[str]:
        """
        Import sources from BibTeX or other citation formats.
        
        Args:
            source_file: Path to the source file
            format: Format of the source file
            
        Returns:
            List of imported source IDs
        """
        # This is a placeholder for actual implementation
        # Would need to use a library like pybtex for BibTeX parsing
        return []
    
    def export_sources(self, source_ids: List[str] = None, format: str = "bibtex") -> str:
        """
        Export sources to BibTeX or other citation formats.
        
        Args:
            source_ids: List of source IDs to export (None for all)
            format: Format to export to
            
        Returns:
            Formatted export string
        """
        # This is a placeholder for actual implementation
        return ""
    
    def get_all_sources(self) -> List[Source]:
        """
        Get all sources in the database.
        
        Returns:
            List of all Source objects
        """
        return list(self.sources.values())


class CitationFormatter:
    """Formats citations according to various academic styles."""
    
    def __init__(self, style: str = "APA"):
        """
        Initialize with default style.
        
        Args:
            style: Citation style to use (APA, MLA, Chicago, IEEE)
        """
        self.style = style
        self.style_template = self.load_style_template(style)
    
    def set_style(self, style: str) -> None:
        """
        Change citation style.
        
        Args:
            style: New citation style
        """
        self.style = style
        self.style_template = self.load_style_template(style)
    
    def format_citation(self, source: Source, page: Optional[str] = None, quote: Optional[str] = None) -> str:
        """
        Format an in-text citation.
        
        Args:
            source: Source object
            page: Page number(s)
            quote: Direct quotation text
            
        Returns:
            Formatted citation string
        """
        if not source:
            return "[Citation Error: No Source]"
        
        # Get the appropriate template
        in_text = self.style_template.get("in_text", {})
        
        # Determine which citation format to use
        format_key = "standard"
        if self.style == "APA":
            # First determine the author format
            if len(source.authors) == 0:
                format_key = "no_author"
            elif len(source.authors) == 1:
                format_key = "single_author"
            elif len(source.authors) == 2:
                format_key = "two_authors"
            else:
                format_key = "multiple_authors"
            
            # Then check for special cases
            if not source.year:
                format_key = "no_date"
            elif quote:
                format_key = "with_quote"
            elif page:
                if format_key == "multiple_authors":
                    format_key = "multiple_authors_with_page"
                else:
                    format_key = "with_page"
        elif self.style == "MLA":
            format_key = "standard"
            if quote:
                format_key = "with_quote"
        elif self.style == "CHICAGO":
            format_key = "note_single_author" if len(source.authors) == 1 else "author_date"
        elif self.style == "IEEE":
            format_key = "with_page" if page else "standard"
        
        # Get the template string
        template = in_text.get(format_key, "[{author_last_name}, {year}]")
        
        # Prepare the values for the template
        values = {}
        
        # Add author information
        if source.authors:
            primary = source.authors[0]
            values["author_last_name"] = primary.last_name
            values["author_first_name"] = primary.first_name
            values["first_author_last_name"] = primary.last_name
            values["first_author_first_name"] = primary.first_name
            
            if len(source.authors) > 1:
                second = source.authors[1]
                values["author1_last_name"] = primary.last_name
                values["author1_first_name"] = primary.first_name
                values["author2_last_name"] = second.last_name
                values["author2_first_name"] = second.first_name
        else:
            values["author_last_name"] = "Unknown"
            values["author_first_name"] = ""
        
        # Add other source information
        values["year"] = str(source.year) if source.year else "n.d."
        values["title"] = source.title
        values["publisher"] = source.publisher or ""
        values["page"] = page or ""
        values["quote"] = quote or ""
        
        # Format the citation
        try:
            formatted = template.format(**values)
            return formatted
        except KeyError as e:
            return f"[Citation Error: Missing {e}]"
    
    def format_footnote(self, source: Source, page: Optional[str] = None) -> str:
        """
        Format a footnote citation.
        
        Args:
            source: Source object
            page: Page number(s)
            
        Returns:
            Formatted footnote string
        """
        # For Chicago style, use note format
        if self.style == "CHICAGO":
            in_text = self.style_template.get("in_text", {})
            if len(source.authors) == 1:
                template = in_text.get("note_single_author", "")
            elif len(source.authors) == 2:
                template = in_text.get("note_two_authors", "")
            else:
                template = in_text.get("note_multiple_authors", "")
                
            # Prepare values
            values = {}
            if source.authors:
                primary = source.authors[0]
                values["author_first_name"] = primary.first_name
                values["author_last_name"] = primary.last_name
                values["first_author_first_name"] = primary.first_name
                values["first_author_last_name"] = primary.last_name
                
                if len(source.authors) > 1:
                    second = source.authors[1]
                    values["author1_first_name"] = primary.first_name
                    values["author1_last_name"] = primary.last_name
                    values["author2_first_name"] = second.first_name
                    values["author2_last_name"] = second.last_name
            
            values["title"] = source.title
            values["publisher"] = source.publisher or ""
            values["year"] = str(source.year) if source.year else "n.d."
            values["page"] = page or ""
            
            try:
                return template.format(**values)
            except KeyError:
                return f"{source.title}, p. {page}"
        else:
            # For non-Chicago styles, just use regular citation
            return self.format_citation(source, page)
    
    def generate_citation_key(self, source: Source) -> str:
        """
        Generate a unique citation key for the source.
        
        Args:
            source: Source object
            
        Returns:
            Citation key string
        """
        if not source.authors:
            # Use title for sources without authors
            first_word = source.title.split()[0].lower() if source.title else "unknown"
            year = str(source.year) if source.year else "nd"
            return f"{first_word}{year}"
        
        # Use first author's last name
        author = source.authors[0]
        last_name = author.last_name.lower()
        year = str(source.year) if source.year else "nd"
        
        # Add disambiguator if there are multiple authors
        if len(source.authors) > 1:
            return f"{last_name}etal{year}"
        
        return f"{last_name}{year}"
    
    def load_style_template(self, style: str) -> Dict[str, Any]:
        """
        Load citation style template.
        
        Args:
            style: Style name
            
        Returns:
            Style template dictionary
        """
        style = style.upper()
        if style in CITATION_STYLES:
            return CITATION_STYLES[style]
        
        # Default to APA if style not found
        return CITATION_STYLES["APA"]


class BibliographyGenerator:
    """Generates formatted bibliographies and reference lists."""
    
    def __init__(self, style: str = "APA"):
        """
        Initialize with default style.
        
        Args:
            style: Bibliography style to use (APA, MLA, Chicago, IEEE)
        """
        self.style = style
        self.style_template = self._load_style_template(style)
    
    def set_style(self, style: str) -> None:
        """
        Change bibliography style.
        
        Args:
            style: New bibliography style
        """
        self.style = style
        self.style_template = self._load_style_template(style)
    
    def generate(self, sources: List[Source]) -> str:
        """
        Generate a complete bibliography from sources.
        
        Args:
            sources: List of Source objects
            
        Returns:
            Formatted bibliography string
        """
        if not sources:
            return ""
        
        # Sort entries
        sorted_sources = self.sort_entries(sources)
        
        # Format each entry
        entries = [self.format_entry(source) for source in sorted_sources]
        
        # Combine entries
        if self.style == "APA" or self.style == "MLA":
            return "\n\n".join(entries)
        elif self.style == "CHICAGO":
            return "\n\n".join(entries)
        elif self.style == "IEEE":
            # IEEE uses numbered references
            numbered_entries = []
            for i, entry in enumerate(entries, 1):
                # Remove existing numbering if any
                if entry.startswith('['):
                    parts = entry.split(']', 1)
                    if len(parts) > 1:
                        entry = parts[1].lstrip()
                numbered_entries.append(f"[{i}] {entry}")
            return "\n".join(numbered_entries)
        else:
            return "\n\n".join(entries)
    
    def format_entry(self, source: Source) -> str:
        """
        Format a single bibliography entry.
        
        Args:
            source: Source object
            
        Returns:
            Formatted bibliography entry
        """
        if not source:
            return "[Error: Invalid Source]"
        
        # Get the appropriate template based on source type
        bib_templates = self.style_template.get("bibliography", {})
        author_templates = self.style_template.get("author_format", {})
        
        # Determine source type
        source_type = source.source_type.value if source.source_type else "other"
        
        # Map source type to template key
        template_key = source_type
        if source_type not in bib_templates:
            # Use default templates based on source properties
            if source.journal:
                template_key = "article" if source.volume or source.issue else "journal"
            elif source.url and not source.publisher:
                template_key = "website"
            else:
                template_key = "book"
        
        # Get template
        template = bib_templates.get(template_key, bib_templates.get("book", "{authors}. ({year}). {title}."))
        
        # Format authors based on style
        authors_str = self._format_authors(source.authors)
        
        # Prepare values for template
        values = {
            "authors": authors_str,
            "year": str(source.year) if source.year else "n.d.",
            "title": source.title,
            "publisher": source.publisher or "",
            "journal": source.journal or "",
            "volume": source.volume or "",
            "issue": source.issue or "",
            "pages": source.pages or "",
            "url": source.url or "",
            "doi": f"https://doi.org/{source.doi}" if source.doi else "",
            "accessed_date": source.accessed_date.strftime("%B %d, %Y") if source.accessed_date else ""
        }
        
        # Format the entry
        try:
            return template.format(**values)
        except KeyError as e:
            # Fall back to a simple format if template has missing keys
            return f"{authors_str}. ({values['year']}). {values['title']}."
    
    def sort_entries(self, sources: List[Source], sort_method: str = "author") -> List[Source]:
        """
        Sort bibliography entries by specified method.
        
        Args:
            sources: List of Source objects
            sort_method: Sorting method (author, year, title)
            
        Returns:
            Sorted list of Source objects
        """
        if sort_method == "author":
            # Sort by primary author last name
            return sorted(sources, key=lambda s: s.primary_author.last_name.lower() if s.primary_author else "zzzz")
        elif sort_method == "year":
            # Sort by year, then author
            return sorted(sources, key=lambda s: (s.year or 9999, 
                                                s.primary_author.last_name.lower() if s.primary_author else "zzzz"))
        elif sort_method == "title":
            # Sort by title
            return sorted(sources, key=lambda s: s.title.lower())
        else:
            # Default to author sorting
            return sorted(sources, key=lambda s: s.primary_author.last_name.lower() if s.primary_author else "zzzz")
    
    def group_entries(self, sources: List[Source], grouping: str = "none") -> Dict[str, List[Source]]:
        """
        Group bibliography entries.
        
        Args:
            sources: List of Source objects
            grouping: Grouping method (none, type, year)
            
        Returns:
            Dictionary of grouped Source objects
        """
        if grouping == "none":
            return {"all": sources}
        
        groups = {}
        
        if grouping == "type":
            # Group by source type
            for source in sources:
                source_type = source.source_type.value if source.source_type else "other"
                if source_type not in groups:
                    groups[source_type] = []
                groups[source_type].append(source)
        elif grouping == "year":
            # Group by publication year
            for source in sources:
                year = str(source.year) if source.year else "Unknown"
                if year not in groups:
                    groups[year] = []
                groups[year].append(source)
        
        return groups
    
    def _format_authors(self, authors: List[Author]) -> str:
        """
        Format authors based on current style.
        
        Args:
            authors: List of Author objects
            
        Returns:
            Formatted author string
        """
        if not authors:
            return "Unknown"
        
        author_templates = self.style_template.get("author_format", {})
        
        if self.style == "APA":
            # APA Style
            if len(authors) == 1:
                template = author_templates.get("single", "{last_name}, {first_initial}.")
                author = authors[0]
                return template.format(last_name=author.last_name, first_initial=author.first_initial)
            elif len(authors) == 2:
                template = author_templates.get("two", "{last_name1}, {first_initial1}., & {last_name2}, {first_initial2}.")
                return template.format(
                    last_name1=authors[0].last_name, first_initial1=authors[0].first_initial,
                    last_name2=authors[1].last_name, first_initial2=authors[1].first_initial
                )
            elif len(authors) <= 7:
                # APA 7th uses up to 7 authors
                names = []
                for author in authors[:-1]:
                    names.append(f"{author.last_name}, {author.first_initial}.")
                last = authors[-1]
                return ", ".join(names) + f", & {last.last_name}, {last.first_initial}."
            else:
                # For 8+ authors, list first 6, then ... and final author
                names = []
                for author in authors[:6]:
                    names.append(f"{author.last_name}, {author.first_initial}.")
                last = authors[-1]
                return ", ".join(names) + f", ... {last.last_name}, {last.first_initial}."
        
        elif self.style == "MLA":
            # MLA Style
            if len(authors) == 1:
                template = author_templates.get("single", "{last_name}, {first_name}")
                author = authors[0]
                return template.format(last_name=author.last_name, first_name=author.first_name)
            elif len(authors) == 2:
                template = author_templates.get("two", "{last_name1}, {first_name1}, and {first_name2} {last_name2}")
                return template.format(
                    last_name1=authors[0].last_name, first_name1=authors[0].first_name,
                    first_name2=authors[1].first_name, last_name2=authors[1].last_name
                )
            else:
                template = author_templates.get("multiple", "{last_name1}, {first_name1}, et al.")
                return template.format(
                    last_name1=authors[0].last_name, first_name1=authors[0].first_name
                )
        
        elif self.style == "CHICAGO":
            # Chicago Style
            if len(authors) == 1:
                template = author_templates.get("single", "{last_name}, {first_name}")
                author = authors[0]
                return template.format(last_name=author.last_name, first_name=author.first_name)
            elif len(authors) == 2:
                template = author_templates.get("two", "{last_name1}, {first_name1}, and {first_name2} {last_name2}")
                return template.format(
                    last_name1=authors[0].last_name, first_name1=authors[0].first_name,
                    first_name2=authors[1].first_name, last_name2=authors[1].last_name
                )
            elif len(authors) <= 4:
                # Chicago lists all authors up to 4
                names = []
                for author in authors[:-1]:
                    names.append(f"{author.last_name}, {author.first_name}")
                last = authors[-1]
                return ", ".join(names) + f", and {last.first_name} {last.last_name}"
            else:
                # For 5+ authors, use first author + et al.
                template = author_templates.get("many", "{last_name1}, {first_name1}, et al.")
                return template.format(
                    last_name1=authors[0].last_name, first_name1=authors[0].first_name
                )
        
        elif self.style == "IEEE":
            # IEEE Style - list of initials followed by last names
            names = []
            for author in authors:
                initials = f"{author.first_initial}."
                if author.middle_initial:
                    initials += f" {author.middle_initial}."
                names.append(f"{initials} {author.last_name}")
            
            return ", ".join(names)
        
        else:
            # Default format: last name, first name
            return ", ".join([f"{author.last_name}, {author.first_name}" for author in authors])
    
    def _load_style_template(self, style: str) -> Dict[str, Any]:
        """
        Load bibliography style template.
        
        Args:
            style: Style name
            
        Returns:
            Style template dictionary
        """
        style = style.upper()
        if style in CITATION_STYLES:
            return CITATION_STYLES[style]
        
        # Default to APA if style not found
        return CITATION_STYLES["APA"]


class CitationValidator:
    """Validates citation usage and formatting in documents."""
    
    def __init__(self):
        """Initialize the citation validator."""
        self.citations: Dict[str, Citation] = {}
        self.citation_source_map: Dict[str, Set[str]] = {}  # Maps source IDs to citation IDs
    
    def register_citation(self, source_id: str, context: Optional[str], citation: Dict[str, Any]) -> str:
        """
        Register a citation instance for tracking.
        
        Args:
            source_id: Source identifier
            context: Context where citation is used
            citation: Citation data
            
        Returns:
            Citation ID
        """
        citation_id = citation.get("citation_id", str(uuid.uuid4()))
        
        # Create Citation object
        citation_obj = Citation(
            citation_id=citation_id,
            source_id=source_id,
            page=citation.get("page"),
            quote=citation.get("quote"),
            context=context,
            formatted_text=citation.get("formatted_text")
        )
        
        # Store citation
        self.citations[citation_id] = citation_obj
        
        # Update source mapping
        if source_id not in self.citation_source_map:
            self.citation_source_map[source_id] = set()
        self.citation_source_map[source_id].add(citation_id)
        
        return citation_id
    
    def get_cited_sources(self) -> List[str]:
        """
        Get list of all sources that have been cited.
        
        Returns:
            List of source IDs
        """
        return list(self.citation_source_map.keys())
    
    def validate_document(self, document_text: str, source_manager: SourceManager) -> Dict[str, Any]:
        """
        Validate all citations in a document.
        
        Args:
            document_text: Document content with citations
            source_manager: SourceManager instance
            
        Returns:
            Dictionary with validation results
        """
        results = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "citations_found": [],
            "sources_cited": set()
        }
        
        # Extract citations from document
        extracted_citations = self.extract_citations(document_text)
        results["citations_found"] = extracted_citations
        
        # Check for common citation issues
        if not extracted_citations:
            results["warnings"].append("No citations found in document.")
        
        # Validate extracted citations
        for citation_text, positions in extracted_citations.items():
            # Try to identify the source
            source_id = None
            citation_valid = False
            
            # Check if this is a known formatted citation
            for cid, citation in self.citations.items():
                if citation.formatted_text and (citation.formatted_text in citation_text or citation_text in citation.formatted_text):
                    source_id = citation.source_id
                    citation_valid = True
                    results["sources_cited"].add(source_id)
                    break
            
            if not citation_valid:
                # Try to match citation to sources by author/year pattern
                # This is a simplified approach - would need more complex parsing
                author_year_match = re.search(r'\(([^)]+),\s*(\d{4})\)', citation_text)
                if author_year_match:
                    author = author_year_match.group(1)
                    year = author_year_match.group(2)
                    
                    # Search sources for this author/year
                    for src_id, source in source_manager.sources.items():
                        if (source.year and str(source.year) == year and
                            any(author.lower() in a.last_name.lower() for a in source.authors)):
                            source_id = src_id
                            citation_valid = True
                            results["sources_cited"].add(source_id)
                            break
            
            if not citation_valid:
                results["errors"].append({
                    "type": "unmatched_citation",
                    "citation": citation_text,
                    "positions": positions
                })
                results["valid"] = False
        
        # Check for sources in bibliography that aren't cited
        # (This would require parsing the bibliography section)
        
        return results
    
    def extract_citations(self, text: str) -> Dict[str, List[int]]:
        """
        Extract citations from text using regex patterns.
        
        Args:
            text: Text containing citations
            
        Returns:
            Dictionary mapping citation text to positions
        """
        citations = {}
        
        # Pattern for APA style citations
        apa_patterns = [
            r'\(([A-Za-z\s]+(?:et al\.)?(?:,\s*&\s*[A-Za-z\s]+)?,\s*\d{4}[a-z]?(?:,\s*p\.?\s*\d+(?:-\d+)?)?\))',  # (Author, 2020) or (Author & Author, 2020, p. 25)
            r'([A-Za-z]+(?:et al\.)?)\s+\((\d{4}[a-z]?)\)',  # Author (2020)
            r'([A-Za-z]+(?:et al\.)?)\s+\((\d{4}[a-z]?),\s*p\.?\s*(\d+(?:-\d+)?)\)'  # Author (2020, p. 25)
        ]
        
        # Pattern for MLA style citations
        mla_patterns = [
            r'\(([A-Za-z\s]+)\s+(\d+(?:-\d+)?)\)',  # (Author 25)
        ]
        
        # Pattern for Chicago author-date style
        chicago_patterns = [
            r'\(([A-Za-z\s]+(?:et al\.)?(?:,\s*[A-Za-z\s]+)?\s+\d{4},\s*\d+(?:-\d+)?)\)',  # (Author 2020, 25)
        ]
        
        # Pattern for IEEE style citations
        ieee_patterns = [
            r'\[(\d+)(?:,\s*p\.?\s*\d+(?:-\d+)?)?\]',  # [1] or [1, p. 25]
        ]
        
        # Combine all patterns
        all_patterns = apa_patterns + mla_patterns + chicago_patterns + ieee_patterns
        
        # Extract citations using each pattern
        for pattern in all_patterns:
            for match in re.finditer(pattern, text):
                citation_text = match.group(0)
                position = match.start()
                
                if citation_text not in citations:
                    citations[citation_text] = []
                
                citations[citation_text].append(position)
        
        return citations
    
    def check_missing_citations(self, claims: List[Dict[str, Any]], sources: List[Source]) -> List[Dict[str, Any]]:
        """
        Identify claims that may need citations.
        
        Args:
            claims: List of claim dictionaries
            sources: List of available sources
            
        Returns:
            List of claims that may need citations
        """
        uncited_claims = []
        
        for claim in claims:
            claim_text = claim.get("text", "")
            has_citation = claim.get("has_citation", False)
            
            if not has_citation and self._is_factual_claim(claim_text):
                # Check if we have any sources that might support this claim
                relevant_sources = self._find_relevant_sources(claim_text, sources)
                
                uncited_claims.append({
                    "claim": claim_text,
                    "potential_sources": [s.source_id for s in relevant_sources]
                })
                
        return uncited_claims
    
    def verify_citation_format(self, citation: str, style: str) -> Dict[str, Any]:
        """
        Verify citation follows the correct format.
        
        Args:
            citation: Citation text
            style: Citation style
            
        Returns:
            Dictionary with verification results
        """
        result = {
            "valid": False,
            "errors": []
        }
        
        # Check format based on style
        if style == "APA":
            # Basic APA format checks
            if re.match(r'\([A-Za-z]+(?:et al\.)?(?:,\s*&\s*[A-Za-z]+)?,\s*\d{4}[a-z]?(?:,\s*p\.?\s*\d+(?:-\d+)?)?\)', citation):
                result["valid"] = True
            elif re.match(r'[A-Za-z]+(?:et al\.)?(?:,\s*&\s*[A-Za-z]+)?\s+\(\d{4}[a-z]?(?:,\s*p\.?\s*\d+(?:-\d+)?)?\)', citation):
                result["valid"] = True
            else:
                result["errors"].append("Citation does not match APA format")
        
        elif style == "MLA":
            # Basic MLA format checks
            if re.match(r'\([A-Za-z]+\s+\d+(?:-\d+)?\)', citation):
                result["valid"] = True
            else:
                result["errors"].append("Citation does not match MLA format")
        
        elif style == "CHICAGO":
            # Basic Chicago format checks
            if re.match(r'\([A-Za-z]+\s+\d{4},\s*\d+(?:-\d+)?\)', citation):
                result["valid"] = True
            else:
                result["errors"].append("Citation does not match Chicago format")
        
        elif style == "IEEE":
            # Basic IEEE format checks
            if re.match(r'\[\d+(?:,\s*p\.?\s*\d+(?:-\d+)?)?\]', citation):
                result["valid"] = True
            else:
                result["errors"].append("Citation does not match IEEE format")
        
        return result
    
    def _is_factual_claim(self, text: str) -> bool:
        """
        Check if text contains a factual claim that would need citation.
        
        Args:
            text: Claim text
            
        Returns:
            True if text likely contains a factual claim
        """
        # This is a simplified approach - would need NLP for better results
        # Look for indicators of factual claims
        factual_indicators = [
            r'\b\d+%\b',  # Percentages
            r'\bin \d{4}\b',  # Years
            r'\baccording to\b',  # Attribution
            r'\bstudies show\b',  # Research reference
            r'\bresearch indicates\b',  # Research reference
            r'\bstatistics\b',  # Statistical claims
            r'\bproven\b',  # Proven facts
            r'\bestablished\b'  # Established facts
        ]
        
        for pattern in factual_indicators:
            if re.search(pattern, text, re.IGNORECASE):
                return True
                
        return False
    
    def _find_relevant_sources(self, claim_text: str, sources: List[Source]) -> List[Source]:
        """
        Find sources that might be relevant to a claim.
        
        Args:
            claim_text: The claim text
            sources: List of available sources
            
        Returns:
            List of potentially relevant sources
        """
        # This is a simplified approach - would need NLP for better results
        relevant_sources = []
        
        # Extract key terms (crude approach)
        words = re.findall(r'\b[A-Za-z]{3,}\b', claim_text.lower())
        key_terms = [w for w in words if w not in ['the', 'and', 'that', 'with', 'for', 'from', 'this']]
        
        for source in sources:
            # Check title for key terms
            title_lower = source.title.lower()
            if any(term in title_lower for term in key_terms):
                relevant_sources.append(source)
                continue
                
            # Could also check abstracts, keywords, etc. if available
                
        return relevant_sources


# -----------------------------------------------------------------------------
# Main Citation Service
# -----------------------------------------------------------------------------

class CitationService(Service):
    """Main service for managing citations throughout the content generation pipeline."""
    
    def __init__(self, style: str = "APA", service_id: str = None, name: str = None, description: str = None):
        """
        Initialize citation service with specified style.
        
        Args:
            style: Citation style to use (APA, MLA, Chicago, IEEE, etc.)
            service_id: Optional service ID
            name: Optional service name
            description: Optional service description
        """
        super().__init__(service_id, name, description)
        self.style = style
        self.source_manager = SourceManager()
        self.citation_formatter = CitationFormatter(style)
        self.bibliography_generator = BibliographyGenerator(style)
        self.citation_validator = CitationValidator()
    
    def initialize(self, context_manager: 'ContextManager') -> bool:
        """
        Initialize the service with the context manager.
        
        Args:
            context_manager: ContextManager instance
            
        Returns:
            True if initialization successful
        """
        # Get configuration from context
        config = context_manager.get("config", {})
        doc_config = config.get("document", {})
        
        # Set citation style from config if available
        if "citation_style" in doc_config:
            self.set_style(doc_config["citation_style"])
        
        # Initialize citation storage in context
        if "citations" not in context_manager.context:
            context_manager.update("citations", {
                "sources": {},
                "citations": {},
                "style": self.style
            })
        
        return super().initialize(context_manager)
    
    def add_source(self, source_data: Dict[str, Any]) -> str:
        """
        Add a source to the reference database.
        
        Args:
            source_data: Dictionary containing source metadata
            
        Returns:
            Source ID string
        """
        return self.source_manager.add_source(source_data)
    
    def generate_citation(self, source_id: str, page: Optional[str] = None) -> str:
        """
        Generate an in-text citation.
        
        Args:
            source_id: Source identifier
            page: Optional page number(s)
            
        Returns:
            Formatted citation string
        """
        source = self.source_manager.get_source(source_id)
        if not source:
            return f"[Unknown Source: {source_id}]"
        
        formatted_citation = self.citation_formatter.format_citation(source, page)
        
        # Create citation record
        citation_id = str(uuid.uuid4())
        citation = {
            "citation_id": citation_id,
            "source_id": source_id,
            "page": page,
            "formatted_text": formatted_citation
        }
        
        # Register citation
        self.citation_validator.register_citation(source_id, None, citation)
        
        return formatted_citation
    
    def format_bibliography(self) -> str:
        """
        Generate formatted bibliography based on citation style.
        
        Returns:
            Formatted bibliography string
        """
        # Get all cited sources
        cited_source_ids = self.citation_validator.get_cited_sources()
        if not cited_source_ids:
            return ""
        
        # Get source objects
        sources = []
        for source_id in cited_source_ids:
            source = self.source_manager.get_source(source_id)
            if source:
                sources.append(source)
        
        # Generate bibliography
        return self.bibliography_generator.generate(sources)
    
    def validate_citations(self, text: str) -> List[Dict[str, Any]]:
        """
        Validate all citations in text have corresponding references.
        
        Args:
            text: Document text with citations
            
        Returns:
            List of validation issues
        """
        validation_results = self.citation_validator.validate_document(text, self.source_manager)
        
        # Extract just the errors for the interface
        issues = []
        for error in validation_results.get("errors", []):
            issues.append(error)
        
        return issues
    
    def extract_citations(self, text: str) -> Dict[str, List[int]]:
        """
        Extract and normalize citations from text.
        
        Args:
            text: Text containing citations
            
        Returns:
            Dictionary mapping citation text to positions
        """
        return self.citation_validator.extract_citations(text)
    
    def register_source(self, source_data: Dict[str, Any]) -> str:
        """
        Register a new source in the system.
        
        Args:
            source_data: Source metadata
            
        Returns:
            Unique source identifier
        """
        return self.source_manager.add_source(source_data)
    
    def create_citation(self, source_id: str, context: Optional[str] = None, 
                        page: Optional[str] = None, quote: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a new citation for a given source.
        
        Args:
            source_id: Source identifier
            context: Context where citation is used
            page: Specific page being cited
            quote: Direct quotation text
            
        Returns:
            Citation data including formatted citation text
        """
        source = self.source_manager.get_source(source_id)
        if not source:
            return {"error": f"Source not found: {source_id}"}
        
        # Format the citation
        formatted_text = self.citation_formatter.format_citation(source, page, quote)
        
        # Create citation object
        citation_id = str(uuid.uuid4())
        citation = {
            "citation_id": citation_id,
            "source_id": source_id,
            "page": page,
            "quote": quote,
            "context": context,
            "formatted_text": formatted_text
        }
        
        # Register the citation
        self.citation_validator.register_citation(source_id, context, citation)
        
        return citation
    
    def generate_bibliography(self, cited_sources: List[str] = None) -> str:
        """
        Generate bibliography for all or specified sources.
        
        Args:
            cited_sources: List of source IDs to include (None for all cited)
            
        Returns:
            Formatted bibliography text
        """
        if cited_sources is None:
            cited_sources = self.citation_validator.get_cited_sources()
        
        sources = []
        for source_id in cited_sources:
            source = self.source_manager.get_source(source_id)
            if source:
                sources.append(source)
        
        return self.bibliography_generator.generate(sources)
    
    def validate_document_citations(self, document_text: str) -> Dict[str, Any]:
        """
        Validate all citations in a document.
        
        Args:
            document_text: Document content with citations
            
        Returns:
            Dictionary with validation results
        """
        return self.citation_validator.validate_document(document_text, self.source_manager)
    
    def set_style(self, style: str) -> None:
        """
        Change citation style.
        
        Args:
            style: New citation style to use
        """
        self.style = style
        self.citation_formatter.set_style(style)
        self.bibliography_generator.set_style(style)
    
    def get_source(self, source_id: str) -> Optional[Dict[str, Any]]:
        """
        Get source data by ID.
        
        Args:
            source_id: Source identifier
            
        Returns:
            Source data dictionary or None if not found
        """
        source = self.source_manager.get_source(source_id)
        if source:
            return source.to_dict()
        return None
    
    def get_all_sources(self) -> List[Dict[str, Any]]:
        """
        Get all registered sources.
        
        Returns:
            List of source data dictionaries
        """
        return [source.to_dict() for source in self.source_manager.get_all_sources()]
    
    def get_citation(self, citation_id: str) -> Optional[Dict[str, Any]]:
        """
        Get citation data by ID.
        
        Args:
            citation_id: Citation identifier
            
        Returns:
            Citation data dictionary or None if not found
        """
        citation = self.citation_validator.citations.get(citation_id)
        if citation:
            return citation.to_dict()
        return None
    
    def search_sources(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Search sources by metadata.
        
        Args:
            query: Search criteria
            
        Returns:
            List of matching source dictionaries
        """
        sources = self.source_manager.search_sources(query)
        return [source.to_dict() for source in sources]