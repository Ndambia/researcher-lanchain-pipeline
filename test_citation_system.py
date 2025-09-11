"""
Test module for the Citation Management System.

This module tests the functionality of the CitationService and related components
to ensure they work as expected and integrate properly with the enhanced core architecture.
"""

import unittest
from datetime import datetime
from citation_system import (
    CitationService,
    Source,
    Author,
    SourceType,
    Citation,
    CITATION_STYLES,
    ContextManager
)


class TestCitationService(unittest.TestCase):
    """Test cases for the CitationService class."""
    
    def setUp(self):
        """Set up test environment before each test method."""
        self.context_manager = ContextManager()
        self.citation_service = CitationService(style="APA")
        self.citation_service.initialize(self.context_manager)
        
        # Add some test sources
        self.test_sources = self._create_test_sources()
    
    def _create_test_sources(self):
        """Create test sources for use in tests."""
        sources = {}
        
        # Book source
        book_data = {
            "title": "Advanced Python Programming",
            "authors": [
                {"first_name": "Jane", "last_name": "Smith"},
                {"first_name": "John", "last_name": "Doe"}
            ],
            "year": 2022,
            "publisher": "Tech Publishing",
            "source_type": "book"
        }
        sources["book"] = self.citation_service.add_source(book_data)
        
        # Journal article source
        article_data = {
            "title": "Machine Learning Applications in Natural Language Processing",
            "authors": [
                {"first_name": "Alice", "last_name": "Johnson"},
                {"first_name": "Bob", "last_name": "Williams"},
                {"first_name": "Carol", "last_name": "Brown"}
            ],
            "year": 2021,
            "journal": "Journal of Artificial Intelligence",
            "volume": "15",
            "issue": "3",
            "pages": "122-145",
            "doi": "10.1234/jair.2021.15.3.122",
            "source_type": "article"
        }
        sources["article"] = self.citation_service.add_source(article_data)
        
        # Website source
        website_data = {
            "title": "Best Practices for Python Development",
            "authors": [
                {"first_name": "David", "last_name": "Green"}
            ],
            "year": 2023,
            "url": "https://pythonbestpractices.com",
            "accessed_date": datetime.now().isoformat(),
            "source_type": "website"
        }
        sources["website"] = self.citation_service.add_source(website_data)
        
        return sources
    
    def test_service_initialization(self):
        """Test that the service initializes correctly."""
        self.assertEqual(self.citation_service.style, "APA")
        self.assertIsNotNone(self.citation_service.source_manager)
        self.assertIsNotNone(self.citation_service.citation_formatter)
        self.assertIsNotNone(self.citation_service.bibliography_generator)
        self.assertIsNotNone(self.citation_service.citation_validator)
    
    def test_add_source(self):
        """Test adding a source."""
        source_data = {
            "title": "Test Source",
            "authors": [
                {"first_name": "Test", "last_name": "Author"}
            ],
            "year": 2023
        }
        
        source_id = self.citation_service.add_source(source_data)
        self.assertIsNotNone(source_id)
        
        # Verify source was added
        source = self.citation_service.source_manager.get_source(source_id)
        self.assertEqual(source.title, "Test Source")
        self.assertEqual(len(source.authors), 1)
        self.assertEqual(source.authors[0].first_name, "Test")
        self.assertEqual(source.authors[0].last_name, "Author")
    
    def test_create_citation(self):
        """Test creating a citation."""
        # Get a source ID
        source_id = self.test_sources["book"]
        
        # Create a citation
        citation = self.citation_service.create_citation(
            source_id=source_id,
            context="Example context",
            page="42",
            quote="This is a quote from the book."
        )
        
        self.assertIsNotNone(citation)
        self.assertEqual(citation["source_id"], source_id)
        self.assertEqual(citation["page"], "42")
        self.assertEqual(citation["quote"], "This is a quote from the book.")
        self.assertIsNotNone(citation["formatted_text"])
        
        # Check if the citation was registered
        citation_id = citation["citation_id"]
        self.assertIn(source_id, self.citation_service.citation_validator.citation_source_map)
        self.assertIn(citation_id, self.citation_service.citation_validator.citation_source_map[source_id])
    
    def test_generate_citation(self):
        """Test generating an in-text citation."""
        # Get a source ID
        source_id = self.test_sources["article"]
        
        # Generate a citation
        citation_text = self.citation_service.generate_citation(source_id, page="130")
        
        self.assertIsNotNone(citation_text)
        self.assertIn("Johnson et al.", citation_text)  # APA style for 3+ authors
        self.assertIn("2021", citation_text)  # Year should be included
    
    def test_generate_bibliography(self):
        """Test generating a bibliography."""
        # Create citations to ensure sources are cited
        for source_id in self.test_sources.values():
            self.citation_service.create_citation(source_id)
        
        # Generate bibliography
        bibliography = self.citation_service.generate_bibliography()
        
        self.assertIsNotNone(bibliography)
        self.assertNotEqual(bibliography, "")
        
        # Check if all sources are included
        self.assertIn("Smith", bibliography)  # Book author
        self.assertIn("Johnson", bibliography)  # Article author
        self.assertIn("Green", bibliography)  # Website author
        
        # Check formatting
        self.assertIn("Advanced Python Programming", bibliography)  # Book title
        self.assertIn("Journal of Artificial Intelligence", bibliography)  # Journal name
        self.assertIn("https://pythonbestpractices.com", bibliography)  # Website URL
    
    def test_change_citation_style(self):
        """Test changing citation style."""
        # Start with APA
        source_id = self.test_sources["book"]
        apa_citation = self.citation_service.generate_citation(source_id)
        
        # Change to MLA
        self.citation_service.set_style("MLA")
        mla_citation = self.citation_service.generate_citation(source_id)
        
        # Citations should be different
        self.assertNotEqual(apa_citation, mla_citation)
        
        # Change to Chicago
        self.citation_service.set_style("CHICAGO")
        chicago_citation = self.citation_service.generate_citation(source_id)
        
        # Citations should be different
        self.assertNotEqual(apa_citation, chicago_citation)
        self.assertNotEqual(mla_citation, chicago_citation)
    
    def test_validate_document(self):
        """Test document citation validation."""
        # Create a source and citation
        source_id = self.test_sources["book"]
        citation = self.citation_service.create_citation(source_id)
        citation_text = citation["formatted_text"]
        
        # Create a document with the citation
        document = f"""
        This is a test document with a properly formatted citation {citation_text}.
        The citation should be recognized as valid.
        """
        
        # Validate document
        validation_results = self.citation_service.validate_document_citations(document)
        
        # Document should be valid
        self.assertTrue(validation_results["valid"])
        self.assertIn(source_id, validation_results["sources_cited"])
        
        # Test with invalid citation
        invalid_document = """
        This document has an invalid citation (Invalid Author, 2023) that should be detected.
        """
        
        invalid_results = self.citation_service.validate_document_citations(invalid_document)
        
        # Should have errors
        self.assertFalse(invalid_results["valid"])
        self.assertTrue(len(invalid_results["errors"]) > 0)
    
    def test_extract_citations(self):
        """Test extracting citations from text."""
        # Create text with various citation formats
        text = """
        APA style citations: (Smith & Doe, 2022) and Johnson et al. (2021, p. 130).
        MLA style: (Smith 42) and (Johnson 15).
        Chicago style: (Smith 2022, 42).
        IEEE style: [1] and [2, p. 25].
        """
        
        # Extract citations
        citations = self.citation_service.extract_citations(text)
        
        # Should find multiple citations
        self.assertTrue(len(citations) > 0)
        
        # Check if specific formats were found
        formats_found = 0
        for citation_text in citations.keys():
            if "(Smith & Doe, 2022)" in citation_text:
                formats_found += 1
            elif "Johnson et al. (2021" in citation_text:
                formats_found += 1
            elif "(Smith 42)" in citation_text:
                formats_found += 1
            elif "(Smith 2022" in citation_text:
                formats_found += 1
            elif "[1]" in citation_text or "[2, p. 25]" in citation_text:
                formats_found += 1
                
        self.assertTrue(formats_found > 0, "Failed to extract citations in different formats")


if __name__ == "__main__":
    unittest.main()