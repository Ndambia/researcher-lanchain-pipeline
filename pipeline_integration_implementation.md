# Pipeline Integration Implementation

## Issue Analysis

The integration pipeline needs to be updated to effectively validate and fix document structure throughout the generation process. Currently, structure validation is performed but issues aren't properly addressed, resulting in validation failures.

## Proposed Code Changes

### 1. Update the `enhanced_integrate_with_pipeline` Function

Enhance the pipeline integration to include more robust validation and fixing mechanisms:

```python
def enhanced_integrate_with_pipeline(pipeline, context_manager: ContextManager) -> None:
    """
    Integrate enhanced document structure system with the content generation pipeline.
    
    Args:
        pipeline: Pipeline instance
        context_manager: ContextManager instance
    """
    # Create enhanced document structure service
    document_service = EnhancedDocumentStructureService(structure_template="comprehensive_report")
    
    # Initialize with context
    document_service.initialize(context_manager)
    
    # Register callbacks for pipeline phases
    
    def planning_callback(phase, progress, data):
        """Callback for planning phase to generate comprehensive structure."""
        if phase == "planning" and progress >= 0.7:
            # Get topic information from context
            topic = context_manager.get("topic", {})
            title = topic.get("title", "Untitled Document")
            research_questions = topic.get("research_questions", [])
            
            # Explicitly use comprehensive report template
            structure = document_service.template_manager.create_comprehensive_structure(
                title, research_questions
            )
            
            # Store in context
            doc_structure = context_manager.get("document_structure", {})
            doc_structure["structure"] = structure.to_dict()
            doc_structure["template"] = "comprehensive_report"  # Explicitly record template
            context_manager.update("document_structure", doc_structure)
            
            # Log the structure generation
            logging.info(f"Generated comprehensive document structure for '{title}'")
            logging.debug(f"Structure: {structure.to_dict()}")
    
    def writing_callback(phase, progress, data):
        """Callback for writing phase to enforce document structure."""
        if phase == "writing" and progress >= 0.2:
            # Get current section
            current_section = data.get("current_section", "")
            
            # Get document structure
            doc_structure = context_manager.get("document_structure", {})
            structure = doc_structure.get("structure", {})
            
            # Check if section is in structure
            if current_section and "sections" in structure:
                section_titles = [s.get("title") for s in structure.get("sections", [])]
                if current_section not in section_titles:
                    logging.warning(f"Writing section '{current_section}' not found in document structure")
                    
                    # Add a hint to guide the writing process
                    if "hints" not in data:
                        data["hints"] = []
                    
                    data["hints"].append(f"Consider focusing on the required sections: {', '.join(section_titles)}")
        
        if phase == "writing" and progress >= 0.8:
            # Validate structure of what has been written so far
            document_content = context_manager.get("document_content", "")
            
            if document_content:
                # Preliminary structure validation
                validation = document_service.validate_structure(document_content)
                
                # Store validation results in context for later use
                doc_structure = context_manager.get("document_structure", {})
                doc_structure["preliminary_validation"] = validation
                context_manager.update("document_structure", doc_structure)
                
                # Log validation issues for reference during enhancement
                if not validation.get("valid", False):
                    issues = validation.get("issues", [])
                    logging.warning(f"Preliminary structure validation failed with {len(issues)} issues")
                    for issue in issues:
                        logging.warning(f"Structure issue: {issue}")
    
    def enhancement_callback(phase, progress, data):
        """Callback for enhancement phase to add document structure features."""
        if phase == "enhancement" and progress >= 0.1:
            # Initial structure check
            document_content = context_manager.get("document_content", "")
            if not document_content:
                logging.warning("No document content available for enhancement")
                return
                
            # Get metadata and structure info
            metadata = context_manager.get("metadata", {})
            doc_structure = context_manager.get("document_structure", {})
            
            # Ensure we're using the comprehensive report template
            if "template" not in doc_structure:
                doc_structure["template"] = "comprehensive_report"
                context_manager.update("document_structure", doc_structure)
                
            # Set the template in the service
            document_service.structure_template = doc_structure.get("template", "comprehensive_report")
            
            logging.info(f"Enhancing document structure using template: {document_service.structure_template}")
            
        if phase == "enhancement" and progress >= 0.3:
            # Add title page if not present
            document_content = context_manager.get("document_content", "")
            metadata = context_manager.get("metadata", {})
            doc_structure = context_manager.get("document_structure", {})
            
            if not doc_structure.get("has_title_page", False):
                title = doc_structure.get("structure", {}).get("title", "Untitled Document")
                authors = metadata.get("authors", [])
                date = metadata.get("date", "")
                institution = metadata.get("institution", "")
                
                title_page = document_service.generate_title_page(
                    title, authors, date, institution
                )
                
                # Insert title page at beginning
                document_content = title_page + "\n\n" + document_content
                doc_structure["has_title_page"] = True
                context_manager.update("document_structure", doc_structure)
                context_manager.update("document_content", document_content)
                
                logging.info("Added title page to document")
                
        if phase == "enhancement" and progress >= 0.5:
            # Format section headings and apply hierarchical numbering
            document_content = context_manager.get("document_content", "")
            
            # Apply section formatting
            document_content = document_service.format_section_headings(document_content, "hierarchical")
            
            # Explicitly update section numbers to ensure hierarchical numbering
            document_content = document_service.section_formatter.update_section_numbers(document_content, True)
            
            # Update document content
            context_manager.update("document_content", document_content)
            
            logging.info("Applied hierarchical section numbering")
            
        if phase == "enhancement" and progress >= 0.6:
            # Check and add executive summary if needed
            document_content = context_manager.get("document_content", "")
            doc_structure = context_manager.get("document_structure", {})
            
            title = doc_structure.get("structure", {}).get("title", "Untitled Document")
            
            # Check if document has executive summary
            summary_validation = document_service.executive_summary_manager.has_executive_summary(document_content)
            has_valid_summary = (
                summary_validation.get("has_summary_header", False) and
                summary_validation.get("has_purpose", False) and
                summary_validation.get("has_methods", False) and
                summary_validation.get("has_findings", False) and
                summary_validation.get("has_conclusions", False)
            )
            
            if not has_valid_summary:
                # Get the executive summary template based on document type
                template_name = "comprehensive" if "comprehensive" in doc_structure.get("template", "") else "standard"
                
                # Insert or create executive summary
                document_content = document_service.executive_summary_manager.insert_or_create_executive_summary(
                    document_content, title, template_name
                )
                
                doc_structure["has_executive_summary"] = True
                context_manager.update("document_structure", doc_structure)
                context_manager.update("document_content", document_content)
                
                logging.info("Added/updated executive summary")
                
        if phase == "enhancement" and progress >= 0.7:
            # Apply template structure to ensure all required sections are present
            document_content = context_manager.get("document_content", "")
            
            # Get template from context
            doc_structure = context_manager.get("document_structure", {})
            template_name = doc_structure.get("template", "comprehensive_report")
            
            # Apply template
            updated_content = document_service.apply_template(document_content)
            
            # Check if content was modified
            if updated_content != document_content:
                document_content = updated_content
                context_manager.update("document_content", document_content)
                logging.info(f"Applied {template_name} template structure")
                
        if phase == "enhancement" and progress >= 0.8:
            # Generate and insert enhanced TOC
            document_content = context_manager.get("document_content", "")
            doc_structure = context_manager.get("document_structure", {})
            
            # Generate TOC
            toc = document_service.generate_enhanced_toc(document_content)
            
            # Insert TOC
            document_content = document_service.insert_enhanced_toc(document_content, toc)
            
            # Process cross-references
            document_content = document_service.process_cross_references(document_content)
            
            # Update document in context
            context_manager.update("document_content", document_content)
            
            # Store TOC in context
            doc_structure["toc"] = toc
            context_manager.update("document_structure", doc_structure)
            
            logging.info("Updated table of contents")
            
        if phase == "enhancement" and progress >= 0.9:
            # Final structure validation
            document_content = context_manager.get("document_content", "")
            
            # Validate the enhanced document
            validation = document_service.validate_structure(document_content)
            
            # Store validation results
            doc_structure = context_manager.get("document_structure", {})
            doc_structure["validation"] = validation
            context_manager.update("document_structure", doc_structure)
            
            # Log validation results
            if validation.get("valid", False):
                logging.info("Final structure validation passed")
            else:
                issues = validation.get("issues", [])
                logging.warning(f"Final structure validation failed with {len(issues)} issues")
                for issue in issues:
                    logging.warning(f"Structure issue: {issue}")
                    
            # Update data with validation status
            data["structure_valid"] = validation.get("valid", False)
            data["structure_issues"] = validation.get("issues", [])
    
    def validation_callback(phase, progress, data):
        """Callback for validation phase to validate document structure."""
        if phase == "validation" and progress >= 0.3:
            # Get current document
            document_content = context_manager.get("document_content", "")
            
            if document_content:
                # Validate structure
                validation = document_service.validate_structure(document_content)
                
                # Attempt to fix any remaining issues
                if not validation.get("valid", False):
                    # Fix section formatting
                    if not validation.get("section_formatting", {}).get("has_hierarchical_numbering", False):
                        document_content = document_service.section_formatter.update_section_numbers(document_content, True)
                    
                    # Fix executive summary
                    summary_validation = validation.get("executive_summary", {})
                    if not (summary_validation.get("has_summary_header", False) and 
                           summary_validation.get("has_purpose", False) and
                           summary_validation.get("has_methods", False) and
                           summary_validation.get("has_findings", False) and
                           summary_validation.get("has_conclusions", False)):
                        doc_structure = context_manager.get("document_structure", {})
                        title = doc_structure.get("structure", {}).get("title", "Untitled Document")
                        document_content = document_service.executive_summary_manager.insert_or_create_executive_summary(
                            document_content, title, "comprehensive"
                        )
                    
                    # Fix template structure
                    template_validation = validation.get("template", {})
                    if not template_validation.get("valid", False):
                        document_content = document_service.apply_template(document_content)
                    
                    # Update document content
                    context_manager.update("document_content", document_content)
                    
                    # Re-validate
                    validation = document_service.validate_structure(document_content)
                
                # Store validation results in context
                doc_structure = context_manager.get("document_structure", {})
                doc_structure["validation"] = validation
                context_manager.update("document_structure", doc_structure)
                
                # Update data with structure validation status
                data["structure_valid"] = validation.get("valid", False)
                data["structure_issues"] = validation.get("issues", [])
                
                # Generate final validation report
                validation_report = generate_validation_report(validation)
                
                # Store report in context
                doc_structure["validation_report"] = validation_report
                context_manager.update("document_structure", doc_structure)
    
    def reflection_callback(phase, progress, data):
        """Callback for reflection phase to review document structure."""
        if phase == "reflection" and progress >= 0.5:
            # Get validation results
            doc_structure = context_manager.get("document_structure", {})
            validation = doc_structure.get("validation", {})
            
            # Add structure improvement suggestions
            if "suggestions" not in data:
                data["suggestions"] = []
            
            # Check if structure validation passed
            if validation.get("valid", False):
                data["suggestions"].append("The document structure follows the comprehensive report template.")
            else:
                # Add suggestions for structure improvement
                issues = validation.get("issues", [])
                for issue in issues:
                    data["suggestions"].append(f"Consider addressing: {issue}")
    
    # Helper function to generate validation report
    def generate_validation_report(validation: Dict[str, Any]) -> str:
        """Generate a detailed validation report."""
        lines = [
            "ENHANCED DOCUMENT STRUCTURE SYSTEM - VALIDATION REPORT",
            "=" * 80,
            "",
            f"Validation Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "OVERALL RESULTS",
            "-" * 80,
            f"Structure Valid: {'✅ YES' if validation.get('valid', False) else '❌ NO'}",
            "",
            "VALIDATION DETAILS",
            "-" * 80,
            "",
            "Title Page:",
            f"  Valid: {'✅ Yes' if validation.get('title_page', {}).get('valid', False) else '❌ No'}",
        ]
        
        # Add title page details
        title_page = validation.get("title_page", {})
        for key, value in title_page.items():
            if key != "valid":
                lines.append(f"  {key}: {'✅ Yes' if value else '❌ No'}")
        
        lines.extend([
            "",
            "Table of Contents:",
            f"  Valid: {'✅ Yes' if validation.get('toc', {}).get('valid', False) else '❌ No'}",
        ])
        
        # Add TOC details
        toc = validation.get("toc", {})
        for key, value in toc.items():
            if key != "valid":
                lines.append(f"  {key}: {'✅ Yes' if value else '❌ No'}")
        
        lines.extend([
            "",
            "Section Formatting:",
            f"  Has Numbered Headings: {'✅ Yes' if validation.get('section_formatting', {}).get('has_numbered_headings', False) else '❌ No'}",
            f"  Has Hierarchical Numbering: {'✅ Yes' if validation.get('section_formatting', {}).get('has_hierarchical_numbering', False) else '❌ No'}",
            f"  Has Valid Hierarchy: {'✅ Yes' if validation.get('section_formatting', {}).get('has_valid_hierarchy', False) else '❌ No'}",
            "",
            "Executive Summary:",
            f"  Has Summary Header: {'✅ Yes' if validation.get('executive_summary', {}).get('has_summary_header', False) else '❌ No'}",
            f"  Has Purpose: {'✅ Yes' if validation.get('executive_summary', {}).get('has_purpose', False) else '❌ No'}",
            f"  Has Methods: {'✅ Yes' if validation.get('executive_summary', {}).get('has_methods', False) else '❌ No'}",
            f"  Has Findings: {'✅ Yes' if validation.get('executive_summary', {}).get('has_findings', False) else '❌ No'}",
            f"  Has Conclusions: {'✅ Yes' if validation.get('executive_summary', {}).get('has_conclusions', False) else '❌ No'}",
            f"  Has Proper Position: {'✅ Yes' if validation.get('executive_summary', {}).get('has_proper_position', False) else '❌ No'}",
            "",
            "Template Structure:",
            f"  Template: {validation.get('template', {}).get('template_name', 'Unknown')}",
            f"  Valid: {'✅ Yes' if validation.get('template', {}).get('valid', False) else '❌ No'}",
            f"  Correct Section Order: {'✅ Yes' if validation.get('template', {}).get('correct_order', False) else '❌ No'}",
        ])
        
        # Add missing sections
        missing_sections = validation.get('template', {}).get('missing_sections', [])
        if missing_sections:
            lines.append(f"  Missing Sections: {', '.join(missing_sections)}")
        else:
            lines.append("  Missing Sections: None")
        
        # Add issues
        issues = validation.get('issues', [])
        if issues:
            lines.extend([
                "",
                "ISSUES:",
            ])
            for i, issue in enumerate(issues, 1):
                lines.append(f"{i}. {issue}")
        
        return "\n".join(lines)
    
    # Register callbacks with pipeline
    pipeline.add_callback("planning", planning_callback)
    pipeline.add_callback("writing", writing_callback) 
    pipeline.add_callback("enhancement", enhancement_callback)
    pipeline.add_callback("validation", validation_callback)
    pipeline.add_callback("reflection", reflection_callback)
```

