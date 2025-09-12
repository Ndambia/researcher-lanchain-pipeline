"""
Evaluation Framework

This module implements a comprehensive system for evaluating the quality and completeness
of generated research documents. It provides capabilities for:
1. Assessing content quality and depth
2. Validating citations and references
3. Analyzing document structure and organization
4. Checking consistency in terminology and narrative
5. Evaluating readability for target audiences
6. Validating factual integrity and accuracy

The system integrates with the Pipeline, other system components, and provides
actionable feedback for document improvement.
"""

import re
import random
from typing import Any, Dict, List, Optional, Set, Tuple, Union
from dataclasses import dataclass, field
from datetime import datetime

# Import core components
from core import Module, ReflectionOutput
from enhanced_core import enhanced_registry
from config import config_manager

# -----------------------------------------------------------------------------
# Analysis Tools
# -----------------------------------------------------------------------------

class NLPAnalysisEngine:
    """Provides NLP-based analysis capabilities."""
    
    def extract_quality_metrics(self, content: str) -> Dict[str, Any]:
        """
        Extract quality metrics from content using NLP.
        
        Args:
            content: Content to analyze
            
        Returns:
            Quality metrics
        """
        # This would implement quality metrics extraction using NLP
        # For now, return mock metrics
        return {
            "sentence_count": len(re.split(r'(?<=[.!?])\s+', content)),
            "avg_sentence_length": 20.5,
            "complex_sentence_ratio": 0.35,
            "vocabulary_diversity": 0.68,
            "topic_coherence": 0.75,
            "concept_depth": 0.65
        }
        
    def calculate_readability_metrics(self, content: str) -> Dict[str, Any]:
        """
        Calculate readability metrics for content.
        
        Args:
            content: Content to analyze
            
        Returns:
            Readability metrics
        """
        # This would implement readability metrics calculation
        # For now, return mock metrics
        return {
            "flesch_kincaid_grade": 12.5,
            "flesch_reading_ease": 45.2,
            "gunning_fog": 14.3,
            "smog_index": 13.8,
            "automated_readability_index": 14.2,
            "coleman_liau_index": 13.5,
            "linsear_write": 12.8,
            "dale_chall": 9.6
        }

class PatternScanner:
    """Scans content for patterns and structures."""
    
    def extract_citations(self, content: str) -> List[Dict[str, Any]]:
        """
        Extract citations from content.
        
        Args:
            content: Content to scan
            
        Returns:
            Extracted citations
        """
        # This would implement citation extraction
        # For now, return mock citations
        citations = []
        
        # Find citation patterns like [1], [Smith, 2020], etc.
        citation_patterns = [
            r'\[(\d+)\]',                          # [1]
            r'\[([A-Za-z]+\s*et al\.,?\s*\d{4})\]',  # [Smith et al., 2020]
            r'\[([A-Za-z]+\s*and\s*[A-Za-z]+,?\s*\d{4})\]',  # [Smith and Jones, 2020]
            r'\[([A-Za-z]+,?\s*\d{4})\]',          # [Smith, 2020]
            r'\(([A-Za-z]+\s*et al\.,?\s*\d{4})\)',  # (Smith et al., 2020)
            r'\(([A-Za-z]+,?\s*\d{4}[a-z]?)\)'     # (Smith, 2020a)
        ]
        
        for pattern in citation_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                citations.append({
                    "text": match.group(0),
                    "key": match.group(1),
                    "position": match.start(),
                    "style": self._determine_citation_style(match.group(0))
                })
                
        return citations
        
    def _determine_citation_style(self, citation: str) -> str:
        """Determine citation style."""
        if re.match(r'\[\d+\]', citation):
            return "numeric"
        elif re.match(r'\[[A-Za-z]+', citation):
            return "author-year"
        elif re.match(r'\([A-Za-z]+', citation):
            return "author-year-parentheses"
        else:
            return "unknown"