### 2. Add Method to Create Validation Reports

Add a helper method to the `EnhancedDocumentStructureService` class to generate validation reports:

```python
def create_validation_report(self, document_content: str, output_path: str = None) -> str:
    """
    Create a detailed validation report for a document.
    
    Args:
        document_content: Document content
        output_path: Optional path to save the report
        
    Returns:
        Validation report content
    """
    # Validate the document
    validation = self.validate_structure(document_content)
    
    # Generate report
    report_lines = [
        "ENHANCED DOCUMENT STRUCTURE SYSTEM - VALIDATION REPORT",
        "=" * 80,
        "",
        f"Validation Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "OVERALL RESULTS",
        "-" * 80,
        f"Structure Valid: {'✅ YES' if validation.get('valid', False) else '❌ NO'}",
        "",
        "VALIDATION DETAILS",
        "-" * 80,
        "",
    ]
    
    # Add validation details for each component
    for component, result in validation.items():
        if component not in ['valid', 'issues']:
            report_lines.append(f"{component.replace('_', ' ').title()}:")
            
            if isinstance(result, dict):
                for key, value in result.items():
                    if key != 'valid':
                        if isinstance(value, bool):
                            report_lines.append(f"  {key.replace('_', ' ').title()}: {'✅ Yes' if value else '❌ No'}")
                        elif isinstance(value, list):
                            report_lines.append(f"  {key.replace('_', ' ').title()}: {', '.join(value) if value else 'None'}")
                        else:
                            report_lines.append(f"  {key.replace('_', ' ').title()}: {value}")
            else:
                report_lines.append(f"  Value: {result}")
            
            report_lines.append("")
    
    # Add issues section
    issues = validation.get('issues', [])
    if issues:
        report_lines.extend([
            "ISSUES:",
            ""
        ])
        for i, issue in enumerate(issues, 1):
            report_lines.append(f"{i}. {issue}")
        
        report_lines.append("")
    
    # Compile report
    report_content = "\n".join(report_lines)
    
    # Save to file if output path provided
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
    
    return report_content
```

### 3. Add Methods to Generate Comparison Reports

Add methods to generate structure comparison reports:

```python
def generate_structure_comparison(self, original_content: str, enhanced_content: str, output_path: str = None) -> str:
    """
    Generate a comparison report between original and enhanced document structures.
    
    Args:
        original_content: Original document content
        enhanced_content: Enhanced document content
        output_path: Optional path to save the report
        
    Returns:
        Comparison report content
    """
    # Validate both documents
    original_validation = self.validate_structure(original_content)
    enhanced_validation = self.validate_structure(enhanced_content)
    
    # Generate comparison report
    report_lines = [
        "",
        "=" * 80,
        "DOCUMENT STRUCTURE IMPROVEMENT COMPARISON",
        "=" * 80,
        "",
    ]
    
    # Compare title page
    report_lines.extend([
        "Title Page:",
        f"  Original: {'✅ Valid' if original_validation.get('title_page', {}).get('valid', False) else '❌ Invalid'}",
        f"  Enhanced: {'✅ Valid' if enhanced_validation.get('title_page', {}).get('valid', False) else '❌ Invalid'}",
        f"  Improved: {'✅ Yes' if not original_validation.get('title_page', {}).get('valid', False) and enhanced_validation.get('title_page', {}).get('valid', False) else '❌ No'}",
        "",
    ])
    
    # Compare TOC
    report_lines.extend([
        "Table of Contents:",
        f"  Original: {'✅ Valid' if original_validation.get('toc', {}).get('valid', False) else '❌ Invalid'}",
        f"  Enhanced: {'✅ Valid' if enhanced_validation.get('toc', {}).get('valid', False) else '❌ Invalid'}",
        f"  Improved: {'✅ Yes' if not original_validation.get('toc', {}).get('valid', False) and enhanced_validation.get('toc', {}).get('valid', False) else '❌ No'}",
        "",
    ])
    
    # Compare section formatting
    report_lines.extend([
        "Section Formatting:",
        f"  Original: {'✅ Valid' if original_validation.get('section_formatting', {}).get('has_hierarchical_numbering', False) else '❌ Invalid'}",
        f"  Enhanced: {'✅ Valid' if enhanced_validation.get('section_formatting', {}).get('has_hierarchical_numbering', False) else '❌ Invalid'}",
        f"  Improved: {'✅ Yes' if not original_validation.get('section_formatting', {}).get('has_hierarchical_numbering', False) and enhanced_validation.get('section_formatting', {}).get('has_hierarchical_numbering', False) else '❌ No'}",
        "",
    ])
    
    # Compare executive summary
    orig_exec_valid = (
        original_validation.get('executive_summary', {}).get('has_summary_header', False) and
        original_validation.get('executive_summary', {}).get('has_purpose', False) and
        original_validation.get('executive_summary', {}).get('has_methods', False) and
        original_validation.get('executive_summary', {}).get('has_findings', False) and
        original_validation.get('executive_summary', {}).get('has_conclusions', False)
    )
    
    enh_exec_valid = (
        enhanced_validation.get('executive_summary', {}).get('has_summary_header', False) and
        enhanced_validation.get('executive_summary', {}).get('has_purpose', False) and
        enhanced_validation.get('executive_summary', {}).get('has_methods', False) and
        enhanced_validation.get('executive_summary', {}).get('has_findings', False) and
        enhanced_validation.get('executive_summary', {}).get('has_conclusions', False)
    )
    
    report_lines.extend([
        "Executive Summary:",
        f"  Original: {'✅ Valid' if orig_exec_valid else '❌ Invalid'}",
        f"  Enhanced: {'✅ Valid' if enh_exec_valid else '❌ Invalid'}",
        f"  Improved: {'✅ Yes' if not orig_exec_valid and enh_exec_valid else '❌ No'}",
        "",
    ])
    
    # Overall improvement assessment
    improvements = [
        not original_validation.get('title_page', {}).get('valid', False) and enhanced_validation.get('title_page', {}).get('valid', False),
        not original_validation.get('toc', {}).get('valid', False) and enhanced_validation.get('toc', {}).get('valid', False),
        not original_validation.get('section_formatting', {}).get('has_hierarchical_numbering', False) and enhanced_validation.get('section_formatting', {}).get('has_hierarchical_numbering', False),
        not orig_exec_valid and enh_exec_valid
    ]
    
    has_improvements = any(improvements)
    
    report_lines.append(f"Overall Improvement: {'✅ The enhanced document structure shows significant improvements' if has_improvements else '❌ No significant improvements detected'}")
    report_lines.append("")
    
    # Compile report
    report_content = "\n".join(report_lines)
    
    # Save to file if output path provided
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
    
    return report_content
```