class MetricCalculator:
    """Calculates various document metrics."""
    
    def calculate_structure_metrics(self, structure: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate structure metrics.
        
        Args:
            structure: Document structure
            
        Returns:
            Structure metrics
        """
        # This would implement structure metrics calculation
        # For now, return mock metrics
        headings = structure.get("headings", [])
        sections = structure.get("sections", {})
        
        return {
            "heading_depth": max([h.get("level", 1) for h in headings]) if headings else 1,
            "section_count": len(sections),
            "avg_section_length": sum([len(s) for s in sections.values()]) / len(sections) if sections else 0,
            "section_balance": self._calculate_section_balance(sections),
            "toc_accuracy": 0.95 if "table_of_contents" in structure else 1.0
        }
        
    def _calculate_section_balance(self, sections: Dict[str, str]) -> float:
        """Calculate section balance score."""
        if not sections:
            return 1.0
            
        section_lengths = [len(s) for s in sections.values()]
        avg_length = sum(section_lengths) / len(section_lengths)
        
        # Calculate coefficient of variation (lower is better balanced)
        variance = sum([(length - avg_length) ** 2 for length in section_lengths]) / len(section_lengths)
        std_dev = variance ** 0.5
        cv = std_dev / avg_length if avg_length > 0 else 0
        
        # Convert to a score where 1.0 is perfectly balanced
        return max(0.0, min(1.0, 1.0 - cv))

class ContentDifferentiator:
    """Analyzes differences and consistency between content sections."""
    
    def calculate_consistency_metrics(self, content: str) -> Dict[str, Any]:
        """
        Calculate consistency metrics for content.
        
        Args:
            content: Content to analyze
            
        Returns:
            Consistency metrics
        """
        # This would implement consistency metrics calculation
        # For now, return mock metrics
        return {
            "terminology_consistency": 0.85,
            "narrative_consistency": 0.8,
            "style_consistency": 0.9,
            "voice_consistency": 0.85,
            "tense_consistency": 0.95
        }

class FactVerificationSystem:
    """Verifies factual claims in content."""
    
    def extract_claims(self, content: str) -> List[Dict[str, Any]]:
        """
        Extract factual claims from content.
        
        Args:
            content: Content to analyze
            
        Returns:
            Extracted claims
        """
        # This would implement claim extraction
        # For now, return mock claims
        claims = []
        
        # Simple sentence-based extraction for demonstration
        sentences = re.split(r'(?<=[.!?])\s+', content)
        
        for i, sentence in enumerate(sentences):
            # Skip questions and subjective statements
            if re.search(r'\?|I think|In my opinion|may|might|could|perhaps', sentence, re.IGNORECASE):
                continue
                
            # Look for factual indicators
            if re.search(r'is|are|was|were|has|have|had|will|shows|demonstrates|proves|indicates|according to|research|study|found|discovered', sentence, re.IGNORECASE):
                claims.append({
                    "text": sentence,
                    "position": i,
                    "type": "factual_statement",
                    "confidence": 0.7
                })
                
        return claims
        
    def verify_claims(self, claims: List[Dict[str, Any]], rigor: str = "rigorous") -> List[Dict[str, Any]]:
        """
        Verify extracted claims.
        
        Args:
            claims: Claims to verify
            rigor: Verification rigor level
            
        Returns:
            Verified claims
        """
        # This would implement claim verification
        # For now, return mock verification results
        verified_claims = []
        
        for claim in claims:
            # Simulate verification with random accuracy
            accuracy = random.uniform(0.5, 1.0)
            
            # Adjust based on rigor level
            if rigor == "rigorous":
                # More strict verification
                accuracy = max(0.3, accuracy - 0.1)
            elif rigor == "moderate":
                # Moderate verification
                pass
            else:
                # Less strict verification
                accuracy = min(0.95, accuracy + 0.1)
                
            verified_claims.append({
                **claim,
                "accuracy": accuracy,
                "verified": accuracy > 0.7,
                "verification_method": "simulated",
                "verification_sources": []
            })
            
        return verified_claims

# -----------------------------------------------------------------------------
# Core Components
# -----------------------------------------------------------------------------

class ContentQualityEvaluator:
    """Evaluates the overall quality and depth of content."""
    
    def __init__(self, config=None):
        """
        Initialize content quality evaluator.
        
        Args:
            config (dict, optional): Configuration options
        """
        self.config = config or {}
        self.grammar_interface = None
        self.nlp_engine = NLPAnalysisEngine()
        
    def set_grammar_interface(self, interface):
        """Set interface to grammar system."""
        self.grammar_interface = interface
        
    def evaluate(self, content, context=None):
        """
        Evaluate content quality.
        
        Args:
            content (str): Content to evaluate
            context (dict, optional): Additional context
            
        Returns:
            dict: Evaluation results
        """
        # Extract metrics using NLP engine
        metrics = self.nlp_engine.extract_quality_metrics(content)
        
        # Calculate depth score
        depth_score = self._calculate_depth_score(content, metrics, context)
        
        # Calculate coherence score
        coherence_score = self._calculate_coherence_score(content, metrics, context)
        
        # Calculate clarity score
        clarity_score = self._calculate_clarity_score(content, metrics, context)
        
        # Calculate relevance score
        relevance_score = self._calculate_relevance_score(content, metrics, context)
        
        # Get dimension weights
        depth_weight = self.config.get("content_depth_weight", 0.3)
        coherence_weight = self.config.get("coherence_weight", 0.3)
        clarity_weight = self.config.get("clarity_weight", 0.2)
        relevance_weight = self.config.get("relevance_weight", 0.2)
        
        # Calculate overall score
        overall_score = (
            depth_score * depth_weight +
            coherence_score * coherence_weight +
            clarity_score * clarity_weight +
            relevance_score * relevance_weight
        )
        
        # Identify issues
        issues = []
        issues.extend(self._identify_depth_issues(depth_score, metrics))
        issues.extend(self._identify_coherence_issues(coherence_score, metrics))
        issues.extend(self._identify_clarity_issues(clarity_score, metrics))
        issues.extend(self._identify_relevance_issues(relevance_score, metrics, context))
        
        return {
            "overall_score": overall_score,
            "dimension_scores": {
                "depth": depth_score,
                "coherence": coherence_score,
                "clarity": clarity_score,
                "relevance": relevance_score
            },
            "metrics": metrics,
            "issues": issues
        }
        
    def get_improvement_suggestions(self, evaluation_results):
        """
        Generate improvement suggestions based on evaluation results.
        
        Args:
            evaluation_results (dict): Results from evaluate method
            
        Returns:
            list: Improvement suggestions
        """
        suggestions = []
        
        # Get dimension scores
        dimension_scores = evaluation_results["dimension_scores"]
        metrics = evaluation_results["metrics"]
        issues = evaluation_results["issues"]
        
        # Add suggestions based on depth score
        if dimension_scores["depth"] < 0.6:
            suggestions.append({
                "dimension": "depth",
                "importance": 5,
                "suggestion": "Deepen content by adding more detailed explanations and examples",
                "details": "The content lacks sufficient depth in key concepts. Consider expanding on core ideas with additional details, examples, or case studies."
            })
            
        # Add suggestions based on coherence score
        if dimension_scores["coherence"] < 0.6:
            suggestions.append({
                "dimension": "coherence",
                "importance": 4,
                "suggestion": "Improve logical flow between sections and ideas",
                "details": "The content shows inconsistent logical progression. Add transition sentences between paragraphs and ensure each section builds upon previous sections."
            })
            
        # Add suggestions based on clarity score
        if dimension_scores["clarity"] < 0.6:
            suggestions.append({
                "dimension": "clarity",
                "importance": 4,
                "suggestion": "Clarify complex concepts and reduce ambiguity",
                "details": "Some concepts are presented in overly complex ways. Simplify explanations, define technical terms, and use more precise language."
            })
            
        # Add suggestions based on relevance score
        if dimension_scores["relevance"] < 0.6:
            suggestions.append({
                "dimension": "relevance",
                "importance": 3,
                "suggestion": "Ensure content aligns with the topic and audience expectations",
                "details": "Some content appears tangential to the main topic. Refocus content on the central theme and ensure it meets the audience's needs and expectations."
            })
            
        # Add specific suggestions based on issues
        for issue in issues:
            if issue["severity"] >= 3:  # Only add high severity issues
                suggestions.append({
                    "dimension": issue["dimension"],
                    "importance": issue["severity"],
                    "suggestion": issue["suggestion"],
                    "details": issue["description"]
                })
                
        return suggestions
        
    def _calculate_depth_score(self, content, metrics, context=None):
        """Calculate content depth score."""
        # This would implement depth scoring
        # For now, use concept_depth from metrics
        return metrics.get("concept_depth", 0.5)
        
    def _calculate_coherence_score(self, content, metrics, context=None):
        """Calculate content coherence score."""
        # This would implement coherence scoring
        # For now, use topic_coherence from metrics
        return metrics.get("topic_coherence", 0.5)
        
    def _calculate_clarity_score(self, content, metrics, context=None):
        """Calculate content clarity score."""
        # This would implement clarity scoring
        # For now, calculate based on sentence complexity
        complex_ratio = metrics.get("complex_sentence_ratio", 0.5)
        # Moderate complexity is good, too high or too low is problematic
        return 1.0 - abs(complex_ratio - 0.4) * 2
        
    def _calculate_relevance_score(self, content, metrics, context=None):
        """Calculate content relevance score."""
        # This would implement relevance scoring
        # For now, return a default score
        return 0.8
        
    def _identify_depth_issues(self, depth_score, metrics):
        """Identify issues related to content depth."""
        issues = []
        
        if depth_score < 0.5:
            issues.append({
                "dimension": "depth",
                "type": "insufficient_depth",
                "severity": 4,
                "description": "Content lacks sufficient depth in key concepts",
                "suggestion": "Add more detailed explanations and examples"
            })
            
        return issues
        
    def _identify_coherence_issues(self, coherence_score, metrics):
        """Identify issues related to content coherence."""
        issues = []
        
        if coherence_score < 0.5:
            issues.append({
                "dimension": "coherence",
                "type": "poor_logical_flow",
                "severity": 4,
                "description": "Content shows inconsistent logical progression",
                "suggestion": "Improve transitions between paragraphs and sections"
            })
            
        return issues
        
    def _identify_clarity_issues(self, clarity_score, metrics):
        """Identify issues related to content clarity."""
        issues = []
        
        if clarity_score < 0.5:
            issues.append({
                "dimension": "clarity",
                "type": "excessive_complexity",
                "severity": 3,
                "description": "Content contains overly complex explanations",
                "suggestion": "Simplify explanations and define technical terms"
            })
            
        return issues
        
    def _identify_relevance_issues(self, relevance_score, metrics, context=None):
        """Identify issues related to content relevance."""
        issues = []
        
        if relevance_score < 0.5:
            issues.append({
                "dimension": "relevance",
                "type": "off_topic_content",
                "severity": 3,
                "description": "Some content appears tangential to the main topic",
                "suggestion": "Refocus content on the central theme"
            })
            
        return issues

class CitationValidator:
    """Validates citations in content."""
    
    def __init__(self, config=None):
        """
        Initialize citation validator.
        
        Args:
            config (dict, optional): Configuration options
        """
        self.config = config or {}
        self.citation_interface = None
        self.pattern_scanner = PatternScanner()
        
    def set_citation_interface(self, interface):
        """Set interface to citation system."""
        self.citation_interface = interface
        
    def validate(self, content, context=None):
        """
        Validate citations in content.
        
        Args:
            content (str): Content to validate
            context (dict, optional): Additional context
            
        Returns:
            dict: Validation results
        """
        # Extract citations using pattern scanner
        citations = self.pattern_scanner.extract_citations(content)
        
        # Calculate citation density
        citation_density = len(citations) / max(1, len(content.split()))
        
        # Check citation density against thresholds
        density_min = self.config.get("citation_density_min", 0.05)
        density_max = self.config.get("citation_density_max", 0.2)
        density_within_range = density_min <= citation_density <= density_max
        
        # Check citation style consistency
        style_issues = self._check_citation_style(citations)
        
        # Check for primary vs secondary sources
        source_issues = self._check_source_types(citations)
        
        # Check for citation accuracy and completeness
        accuracy_issues = self._check_citation_accuracy(citations)
        
        # Check for citation distribution
        distribution_issues = self._check_citation_distribution(content, citations)
        
        # Collect all issues
        all_issues = []
        all_issues.extend(style_issues)
        all_issues.extend(source_issues)
        all_issues.extend(accuracy_issues)
        all_issues.extend(distribution_issues)
        
        if not density_within_range:
            if citation_density < density_min:
                all_issues.append({
                    "type": "citation_density_low",
                    "severity": 4,
                    "description": f"Citation density ({citation_density:.2%}) is below the minimum threshold ({density_min:.2%})",
                    "suggestion": "Add more citations to support claims and demonstrate research depth"
                })
            else:
                all_issues.append({
                    "type": "citation_density_high",
                    "severity": 3,
                    "description": f"Citation density ({citation_density:.2%}) exceeds the maximum threshold ({density_max:.2%})",
                    "suggestion": "Reduce citation density by synthesizing information and focusing on key sources"
                })
                
        # Calculate overall score
        style_score = 1.0 - (len(style_issues) * 0.1)
        source_score = 1.0 - (len(source_issues) * 0.1)
        accuracy_score = 1.0 - (len(accuracy_issues) * 0.1)
        distribution_score = 1.0 - (len(distribution_issues) * 0.1)
        density_score = 1.0 if density_within_range else 0.5
        
        # Adjust scores to be within [0,1]
        style_score = max(0.0, min(1.0, style_score))
        source_score = max(0.0, min(1.0, source_score))
        accuracy_score = max(0.0, min(1.0, accuracy_score))
        distribution_score = max(0.0, min(1.0, distribution_score))
        
        # Calculate overall score with weights
        overall_score = (
            style_score * 0.2 +
            source_score * 0.2 +
            accuracy_score * 0.3 +
            distribution_score * 0.1 +
            density_score * 0.2
        )
        
        return {
            "overall_score": overall_score,
            "dimension_scores": {
                "style": style_score,
                "sources": source_score,
                "accuracy": accuracy_score,
                "distribution": distribution_score,
                "density": density_score
            },
            "citation_count": len(citations),
            "citation_density": citation_density,
            "issues": all_issues
        }
        
    def get_improvement_suggestions(self, validation_results):
        """
        Generate improvement suggestions for citations.
        
        Args:
            validation_results (dict): Results from validate method
            
        Returns:
            list: Improvement suggestions
        """
        suggestions = []
        
        # Get results
        dimension_scores = validation_results["dimension_scores"]
        issues = validation_results["issues"]
        
        # Add suggestions based on scores
        if dimension_scores["style"] < 0.7:
            suggestions.append({
                "dimension": "citation_style",
                "importance": 4,
                "suggestion": "Standardize citation format",
                "details": "Citations show inconsistent formatting. Ensure all citations follow the same style guide consistently."
            })
            
        if dimension_scores["sources"] < 0.7:
            suggestions.append({
                "dimension": "citation_sources",
                "importance": 4,
                "suggestion": "Include more primary sources",
                "details": "The content relies too heavily on secondary sources. Incorporate more primary research to strengthen the academic foundation."
            })
            
        if dimension_scores["accuracy"] < 0.7:
            suggestions.append({
                "dimension": "citation_accuracy",
                "importance": 5,
                "suggestion": "Verify citation accuracy and completeness",
                "details": "Some citations have missing or incorrect information. Verify all citations against original sources."
            })
            
        if dimension_scores["distribution"] < 0.7:
            suggestions.append({
                "dimension": "citation_distribution",
                "importance": 3,
                "suggestion": "Distribute citations more evenly",
                "details": "Citations are clustered in certain sections. Ensure claims throughout the document are properly supported with citations."
            })
            
        if dimension_scores["density"] < 0.7:
            if validation_results["citation_density"] < self.config.get("citation_density_min", 0.05):
                suggestions.append({
                    "dimension": "citation_density",
                    "importance": 4,
                    "suggestion": "Increase citation frequency",
                    "details": f"The citation density ({validation_results['citation_density']:.2%}) is below recommended levels. Add more citations to support claims."
                })
            else:
                suggestions.append({
                    "dimension": "citation_density",
                    "importance": 3,
                    "suggestion": "Reduce citation frequency",
                    "details": f"The citation density ({validation_results['citation_density']:.2%}) is above recommended levels. Synthesize information more and reduce citation frequency."
                })
                
        # Add specific suggestions based on issues
        for issue in issues:
            if issue["severity"] >= 4 and "suggestion" in issue:  # Only add high severity issues
                if not any(s["suggestion"] == issue["suggestion"] for s in suggestions):
                    suggestions.append({
                        "dimension": "citation_" + issue["type"].split("_")[0],
                        "importance": issue["severity"],
                        "suggestion": issue["suggestion"],
                        "details": issue["description"]
                    })
                    
        return suggestions
        
    def _check_citation_style(self, citations):
        """Check citation style consistency."""
        issues = []
        
        if not citations:
            return issues
            
        # Count citation styles
        style_counts = {}
        for citation in citations:
            style = citation.get("style", "unknown")
            style_counts[style] = style_counts.get(style, 0) + 1
            
        # Check if multiple styles are used
        if len(style_counts) > 1:
            # Find dominant style
            dominant_style = max(style_counts.items(), key=lambda x: x[1])[0]
            
            # Add issue for inconsistent styles
            issues.append({
                "type": "citation_style_inconsistent",
                "severity": 3,
                "description": f"Multiple citation styles detected ({', '.join(style_counts.keys())})",
                "suggestion": f"Standardize all citations to {dominant_style} style"
            })
            
        return issues
        
    def _check_source_types(self, citations):
        """Check for primary vs secondary sources."""
        # This would implement source type checking
        # For now, return empty list
        return []
        
    def _check_citation_accuracy(self, citations):
        """Check citation accuracy and completeness."""
        # This would implement citation accuracy checking
        # For now, return empty list
        return []
        
    def _check_citation_distribution(self, content, citations):
        """Check citation distribution throughout content."""
        issues = []
        
        if not citations:
            return issues
            
        # Split content into sections (simplified)
        sections = content.split("\n\n")
        
        # Count citations per section
        section_counts = [0] * len(sections)
        for citation in citations:
            position = citation["position"]
            
            # Find which section contains this position
            current_pos = 0
            for i, section in enumerate(sections):
                if current_pos <= position < current_pos + len(section) + 2:  # +2 for "\n\n"
                    section_counts[i] += 1
                    break
                current_pos += len(section) + 2
                
        # Check for sections with no citations
        no_citation_sections = sum(1 for count in section_counts if count == 0)
        
        # Check for uneven distribution
        if no_citation_sections > len(sections) / 3:
            issues.append({
                "type": "citation_distribution_uneven",
                "severity": 3,
                "description": f"{no_citation_sections} out of {len(sections)} sections have no citations",
                "suggestion": "Distribute citations more evenly throughout the document"
            })
            
        return issues

class StructureAnalyzer:
    """Analyzes document structure and organization."""
    
    def __init__(self, config=None):
        """
        Initialize structure analyzer.
        
        Args:
            config (dict, optional): Configuration options
        """
        self.config = config or {}
        self.structure_interface = None
        self.page_interface = None
        self.metric_calculator = MetricCalculator()
        
    def set_structure_interface(self, interface):
        """Set interface to document structure system."""
        self.structure_interface = interface
        
    def set_page_interface(self, interface):
        """Set interface to page management system."""
        self.page_interface = interface
        
    def analyze(self, content, context=None):
        """
        Analyze document structure.
        
        Args:
            content (str): Content to analyze
            context (dict, optional): Additional context
            
        Returns:
            dict: Analysis results
        """
        # Extract structure elements
        structure = self._extract_structure(content)
        
        # Check heading hierarchy
        heading_issues = self._check_heading_hierarchy(structure["headings"])
        
        # Check section balance
        balance_issues = self._check_section_balance(structure["sections"])
        
        # Validate table of contents if applicable
        toc_issues = []
        if self.config.get("validate_toc", True) and "table_of_contents" in structure:
            toc_issues = self._validate_toc(structure["table_of_contents"], structure["headings"])
            
        # Check logical flow
        flow_issues = []
        if self.config.get("logical_flow_check", True):
            flow_issues = self._check_logical_flow(structure["sections"])
            
        # Calculate structure metrics
        metrics = self.metric_calculator.calculate_structure_metrics(structure)
        
        # Collect all issues
        all_issues = []
        all_issues.extend(heading_issues)
        all_issues.extend(balance_issues)
        all_issues.extend(toc_issues)
        all_issues.extend(flow_issues)
        
        # Calculate dimension scores
        heading_score = 1.0 - (len(heading_issues) * 0.2)
        balance_score = 1.0 - (len(balance_issues) * 0.15)
        toc_score = 1.0 - (len(toc_issues) * 0.1)
        flow_score = 1.0 - (len(flow_issues) * 0.25)
        
        # Adjust scores to be within [0,1]
        heading_score = max(0.0, min(1.0, heading_score))
        balance_score = max(0.0, min(1.0, balance_score))
        toc_score = max(0.0, min(1.0, toc_score))
        flow_score = max(0.0, min(1.0, flow_score))
        
        # Calculate overall score with weights
        overall_score = (
            heading_score * 0.3 +
            balance_score * 0.3 +
            toc_score * 0.1 +
            flow_score * 0.3
        )
        
        return {
            "overall_score": overall_score,
            "dimension_scores": {
                "heading_hierarchy": heading_score,
                "section_balance": balance_score,
                "toc_accuracy": toc_score,
                "logical_flow": flow_score
            },
            "structure": structure,
            "metrics": metrics,
            "issues": all_issues
        }
        
    def get_improvement_suggestions(self, analysis_results):
        """
        Generate improvement suggestions for document structure.
        
        Args:
            analysis_results (dict): Results from analyze method
            
        Returns:
            list: Improvement suggestions
        """
        suggestions = []
        
        # Get results
        dimension_scores = analysis_results["dimension_scores"]
        issues = analysis_results["issues"]
        
        # Add suggestions based on scores
        if dimension_scores["heading_hierarchy"] < 0.7:
            suggestions.append({
                "dimension": "heading_hierarchy",
                "importance": 4,
                "suggestion": "Fix heading hierarchy issues",
                "details": "The document contains heading level inconsistencies. Ensure headings follow a logical hierarchy without skipping levels."
            })
            
        if dimension_scores["section_balance"] < 0.7:
            suggestions.append({
                "dimension": "section_balance",
                "importance": 3,
                "suggestion": "Balance section lengths",
                "details": "Section lengths are unbalanced. Consider expanding shorter sections or condensing excessively long sections for better proportionality."
            })
            
        if dimension_scores["toc_accuracy"] < 0.7:
            suggestions.append({
                "dimension": "toc_accuracy",
                "importance": 3,
                "suggestion": "Update table of contents",
                "details": "The table of contents does not accurately reflect document headings. Update to ensure consistency with actual headings and page numbers."
            })
            
        if dimension_scores["logical_flow"] < 0.7:
            suggestions.append({
                "dimension": "logical_flow",
                "importance": 5,
                "suggestion": "Improve logical progression between sections",
                "details": "The document's logical flow could be improved. Rearrange sections to ensure a clear progression of ideas and add better transitions between sections."
            })
            
        # Add specific suggestions based on issues
        for issue in issues:
            if issue["severity"] >= 4 and "suggestion" in issue:  # Only add high severity issues
                if not any(s["suggestion"] == issue["suggestion"] for s in suggestions):
                    suggestions.append({
                        "dimension": "structure_" + issue["type"].split("_")[0],
                        "importance": issue["severity"],
                        "suggestion": issue["suggestion"],
                        "details": issue["description"]
                    })
                    
        return suggestions
        
    def _extract_structure(self, content):
        """Extract structure elements from content."""
        structure = {
            "headings": [],
            "sections": {},
            "table_of_contents": None
        }
        
        # Extract headings
        heading_pattern = r'^(#{1,6})\s+(.+)$'
        headings = []
        
        for i, line in enumerate(content.split('\n')):
            match = re.match(heading_pattern, line)
            if match:
                level = len(match.group(1))
                title = match.group(2).strip()
                
                headings.append({
                    "level": level,
                    "title": title,
                    "line": i
                })
                
        structure["headings"] = headings
        
        # Extract sections
        if headings:
            current_section = None
            section_content = []
            
            lines = content.split('\n')
            
            for i, line in enumerate(lines):
                # Check if this line is a heading
                is_heading = False
                for heading in headings:
                    if heading["line"] == i:
                        # Save previous section if exists
                        if current_section is not None:
                            structure["sections"][current_section] = '\n'.join(section_content)
                            
                        # Start new section
                        current_section = heading["title"]
                        section_content = [line]
                        is_heading = True
                        break
                        
                if not is_heading and current_section is not None:
                    section_content.append(line)
                    
            # Save final section
            if current_section is not None:
                structure["sections"][current_section] = '\n'.join(section_content)
                
        # Look for table of contents
        toc_pattern = r'(?i)^\s*(?:table\s+of\s+contents|contents)\s*$'
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            if re.match(toc_pattern, line):
                # Extract TOC content
                toc_content = []
                j = i + 1
                
                while j < len(lines) and not re.match(r'^#{1,6}\s+', lines[j]):
                    if lines[j].strip():
                        toc_content.append(lines[j])
                    j += 1
                    
                if toc_content:
                    structure["table_of_contents"] = '\n'.join(toc_content)
                    break
                    
        return structure
        
    def _check_heading_hierarchy(self, headings):
        """Check heading hierarchy for issues."""
        issues = []
        
        if not headings:
            return issues
            
        # Check for skipped levels
        prev_level = headings[0]["level"]
        
        for i, heading in enumerate(headings[1:], 1):
            current_level = heading["level"]
            
            # Heading level should not increase by more than 1
            if current_level > prev_level + 1:
                issues.append({
                    "type": "heading_level_skipped",
                    "severity": 4,
                    "description": f"Heading level skipped from {prev_level} to {current_level} at '{heading['title']}'",
                    "suggestion": f"Add intermediate heading level {prev_level + 1} before '{heading['title']}'"
                })
                
            prev_level = current_level
            
        # Check for maximum depth
        max_depth = self.config.get("heading_depth_max", 3)
        deep_headings = [h for h in headings if h["level"] > max_depth]
        
        if deep_headings:
            issues.append({
                "type": "heading_too_deep",
                "severity": 3,
                "description": f"Document contains {len(deep_headings)} headings deeper than level {max_depth}",
                "suggestion": f"Restructure document to use at most {max_depth} heading levels"
            })
            
        return issues
        
    def _check_section_balance(self, sections):
        """Check section balance for issues."""
        issues = []
        
        if not sections:
            return issues
            
        # Calculate section lengths
        section_lengths = {title: len(content.split()) for title, content in sections.items()}
        
        # Check for very short sections
        short_sections = [title for title, length in section_lengths.items() if length < 100]
        if short_sections:
            issues.append({
                "type": "section_too_short",
                "severity": 2,
                "description": f"Document contains {len(short_sections)} very short sections",
                "suggestion": "Expand short sections or merge them with related sections"
            })
            
        # Check for very long sections
        long_sections = [title for title, length in section_lengths.items() if length > 1000]
        if long_sections:
            issues.append({
                "type": "section_too_long",
                "severity": 3,
                "description": f"Document contains {len(long_sections)} very long sections",
                "suggestion": "Break long sections into smaller, focused sections"
            })
            
        # Check for section balance
        if len(section_lengths) >= 3:
            avg_length = sum(section_lengths.values()) / len(section_lengths)
            
            # Check for sections much shorter or longer than average
            unbalanced = [
                title for title, length in section_lengths.items()
                if length < avg_length * 0.5 or length > avg_length * 2.0
            ]
            
            if len(unbalanced) > len(section_lengths) / 3:
                issues.append({
                    "type": "section_balance_poor",
                    "severity": 3,
                    "description": "Document sections are poorly balanced in length",
                    "suggestion": "Aim for more consistent section lengths throughout the document"
                })
                
        return issues
        
    def _validate_toc(self, toc_content, headings):
        """Validate table of contents against actual headings."""
        issues = []
        
        if not toc_content or not headings:
            return issues
            
        # Extract heading titles
        heading_titles = [h["title"] for h in headings]
        
        # Extract TOC entries
        toc_entries = []
        for line in toc_content.split('\n'):
            # Look for patterns like "1. Introduction" or "* Introduction" or "Introduction....... 5"
            match = re.search(r'(?:\d+\.|[\*\-•]|\s)\s*([^\.]+)(?:\.+\s*\d+)?', line)
            if match:
                toc_entries.append(match.group(1).strip())
                
        # Check for missing entries
        missing_entries = [title for title in heading_titles if not any(title in entry for entry in toc_entries)]
        if missing_entries:
            issues.append({
                "type": "toc_missing_entries",
                "severity": 3,
                "description": f"Table of contents is missing {len(missing_entries)} headings",
                "suggestion": "Update table of contents to include all document headings"
            })
            
        # Check for extra entries
        extra_entries = [entry for entry in toc_entries if not any(entry in title for title in heading_titles)]
        if extra_entries:
            issues.append({
                "type": "toc_extra_entries",
                "severity": 2,
                "description": f"Table of contents contains {len(extra_entries)} entries not found in document",
                "suggestion": "Remove or update table of contents entries that don't match document headings"
            })
            
        return issues
        
    def _check_logical_flow(self, sections):
        """Check logical flow between sections."""
        # This would implement logical flow checking
        # For now, return empty list
        return []

class ConsistencyChecker:
    """Checks consistency in terminology and narrative."""
    
    def __init__(self, config=None):
        """
        Initialize consistency checker.
        
        Args:
            config (dict, optional): Configuration options
        """
        self.config = config or {}
        self.stitching_interface = None
        self.content_differentiator = ContentDifferentiator()
        
    def set_stitching_interface(self, interface):
        """Set interface to knowledge stitching system."""
        self.stitching_interface = interface
        
    def check(self, content, context=None):
        """
        Check content for consistency issues.
        
        Args:
            content (str): Content to check
            context (dict, optional): Additional context
            
        Returns:
            dict: Consistency check results
        """
        # Calculate consistency metrics
        metrics = self.content_differentiator.calculate_consistency_metrics(content)
        
        # Check terminology consistency
        terminology_issues = self._check_terminology_consistency(content, metrics)
        
        # Check narrative consistency
        narrative_issues = self._check_narrative_consistency(content, metrics)
        
        # Check cross-references
        cross_ref_issues = []
        if self.config.get("cross_reference_check", True):
            cross_ref_issues = self._check_cross_references(content)
            
        # Check argument progression
        argument_issues = []
        if self.config.get("argument_progression_check", True):
            argument_issues = self._check_argument_progression(content)
            
        # Collect all issues
        all_issues = []
        all_issues.extend(terminology_issues)
        all_issues.extend(narrative_issues)
        all_issues.extend(cross_ref_issues)
        all_issues.extend(argument_issues)
        
        # Calculate dimension scores
        terminology_score = 1.0 - (len(terminology_issues) * 0.2)
        narrative_score = 1.0 - (len(narrative_issues) * 0.15)
        cross_ref_score = 1.0 - (len(cross_ref_issues) * 0.1)
        argument_score = 1.0 - (len(argument_issues) * 0.25)
        
        # Adjust scores to be within [0,1]
        terminology_score = max(0.0, min(1.0, terminology_score))
        narrative_score = max(0.0, min(1.0, narrative_score))
        cross_ref_score = max(0.0, min(1.0, cross_ref_score))
        argument_score = max(0.0, min(1.0, argument_score))
        
        # Calculate overall score with weights
        overall_score = (
            terminology_score * 0.3 +
            narrative_score * 0.3 +
            cross_ref_score * 0.1 +
            argument_score * 0.3
        )
        
        return {
            "overall_score": overall_score,
            "dimension_scores": {
                "terminology_consistency": terminology_score,
                "narrative_consistency": narrative_score,
                "cross_references": cross_ref_score,
                "argument_progression": argument_score
            },
            "metrics": metrics,
            "issues": all_issues
        }
        
    def get_improvement_suggestions(self, check_results):
        """
        Generate improvement suggestions for consistency.
        
        Args:
            check_results (dict): Results from check method
            
        Returns:
            list: Improvement suggestions
        """
        suggestions = []
        
        # Get results
        dimension_scores = check_results["dimension_scores"]
        issues = check_results["issues"]
        
        # Add suggestions based on scores
        if dimension_scores["terminology_consistency"] < 0.7:
            suggestions.append({
                "dimension": "terminology_consistency",
                "importance": 4,
                "suggestion": "Standardize terminology usage",
                "details": "The document uses inconsistent terminology across sections. Create a terminology guide and apply it consistently."
            })
            
        if dimension_scores["narrative_consistency"] < 0.7:
            suggestions.append({
                "dimension": "narrative_consistency",
                "importance": 4,
                "suggestion": "Improve narrative flow",
                "details": "The document's narrative voice or perspective shifts between sections. Maintain a consistent narrative approach throughout."
            })
            
        if dimension_scores["cross_references"] < 0.7:
            suggestions.append({
                "dimension": "cross_references",
                "importance": 3,
                "suggestion": "Fix cross-reference issues",
                "details": "Some cross-references within the document are incorrect or broken. Verify and update all internal references."
            })
            
        if dimension_scores["argument_progression"] < 0.7:
            suggestions.append({
                "dimension": "argument_progression",
                "importance": 5,
                "suggestion": "Strengthen logical argument progression",
                "details": "The document's arguments don't build consistently or contain contradictions. Restructure to ensure logical progression of ideas."
            })
            
        # Add specific suggestions based on issues
        for issue in issues:
            if issue["severity"] >= 4 and "suggestion" in issue:  # Only add high severity issues
                if not any(s["suggestion"] == issue["suggestion"] for s in suggestions):
                    suggestions.append({
                        "dimension": "consistency_" + issue["type"].split("_")[0],
                        "importance": issue["severity"],
                        "suggestion": issue["suggestion"],
                        "details": issue["description"]
                    })
                    
        return suggestions
        
    def _check_terminology_consistency(self, content, metrics):
        """Check terminology consistency throughout content."""
        # This would implement terminology consistency checking
        # For now, return empty list
        return []
        
    def _check_narrative_consistency(self, content, metrics):
        """Check narrative consistency throughout content."""
        # This would implement narrative consistency checking
        # For now, return empty list
        return []
        
    def _check_cross_references(self, content):
        """Check cross-references within content."""
        # This would implement cross-reference checking
        # For now, return empty list
        return []
        
    def _check_argument_progression(self, content):
        """Check argument progression throughout content."""
        # This would implement argument progression checking
        # For now, return empty list
        return []

class ReadabilityAssessor:
    """Assesses readability for target audiences."""
    
    def __init__(self, config=None):
        """
        Initialize readability assessor.
        
        Args:
            config (dict, optional): Configuration options
        """
        self.config = config or {}
        self.grammar_interface = None
        self.nlp_engine = NLPAnalysisEngine()
        
    def set_grammar_interface(self, interface):
        """Set interface to grammar system."""
        self.grammar_interface = interface
        
    def assess(self, content, context=None):
        """
        Assess content readability.
        
        Args:
            content (str): Content to assess
            context (dict, optional): Additional context
            
        Returns:
            dict: Assessment results
        """
        # Calculate readability metrics
        metrics = self.nlp_engine.calculate_readability_metrics(content)
        
        # Get target audience
        target_audience = self.config.get("target_audience", "academic")
        
        # Check readability level
        level_issues = self._check_readability_level(metrics, target_audience)
        
        # Check sentence complexity
        complexity_issues = self._check_sentence_complexity(content)
        
        # Check vocabulary usage
        vocabulary_issues = self._check_vocabulary_usage(content, target_audience)
        
        # Check jargon usage
        jargon_issues = self._check_jargon_usage(content, target_audience)
        
        # Collect all issues
        all_issues = []
        all_issues.extend(level_issues)
        all_issues.extend(complexity_issues)
        all_issues.extend(vocabulary_issues)
        all_issues.extend(jargon_issues)
        
        # Calculate dimension scores
        level_score = 1.0 - (len(level_issues) * 0.3)
        complexity_score = 1.0 - (len(complexity_issues) * 0.2)
        vocabulary_score = 1.0 - (len(vocabulary_issues) * 0.25)
        jargon_score = 1.0 - (len(jargon_issues) * 0.25)
        
        # Adjust scores to be within [0,1]
        level_score = max(0.0, min(1.0, level_score))
        complexity_score = max(0.0, min(1.0, complexity_score))
        vocabulary_score = max(0.0, min(1.0, vocabulary_score))
        jargon_score = max(0.0, min(1.0, jargon_score))
        
        # Calculate overall score with weights
        overall_score = (
            level_score * 0.4 +
            complexity_score * 0.2 +
            vocabulary_score * 0.2 +
            jargon_score * 0.2
        )
        
        return {
            "overall_score": overall_score,
            "dimension_scores": {
                "readability_level": level_score,
                "sentence_complexity": complexity_score,
                "vocabulary_usage": vocabulary_score,
                "jargon_usage": jargon_score
            },
            "target_audience": target_audience,
            "metrics": metrics,
            "issues": all_issues
        }
        
    def get_improvement_suggestions(self, assessment_results):
        """
        Generate improvement suggestions for readability.
        
        Args:
            assessment_results (dict): Results from assess method
            
        Returns:
            list: Improvement suggestions
        """
        suggestions = []
        
        # Get results
        dimension_scores = assessment_results["dimension_scores"]
        target_audience = assessment_results["target_audience"]
        issues = assessment_results["issues"]
        
        # Add suggestions based on scores
        if dimension_scores["readability_level"] < 0.7:
            if target_audience == "general":
                suggestions.append({
                    "dimension": "readability_level",
                    "importance": 4,
                    "suggestion": "Simplify content for general audience",
                    "details": "The content is too complex for a general audience. Use shorter sentences, simpler words, and clearer explanations."
                })
            elif target_audience == "academic":
                suggestions.append({
                    "dimension": "readability_level",
                    "importance": 3,
                    "suggestion": "Adjust readability for academic audience",
                    "details": "While academic writing can be complex, ensure clarity is maintained. Balance technical detail with clear exposition."
                })
            else:
                suggestions.append({
                    "dimension": "readability_level",
                    "importance": 4,
                    "suggestion": "Adjust readability for target audience",
                    "details": f"The content's readability level is not appropriate for the {target_audience} audience. Adjust complexity accordingly."
                })
                
        if dimension_scores["sentence_complexity"] < 0.7:
            suggestions.append({
                "dimension": "sentence_complexity",
                "importance": 3,
                "suggestion": "Vary sentence structure",
                "details": "The document uses too many complex sentences or too many simple sentences. Aim for a balanced mix of sentence structures."
            })
            
        if dimension_scores["vocabulary_usage"] < 0.7:
            suggestions.append({
                "dimension": "vocabulary_usage",
                "importance": 3,
                "suggestion": "Adjust vocabulary for audience",
                "details": f"The vocabulary level is not well-matched to the {target_audience} audience. Simplify or enrich vocabulary as appropriate."
            })
            
        if dimension_scores["jargon_usage"] < 0.7:
            suggestions.append({
                "dimension": "jargon_usage",
                "importance": 4,
                "suggestion": "Manage technical terminology",
                "details": "The document contains excessive jargon or undefined technical terms. Define terms on first use or reduce jargon as appropriate."
            })
            
        # Add specific suggestions based on issues
        for issue in issues:
            if issue["severity"] >= 4 and "suggestion" in issue:  # Only add high severity issues
                if not any(s["suggestion"] == issue["suggestion"] for s in suggestions):
                    suggestions.append({
                        "dimension": "readability_" + issue["type"].split("_")[0],
                        "importance": issue["severity"],
                        "suggestion": issue["suggestion"],
                        "details": issue["description"]
                    })
                    
        return suggestions
        
    def _check_readability_level(self, metrics, target_audience):
        """Check if readability level is appropriate for target audience."""
        issues = []
        
        # Get target ranges based on audience
        if target_audience == "general":
            flesch_kincaid_range = [60, 80]  # Easier to read
        elif target_audience == "academic":
            flesch_kincaid_range = [30, 50]  # More complex
        else:
            flesch_kincaid_range = self.config.get("flesch_kincaid_range", [40, 60])
            
        # Check Flesch-Kincaid Reading Ease score
        flesch_reading_ease = metrics.get("flesch_reading_ease", 50)
        
        if flesch_reading_ease < flesch_kincaid_range[0]:
            issues.append({
                "type": "readability_too_complex",
                "severity": 4,
                "description": f"Content readability score ({flesch_reading_ease:.1f}) is below the target range for {target_audience} audience",
                "suggestion": "Simplify language and shorten sentences to improve readability"
            })
        elif flesch_reading_ease > flesch_kincaid_range[1]:
            issues.append({
                "type": "readability_too_simple",
                "severity": 3,
                "description": f"Content readability score ({flesch_reading_ease:.1f}) is above the target range for {target_audience} audience",
                "suggestion": "Use more sophisticated language and varied sentence structures if appropriate for audience"
            })
            
        return issues
        
    def _check_sentence_complexity(self, content):
        """Check sentence complexity variation."""
        # This would implement sentence complexity checking
        # For now, return empty list
        return []
        
    def _check_vocabulary_usage(self, content, target_audience):
        """Check vocabulary usage for target audience."""
        # This would implement vocabulary usage checking
        # For now, return empty list
        return []
        
    def _check_jargon_usage(self, content, target_audience):
        """Check jargon usage for target audience."""
        # This would implement jargon usage checking
        # For now, return empty list
        return []

class FactualIntegrityValidator:
    """Validates factual integrity and accuracy."""
    
    def __init__(self, config=None):
        """
        Initialize factual integrity validator.
        
        Args:
            config (dict, optional): Configuration options
        """
        self.config = config or {}
        self.fact_verification_system = FactVerificationSystem()
        
    def validate(self, content, context=None):
        """
        Validate factual integrity of content.
        
        Args:
            content (str): Content to validate
            context (dict, optional): Additional context
            
        Returns:
            dict: Validation results
        """
        # Get fact checking level
        fact_checking_level = self.config.get("fact_checking_level", "rigorous")
        
        # Extract claims
        claims = self.fact_verification_system.extract_claims(content)
        
        # Verify claims
        verified_claims = self.fact_verification_system.verify_claims(claims, fact_checking_level)
        
        # Check for contradictions
        contradiction_issues = []
        if self.config.get("contradiction_detection", True):
            contradiction_issues = self._check_contradictions(verified_claims)
            
        # Check for unsupported assertions
        unsupported_issues = self._check_unsupported_assertions(verified_claims)
        
        # Check for uncertainty handling
        uncertainty_issues = []
        if self.config.get("uncertainty_highlighting", True):
            uncertainty_issues = self._check_uncertainty_handling(content)
            
        # Check for source quality
        source_issues = []
        if self.config.get("source_verification", True):
            source_issues = self._check_source_quality(verified_claims)
            
        # Collect all issues
        all_issues = []
        all_issues.extend(contradiction_issues)
        all_issues.extend(unsupported_issues)
        all_issues.extend(uncertainty_issues)
        all_issues.extend(source_issues)
        
        # Calculate accuracy stats
        total_claims = len(verified_claims)
        verified_count = sum(1 for claim in verified_claims if claim.get("verified", False))
        accuracy_rate = verified_count / max(1, total_claims)
        
        # Calculate dimension scores
        contradiction_score = 1.0 - (len(contradiction_issues) * 0.4)
        unsupported_score = 1.0 - (len(unsupported_issues) * 0.2)
        uncertainty_score = 1.0 - (len(uncertainty_issues) * 0.1)
        source_score = 1.0 - (len(source_issues) * 0.3)
        
        # Adjust scores to be within [0,1]
        contradiction_score = max(0.0, min(1.0, contradiction_score))
        unsupported_score = max(0.0, min(1.0, unsupported_score))
        uncertainty_score = max(0.0, min(1.0, uncertainty_score))
        source_score = max(0.0, min(1.0, source_score))
        
        # Calculate overall score with weights
        overall_score = (
            accuracy_rate * 0.4 +
            contradiction_score * 0.3 +
            unsupported_score * 0.1 +
            uncertainty_score * 0.1 +
            source_score * 0.1
        )
        
        return {
            "overall_score": overall_score,
            "dimension_scores": {
                "accuracy_rate": accuracy_rate,
                "contradiction_free": contradiction_score,
                "assertion_support": unsupported_score,
                "uncertainty_handling": uncertainty_score,
                "source_quality": source_score
            },
            "claim_count": total_claims,
            "verified_count": verified_count,
            "issues": all_issues
        }
        
    def get_improvement_suggestions(self, validation_results):
        """
        Generate improvement suggestions for factual integrity.
        
        Args:
            validation_results (dict): Results from validate method
            
        Returns:
            list: Improvement suggestions
        """
        suggestions = []
        
        # Get results
        dimension_scores = validation_results["dimension_scores"]
        issues = validation_results["issues"]
        
        # Add suggestions based on scores
        if dimension_scores["accuracy_rate"] < 0.8:
            suggestions.append({
                "dimension": "factual_accuracy",
                "importance": 5,
                "suggestion": "Verify factual claims",
                "details": f"The document has a relatively low accuracy rate ({dimension_scores['accuracy_rate']:.2%}). Verify all factual statements against reliable sources."
            })
            
        if dimension_scores["contradiction_free"] < 0.8:
            suggestions.append({
                "dimension": "factual_consistency",
                "importance": 5,
                "suggestion": "Resolve contradictory statements",
                "details": "The document contains contradictory factual claims. Identify and resolve these contradictions to maintain integrity."
            })
            
        if dimension_scores["assertion_support"] < 0.7:
            suggestions.append({
                "dimension": "assertion_support",
                "importance": 4,
                "suggestion": "Support assertions with evidence",
                "details": "Several assertions lack sufficient supporting evidence. Add citations or supporting data for key claims."
            })
            
        if dimension_scores["uncertainty_handling"] < 0.7:
            suggestions.append({
                "dimension": "uncertainty_handling",
                "importance": 3,
                "suggestion": "Improve uncertainty communication",
                "details": "The document doesn't adequately communicate uncertainty where appropriate. Use qualifying language for tentative conclusions or evolving topics."
            })
            
        if dimension_scores["source_quality"] < 0.7:
            suggestions.append({
                "dimension": "source_quality",
                "importance": 4,
                "suggestion": "Use higher-quality sources",
                "details": "Some claims rely on questionable sources. Prefer peer-reviewed, authoritative, and recent sources for factual claims."
            })
            
        # Add specific suggestions based on issues
        for issue in issues:
            if issue["severity"] >= 4 and "suggestion" in issue:  # Only add high severity issues
                if not any(s["suggestion"] == issue["suggestion"] for s in suggestions):
                    suggestions.append({
                        "dimension": "factual_" + issue["type"].split("_")[0],
                        "importance": issue["severity"],
                        "suggestion": issue["suggestion"],
                        "details": issue["description"]
                    })
                    
        return suggestions
        
    def _check_contradictions(self, verified_claims):
        """Check for contradictory claims."""
        # This would implement contradiction checking
        # For now, return empty list
        return []
        
    def _check_unsupported_assertions(self, verified_claims):
        """Check for unsupported assertions."""
        issues = []
        
        # Count unverified claims
        unverified_claims = [claim for claim in verified_claims if not claim.get("verified", False)]
        
        if len(unverified_claims) > 5:
            issues.append({
                "type": "factual_unsupported_claims",
                "severity": 4,
                "description": f"Document contains {len(unverified_claims)} unsupported factual claims",
                "suggestion": "Add citations or evidence for unsupported claims"
            })
            
        return issues
        
    def _check_uncertainty_handling(self, content):
        """Check for appropriate handling of uncertainty."""
        # This would implement uncertainty handling checking
        # For now, return empty list
        return []
        
    def _check_source_quality(self, verified_claims):
        """Check quality of sources used for factual claims."""
        # This would implement source quality checking
        # For now, return empty list
        return []

# Main Evaluation Framework class
class EvaluationFramework:
    """
    Main service for comprehensive content evaluation.
    Provides multi-dimensional assessment of generated content.
    """
    
    def __init__(self, config=None):
        """
        Initialize the evaluation framework with optional configuration.
        
        Args:
            config (dict, optional): Configuration options for the framework
        """
        # Get default configuration
        default_config = self._get_default_config()
        
        # Merge provided config with defaults if config is provided
        if config:
            for key in default_config:
                if key in config:
                    default_config[key].update(config[key])
                    
        self.config = default_config
        
        # Get document structure config from LLMConfig
        from config import config_manager
        if hasattr(config_manager.config, "document_structure"):
            self.doc_structure = config_manager.config.document_structure
        else:
            self.doc_structure = None
        
        # Initialize evaluator components
        self.quality_evaluator = ContentQualityEvaluator(self.config.get("quality", {}))
        self.citation_validator = CitationValidator(self.config.get("citation", {}))
        self.structure_analyzer = StructureAnalyzer(self.config.get("structure", {}))
        self.consistency_checker = ConsistencyChecker(self.config.get("consistency", {}))
        self.readability_assessor = ReadabilityAssessor(self.config.get("readability", {}))
        self.factual_validator = FactualIntegrityValidator(self.config.get("factual", {}))
        
        # Initialize component interfaces
        self._init_component_interfaces()
        
    def _get_default_config(self):
        """
        Get default configuration for the evaluation framework.
        
        Returns:
            dict: Default configuration
        """
        # Get document structure config from LLMConfig if available
        from config import config_manager
        doc_structure = None
        if hasattr(config_manager.config, "document_structure"):
            doc_structure = config_manager.config.document_structure

        return {
            "quality": {
                "content_depth_weight": 0.3,
                "coherence_weight": 0.3,
                "clarity_weight": 0.2,
                "relevance_weight": 0.2,
                "minimum_threshold": 0.7,
                "document_structure": doc_structure
            },
            "citation": {
                "validate_sources": True,
                "citation_density_min": 0.05,
                "citation_density_max": 0.2,
                "style_strictness": "high",
                "require_primary_sources": True
            },
            "structure": {
                "heading_depth_max": 3,
                "section_balance_importance": "high",
                "validate_toc": True,
                "logical_flow_check": True
            },
            "consistency": {
                "terminology_strictness": "high",
                "narrative_flow_importance": "high",
                "cross_reference_check": True,
                "argument_progression_check": True
            },
            "readability": {
                "target_audience": "academic",
                "flesch_kincaid_range": [30, 50],
                "sentence_complexity_variance": "medium",
                "jargon_allowance": "field-appropriate"
            },
            "factual": {
                "fact_checking_level": "rigorous",
                "source_verification": True,
                "contradiction_detection": True,
                "uncertainty_highlighting": True
            }
        }
        
    def _init_component_interfaces(self):
        """Initialize interfaces with other system components."""
        # These would connect to actual system components in implementation
        self.paragraph_grammar_interface = None  # Interface to Paragraph & Grammar System
        self.citation_system_interface = None    # Interface to Citation System
        self.document_structure_interface = None  # Interface to Document Structure System
        self.knowledge_stitching_interface = None  # Interface to Knowledge Stitching System
        self.page_management_interface = None    # Interface to Page Management System
        
    def connect_component(self, component_type, component_instance):
        """
        Connect the evaluation framework with another system component.
        
        Args:
            component_type (str): Type of component to connect
            component_instance: Instance of the component to connect
            
        Returns:
            bool: Success status
        """
        if component_type == "paragraph_grammar":
            self.paragraph_grammar_interface = component_instance
            self.quality_evaluator.set_grammar_interface(component_instance)
            self.readability_assessor.set_grammar_interface(component_instance)
            return True
        elif component_type == "citation":
            self.citation_system_interface = component_instance
            self.citation_validator.set_citation_interface(component_instance)
            return True
        elif component_type == "document_structure":
            self.document_structure_interface = component_instance
            self.structure_analyzer.set_structure_interface(component_instance)
            return True
        elif component_type == "knowledge_stitching":
            self.knowledge_stitching_interface = component_instance
            self.consistency_checker.set_stitching_interface(component_instance)
            return True
        elif component_type == "page_management":
            self.page_management_interface = component_instance
            self.structure_analyzer.set_page_interface(component_instance)
            return True
        else:
            return False
            
    def evaluate_content(self, content, context=None, detailed=False):
        """
        Perform comprehensive evaluation of content.
        
        Args:
            content (str): Content to evaluate
            context (dict, optional): Additional context information
            detailed (bool): Whether to return detailed evaluation results
            
        Returns:
            dict: Evaluation results
        """
        # Evaluate content quality
        quality_results = self.quality_evaluator.evaluate(content, context)
        
        # Validate citations
        citation_results = self.citation_validator.validate(content, context)
        
        # Analyze structure
        structure_results = self.structure_analyzer.analyze(content, context)
        
        # Check consistency
        consistency_results = self.consistency_checker.check(content, context)
        
        # Assess readability
        readability_results = self.readability_assessor.assess(content, context)
        
        # Validate factual integrity
        factual_results = self.factual_validator.validate(content, context)
        
        # Calculate overall score
        dimension_scores = [
            quality_results["overall_score"],
            citation_results["overall_score"],
            structure_results["overall_score"],
            consistency_results["overall_score"],
            readability_results["overall_score"],
            factual_results["overall_score"]
        ]
        
        overall_score = sum(dimension_scores) / len(dimension_scores)
        
        # Generate improvement suggestions
        suggestions = self._generate_improvement_suggestions(
            quality_results, citation_results, structure_results,
            consistency_results, readability_results, factual_results
        )
        
        # Create response
        evaluation_results = {
            "overall_score": overall_score,
            "dimension_scores": {
                "quality": quality_results["overall_score"],
                "citations": citation_results["overall_score"],
                "structure": structure_results["overall_score"],
                "consistency": consistency_results["overall_score"],
                "readability": readability_results["overall_score"],
                "factual_integrity": factual_results["overall_score"]
            },
            "improvement_suggestions": suggestions,
            "evaluation_summary": self._generate_evaluation_summary(
                overall_score, quality_results, citation_results, structure_results,
                consistency_results, readability_results, factual_results
            )
        }
        
        # Add detailed results if requested
        if detailed:
            evaluation_results["detailed_results"] = {
                "quality": quality_results,
                "citations": citation_results,
                "structure": structure_results,
                "consistency": consistency_results,
                "readability": readability_results,
                "factual_integrity": factual_results
            }
            
        return evaluation_results
        
    def _generate_improvement_suggestions(self, quality_results, citation_results,
                                         structure_results, consistency_results,
                                         readability_results, factual_results):
        """
        Generate actionable improvement suggestions based on evaluation results.
        
        Returns:
            list: List of improvement suggestions
        """
        suggestions = []
        
        # Generate quality improvement suggestions
        quality_suggestions = self.quality_evaluator.get_improvement_suggestions(quality_results)
        suggestions.extend(quality_suggestions)
        
        # Generate citation improvement suggestions
        citation_suggestions = self.citation_validator.get_improvement_suggestions(citation_results)
        suggestions.extend(citation_suggestions)
        
        # Generate structure improvement suggestions
        structure_suggestions = self.structure_analyzer.get_improvement_suggestions(structure_results)
        suggestions.extend(structure_suggestions)
        
        # Generate consistency improvement suggestions
        consistency_suggestions = self.consistency_checker.get_improvement_suggestions(consistency_results)
        suggestions.extend(consistency_suggestions)
        
        # Generate readability improvement suggestions
        readability_suggestions = self.readability_assessor.get_improvement_suggestions(readability_results)
        suggestions.extend(readability_suggestions)
        
        # Generate factual integrity improvement suggestions
        factual_suggestions = self.factual_validator.get_improvement_suggestions(factual_results)
        suggestions.extend(factual_suggestions)
        
        # Sort suggestions by importance
        suggestions.sort(key=lambda x: x.get("importance", 0), reverse=True)
        
        return suggestions
        
    def _generate_evaluation_summary(self, overall_score, quality_results, citation_results,
                                    structure_results, consistency_results,
                                    readability_results, factual_results):
        """
        Generate a human-readable summary of the evaluation results.
        
        Returns:
            str: Evaluation summary
        """
        # Generate summary based on overall score
        if overall_score >= 0.9:
            quality_level = "excellent"
        elif overall_score >= 0.8:
            quality_level = "very good"
        elif overall_score >= 0.7:
            quality_level = "good"
        elif overall_score >= 0.6:
            quality_level = "acceptable"
        elif overall_score >= 0.5:
            quality_level = "needs improvement"
        else:
            quality_level = "requires significant revision"
            
        # Identify strongest and weakest dimensions
        dimension_scores = {
            "content quality": quality_results["overall_score"],
            "citation quality": citation_results["overall_score"],
            "structural organization": structure_results["overall_score"],
            "consistency": consistency_results["overall_score"],
            "readability": readability_results["overall_score"],
            "factual integrity": factual_results["overall_score"]
        }
        
        strongest_dimension = max(dimension_scores.items(), key=lambda x: x[1])
        weakest_dimension = min(dimension_scores.items(), key=lambda x: x[1])
        
        # Format the summary
        summary = f"The content is of {quality_level} quality with an overall score of {overall_score:.2f}. "
        summary += f"Its strongest aspect is {strongest_dimension[0]} ({strongest_dimension[1]:.2f}), "
        summary += f"while {weakest_dimension[0]} ({weakest_dimension[1]:.2f}) could use the most improvement. "
        
        # Add recommendation based on overall quality
        if overall_score >= 0.8:
            summary += "The content is ready for submission with minor revisions."
        elif overall_score >= 0.6:
            summary += "The content requires moderate revisions before submission."
        else:
            summary += "The content requires substantial revisions before submission."
            
        return summary
        
    def compare_versions(self, original_content, revised_content, context=None):
        """
        Compare original and revised content to evaluate improvements.
        
        Args:
            original_content (str): Original content
            revised_content (str): Revised content
            context (dict, optional): Additional context information
            
        Returns:
            dict: Comparison results
        """
        # Evaluate both versions
        original_evaluation = self.evaluate_content(original_content, context)
        revised_evaluation = self.evaluate_content(revised_content, context)
        
        # Calculate improvements
        score_changes = {
            dimension: revised_evaluation["dimension_scores"][dimension] - original_evaluation["dimension_scores"][dimension]
            for dimension in original_evaluation["dimension_scores"]
        }
        
        overall_improvement = revised_evaluation["overall_score"] - original_evaluation["overall_score"]
        
        # Generate comparison summary
        if overall_improvement > 0.1:
            comparison_summary = "Significant improvement"
        elif overall_improvement > 0.05:
            comparison_summary = "Moderate improvement"
        elif overall_improvement > 0.01:
            comparison_summary = "Slight improvement"
        elif overall_improvement > -0.01:
            comparison_summary = "No significant change"
        elif overall_improvement > -0.05:
            comparison_summary = "Slight regression"
        elif overall_improvement > -0.1:
            comparison_summary = "Moderate regression"
        else:
            comparison_summary = "Significant regression"
            
        # Identify most improved and most regressed dimensions
        most_improved = max(score_changes.items(), key=lambda x: x[1])
        most_regressed = min(score_changes.items(), key=lambda x: x[1])
        
        comparison_details = f"{comparison_summary} with an overall change of {overall_improvement:.2f}. "
        
        if most_improved[1] > 0:
            comparison_details += f"Most improved dimension: {most_improved[0]} (+{most_improved[1]:.2f}). "
            
        if most_regressed[1] < 0:
            comparison_details += f"Most regressed dimension: {most_regressed[0]} ({most_regressed[1]:.2f})."
            
        return {
            "original_score": original_evaluation["overall_score"],
            "revised_score": revised_evaluation["overall_score"],
            "overall_improvement": overall_improvement,
            "dimension_changes": score_changes,
            "comparison_summary": comparison_summary,
            "comparison_details": comparison_details,
            "remaining_suggestions": revised_evaluation["improvement_suggestions"]
        }
        
    def get_evaluation_metrics(self):
        """
        Get all available evaluation metrics.
        
        Returns:
            dict: Available metrics by category
        """
        metrics = {
            "quality": self.quality_evaluator.get_available_metrics() if hasattr(self.quality_evaluator, "get_available_metrics") else {},
            "citation": self.citation_validator.get_available_metrics() if hasattr(self.citation_validator, "get_available_metrics") else {},
            "structure": self.structure_analyzer.get_available_metrics() if hasattr(self.structure_analyzer, "get_available_metrics") else {},
            "consistency": self.consistency_checker.get_available_metrics() if hasattr(self.consistency_checker, "get_available_metrics") else {},
            "readability": self.readability_assessor.get_available_metrics() if hasattr(self.readability_assessor, "get_available_metrics") else {},
            "factual": self.factual_validator.get_available_metrics() if hasattr(self.factual_validator, "get_available_metrics") else {}
        }
        
        return metrics
        
    def customize_evaluation(self, evaluation_profile):
        """
        Apply a custom evaluation profile with dimension weights and thresholds.
        
        Args:
            evaluation_profile (dict): Custom evaluation profile
            
        Returns:
            bool: Success status
        """
        # Update configuration
        if "quality" in evaluation_profile:
            self.quality_evaluator.update_config(evaluation_profile["quality"])
            
        if "citation" in evaluation_profile:
            self.citation_validator.update_config(evaluation_profile["citation"])
            
        if "structure" in evaluation_profile:
            self.structure_analyzer.update_config(evaluation_profile["structure"])
            
        if "consistency" in evaluation_profile:
            self.consistency_checker.update_config(evaluation_profile["consistency"])
            
        if "readability" in evaluation_profile:
            self.readability_assessor.update_config(evaluation_profile["readability"])
            
        if "factual" in evaluation_profile:
            self.factual_validator.update_config(evaluation_profile["factual"])
            
        return True

# Module implementation for integration with the pipeline
class EvaluationModule(Module):
    """Module for integrating evaluation framework into the content generation pipeline."""
    
    def __init__(self, evaluation_framework=None):
        """
        Initialize the evaluation module.
        
        Args:
            evaluation_framework: Optional EvaluationFramework instance
        """
        super().__init__("evaluation")
        self.framework = evaluation_framework or EvaluationFramework()
        
    def validate_input(self, input_data: Any) -> bool:
        """
        Validate input data before processing.
        
        Args:
            input_data: Input data to validate
            
        Returns:
            bool: True if input is valid
        """
        # Check if input is a string (document content)
        if isinstance(input_data, str):
            return True
            
        # Check if input is a dictionary with document content
        if isinstance(input_data, dict) and "draft_text" in input_data:
            return True
            
        # Check if input is a core output type
        from core import PlanningOutput, WritingOutput, EnhancementOutput, StyleOutput
        if isinstance(input_data, (PlanningOutput, WritingOutput, EnhancementOutput, StyleOutput)):
            return True
            
        return False
        
    def process(self, input_data: Any, **kwargs) -> Dict[str, Any]:
        """
        Process input data and evaluate content.
        
        Args:
            input_data: Input data (document content or dictionary with draft_text)
            **kwargs: Additional parameters
            
        Returns:
            dict: Evaluation results
        """
        # Extract document content
        document_content = input_data
        original_query = None
        
        # Handle different input types
        from core import PlanningOutput, WritingOutput, EnhancementOutput, StyleOutput
        
        if isinstance(input_data, PlanningOutput):
            # Convert PlanningOutput to a text representation for evaluation
            outline_text = []
            outline_text.append(f"Research Plan for: {input_data.original_query}\n")
            outline_text.append("Outline Sections:")
            
            for section in input_data.outline:
                outline_text.append(f"- {section.title}")
                outline_text.append("  Content Goals:")
                for goal in section.content_goals:
                    outline_text.append(f"  * {goal}")
                outline_text.append("  Sources: " + ", ".join(section.source_refs))
                
            document_content = "\n".join(outline_text)
            original_query = input_data.original_query
        elif isinstance(input_data, WritingOutput):
            document_content = input_data.draft_text
            original_query = input_data.original_query
        elif isinstance(input_data, EnhancementOutput):
            document_content = input_data.improved_text
            original_query = input_data.original_query
        elif isinstance(input_data, StyleOutput):
            document_content = input_data.final_text
            original_query = input_data.original_query
        elif isinstance(input_data, dict):
            document_content = input_data.get("draft_text", "")
            original_query = input_data.get("original_query", "")
            
        # Get context from kwargs
        context = kwargs.get("context", {})
        
        # Determine if detailed results are requested
        detailed = kwargs.get("detailed", False)
        
        # Evaluate content
        evaluation_results = self.framework.evaluate_content(document_content, context, detailed)
        
        # Prepare output
        output = {
            "evaluation_results": evaluation_results,
            "overall_score": evaluation_results["overall_score"],
            "dimension_scores": evaluation_results["dimension_scores"],
            "improvement_suggestions": evaluation_results["improvement_suggestions"],
            "evaluation_summary": evaluation_results["evaluation_summary"]
        }
        
        # Add original query if provided
        if original_query:
            output["original_query"] = original_query
            
        return output
        
    def reflect(self, output_data: Dict[str, Any]) -> ReflectionOutput:
        """
        Perform self-reflection on the output.
        
        Args:
            output_data: Output data to reflect on
            
        Returns:
            ReflectionOutput: Reflection results
        """
        # Extract evaluation results
        evaluation_results = output_data.get("evaluation_results", {})
        overall_score = output_data.get("overall_score", 0)
        dimension_scores = output_data.get("dimension_scores", {})
        suggestions = output_data.get("improvement_suggestions", [])
        
        # Convert score to 0-10 scale for reflection
        score_out_of_ten = int(overall_score * 10)
        
        # Identify strengths
        strengths = []
        for dimension, score in dimension_scores.items():
            if score >= 0.8:
                strengths.append(f"Strong {dimension} ({score:.2f})")
                
        # Identify weaknesses
        weaknesses = []
        for dimension, score in dimension_scores.items():
            if score < 0.6:
                weaknesses.append(f"Weak {dimension} ({score:.2f})")
                
        # Identify issues
        issues = []
        for suggestion in suggestions[:5]:  # Top 5 suggestions
            issues.append({
                "type": suggestion.get("dimension", "unknown"),
                "severity": "high" if suggestion.get("importance", 0) >= 4 else "medium",
                "detail": suggestion.get("details", "")
            })
            
        # Generate suggested actions
        suggested_actions = []
        for suggestion in suggestions[:3]:  # Top 3 suggestions
            suggested_actions.append({
                "action": suggestion.get("suggestion", ""),
                "priority": "high" if suggestion.get("importance", 0) >= 4 else "medium"
            })
            
        # Determine if rerun is needed
        rerun = overall_score < 0.5
        
        return ReflectionOutput(
            score=score_out_of_ten,
            strengths=strengths[:3],  # Top 3 strengths
            weaknesses=weaknesses[:3],  # Top 3 weaknesses
            issues=issues,
            suggested_actions=suggested_actions,
            confidence=min(1.0, overall_score + 0.1),  # Slightly higher than score
            rerun=rerun
        )

# Register the module with enhanced registry
enhanced_registry.register(EvaluationModule())