### 4. Add Integration Tests

Create a test function in `test_enhanced_document_pipeline.py` to verify the pipeline integration:

```python
def test_enhanced_pipeline_integration():
    """Test the enhanced document structure pipeline integration."""
    # Create context manager
    context_manager = ContextManager()
    
    # Create pipeline
    pipeline = MockPipeline()
    
    # Integrate enhanced document structure system
    enhanced_integrate_with_pipeline(pipeline, context_manager)
    
    # Set up test document
    context_manager.update("topic", {"title": "Test Document", "research_questions": ["What is the effect of X on Y?"]})
    context_manager.update("metadata", {"authors": ["Test Author"], "date": "2025-09-12", "institution": "Test Institution"})
    
    # Create document with missing elements
    document_content = """
    # Test Document
    
    This is a test document without proper structure.
    
    # Some Section
    
    This section has content but doesn't follow the template.
    """
    
    context_manager.update("document_content", document_content)
    
    # Run pipeline phases
    pipeline.execute_phase("planning", {"progress": 0.8})
    pipeline.execute_phase("writing", {"progress": 0.9})
    pipeline.execute_phase("enhancement", {"progress": 0.9})
    pipeline.execute_phase("validation", {"progress": 0.5})
    
    # Get enhanced document
    enhanced_content = context_manager.get("document_content", "")
    
    # Get document structure validation
    doc_structure = context_manager.get("document_structure", {})
    validation = doc_structure.get("validation", {})
    
    # Verify structure is valid
    assert validation.get("valid", False), "Document structure validation failed"
    
    # Verify key components
    assert "# Executive Summary" in enhanced_content, "Executive summary not added"
    assert "# Introduction" in enhanced_content, "Introduction not added"
    assert "# Methodology" in enhanced_content, "Methodology not added"
    assert "# Results" in enhanced_content, "Results not added"
    assert "# Discussion" in enhanced_content, "Discussion not added"
    assert "# Conclusion" in enhanced_content, "Conclusion not added"
    assert "# References" in enhanced_content, "References not added"
    
    # Verify hierarchical numbering
    assert re.search(r'# 1 ', enhanced_content), "Hierarchical numbering not applied"
    assert re.search(r'## 1\.1 ', enhanced_content), "Hierarchical sub-numbering not applied"
    
    # Verify TOC is present
    assert "# Table of Contents" in enhanced_content, "TOC not added"
    
    # Verify title page is present
    assert "# Test Document" in enhanced_content, "Title page not added"
    assert "**Authors:** Test Author" in enhanced_content, "Author information not added"
```

## Expected Outcome

After implementing these changes:

1. The pipeline will properly apply the comprehensive report template at each stage of document generation
2. Validation failures will be addressed automatically during the enhancement phase
3. The system will generate detailed validation and comparison reports
4. All required document structure elements will be included in the final document
5. The integration tests will verify that the pipeline correctly enhances document structure

## Testing Plan

To test these changes:

1. Create test documents with various structural issues:
   - Missing required sections
   - Incorrect section ordering
   - Missing executive summary
   - Incorrect hierarchical numbering
2. Run these documents through the enhanced pipeline
3. Verify that the validation passes for all test documents
4. Verify that the generated reports correctly identify and fix issues
5. Compare original and enhanced documents to confirm improvements