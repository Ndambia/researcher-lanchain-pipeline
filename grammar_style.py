from typing import List, Dict, Any, Optional
from langchain_core.prompts import PromptTemplate
from core import Module, EnhancementOutput, StyleOutput, ReflectionOutput, estimate_tokens, truncate_text
from config import config_manager
import json
import os
import re

# Define style rule templates
STYLE_TEMPLATES = {
    "academic": {
        "paragraph_structure": {
            "intro": {
                "required": True,
                "elements": ["topic_introduction", "thesis_statement", "outline"],
                "length_range": (1, 3)
            },
            "body": {
                "required": True,
                "elements": ["topic_sentence", "evidence", "analysis", "transition"],
                "length_range": (3, 10)
            },
            "conclusion": {
                "required": True,
                "elements": ["summary", "implications", "future_directions"],
                "length_range": (1, 2)
            }
        },
        "grammar_rules": {
            "formal_language": True,
            "avoid_contractions": True,
            "avoid_first_person": True,
            "oxford_comma": True,
            "passive_voice_allowed": True
        },
        "sentence_structure": {
            "max_length": 35,  # words
            "complexity_level": "high",
            "topic_sentences_required": True
        }
    },
    "business": {
        "paragraph_structure": {
            "intro": {
                "required": True,
                "elements": ["executive_summary", "key_points"],
                "length_range": (1, 2)
            },
            "body": {
                "required": True,
                "elements": ["data_point", "implication", "action_item"],
                "length_range": (3, 8)
            },
            "conclusion": {
                "required": True,
                "elements": ["recommendation", "next_steps"],
                "length_range": (1, 2)
            }
        },
        "grammar_rules": {
            "formal_language": True,
            "avoid_contractions": True,
            "avoid_first_person": False,
            "oxford_comma": True,
            "passive_voice_allowed": False
        },
        "sentence_structure": {
            "max_length": 25,  # words
            "complexity_level": "medium",
            "topic_sentences_required": True
        }
    },
    "technical": {
        "paragraph_structure": {
            "intro": {
                "required": True,
                "elements": ["problem_statement", "approach_summary"],
                "length_range": (1, 2)
            },
            "body": {
                "required": True,
                "elements": ["technical_detail", "implementation", "consideration"],
                "length_range": (3, 8)
            },
            "conclusion": {
                "required": True,
                "elements": ["outcome", "limitations", "future_work"],
                "length_range": (1, 2)
            }
        },
        "grammar_rules": {
            "formal_language": True,
            "avoid_contractions": True,
            "avoid_first_person": True,
            "oxford_comma": True,
            "passive_voice_allowed": True
        },
        "sentence_structure": {
            "max_length": 30,  # words
            "complexity_level": "high",
            "topic_sentences_required": True
        }
    }
}

# Grammar and style prompt template
grammar_style_prompt = PromptTemplate(
    input_variables=["input_text", "style_template", "max_tokens"],
    template="""
You are an expert editor specializing in grammar correction, style improvement, and paragraph structure. 
Your task is to improve the following text according to the {style_template} style guide while maintaining the original meaning and topic.

Apply these specific improvements:
1. Fix any grammar, spelling, or punctuation errors
2. Ensure proper paragraph structure (introduction, body, conclusion)
3. Apply the style rules for {style_template} formatting
4. Maintain consistent tone and voice throughout
5. Ensure clear transitions between paragraphs and sections
6. Keep the focus on the original topic

Original Text:
{input_text}

Provide the improved text with proper grammar, style, and paragraph structure.
The output should be limited to {max_tokens} tokens.
"""
)

class GrammarStyleModule(Module):
    """Module for grammar checking, style enforcement, and paragraph structure."""
    
    def __init__(self):
        super().__init__("grammar_style")
        self.prompt = grammar_style_prompt
        self.style_templates = STYLE_TEMPLATES
        self.default_style = "academic"
        
    def load_style_rules(self, style_name: str = None) -> Dict[str, Any]:
        """Load style rules from templates or custom file."""
        if style_name is None:
            style_name = self.default_style
            
        if style_name in self.style_templates:
            return self.style_templates[style_name]
        
        # Check for custom style file
        custom_style_path = f"styles/{style_name}.json"
        if os.path.exists(custom_style_path):
            try:
                with open(custom_style_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading custom style: {e}")
                
        # Fallback to default style
        print(f"Style '{style_name}' not found, using default '{self.default_style}'")
        return self.style_templates[self.default_style]
        
    def validate_input(self, input_data: EnhancementOutput) -> bool:
        """Validate that input contains improved text and original query."""
        if not isinstance(input_data, EnhancementOutput):
            return False
            
        # Check for basic enhancement data
        has_data = bool(input_data.improved_text)
        
        # Check that original_query is present and not empty
        has_query = hasattr(input_data, 'original_query') and input_data.original_query and len(input_data.original_query.strip()) > 0
        
        if not has_query:
            print("GrammarStyleModule: ERROR - Missing original query in enhancement output")
            
        return has_data and has_query
    
    def check_paragraph_structure(self, text: str, style_rules: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze and validate paragraph structure based on style rules."""
        paragraph_structure = style_rules.get("paragraph_structure", {})
        
        # Split text into paragraphs
        paragraphs = [p for p in text.split('\n\n') if p.strip()]
        
        # Count paragraphs
        total_paragraphs = len(paragraphs)
        
        # Basic structure analysis
        structure_analysis = {
            "total_paragraphs": total_paragraphs,
            "has_intro": total_paragraphs > 0,
            "has_body": total_paragraphs > 2,
            "has_conclusion": total_paragraphs > 2,
            "avg_paragraph_length": sum(len(p.split()) for p in paragraphs) / total_paragraphs if total_paragraphs else 0,
            "structure_issues": []
        }
        
        # Check for expected paragraph structure
        intro_range = paragraph_structure.get("intro", {}).get("length_range", (1, 3))
        body_range = paragraph_structure.get("body", {}).get("length_range", (3, 10))
        conclusion_range = paragraph_structure.get("conclusion", {}).get("length_range", (1, 2))
        
        # Expected paragraph count
        min_expected = intro_range[0] + body_range[0] + conclusion_range[0]
        max_expected = intro_range[1] + body_range[1] + conclusion_range[1]
        
        # Check if we have enough paragraphs
        if total_paragraphs < min_expected:
            structure_analysis["structure_issues"].append(
                f"Insufficient paragraphs: has {total_paragraphs}, expected at least {min_expected}"
            )
        
        return structure_analysis
    
    def check_grammar(self, text: str, style_rules: Dict[str, Any]) -> List[Dict[str, str]]:
        """Analyze text for common grammar issues based on style rules."""
        grammar_rules = style_rules.get("grammar_rules", {})
        grammar_issues = []
        
        # Check for contractions if they should be avoided
        if grammar_rules.get("avoid_contractions", False):
            contractions = re.findall(r"\b(can't|won't|don't|isn't|aren't|haven't|hasn't|wouldn't|shouldn't|couldn't)\b", text, re.IGNORECASE)
            if contractions:
                grammar_issues.append({
                    "type": "contraction",
                    "instances": contractions,
                    "suggestion": "Avoid contractions in formal writing"
                })
        
        # Check for first person if it should be avoided
        if grammar_rules.get("avoid_first_person", False):
            first_person = re.findall(r"\b(I|we|our|us|my)\b", text, re.IGNORECASE)
            if first_person:
                grammar_issues.append({
                    "type": "first_person",
                    "instances": first_person,
                    "suggestion": "Avoid first person in this style; use third person or passive voice"
                })
        
        # Check for passive voice if it should be avoided
        if not grammar_rules.get("passive_voice_allowed", True):
            # Simple passive voice detection (not comprehensive)
            passive_voice = re.findall(r"\b(is|are|was|were|be|been|being)\s+(\w+ed|built|done|made|said|known|seen)\b", text)
            if passive_voice:
                grammar_issues.append({
                    "type": "passive_voice",
                    "instances": [" ".join(pv) for pv in passive_voice],
                    "suggestion": "Use active voice for clearer, more direct communication"
                })
        
        return grammar_issues
    
    def enforce_style(self, text: str, style_rules: Dict[str, Any]) -> Dict[str, Any]:
        """Apply comprehensive style enforcement based on the specified style rules."""
        results = {
            "paragraph_structure": self.check_paragraph_structure(text, style_rules),
            "grammar_issues": self.check_grammar(text, style_rules),
            "style_applied": style_rules.get("name", self.default_style)
        }
        
        return results
    
    def process(self, enhancement: EnhancementOutput, style: str = None, max_output_tokens: int = None, **kwargs) -> StyleOutput:
        """Apply grammar checking, style enforcement, and paragraph structure rules."""
        if max_output_tokens is None:
            max_output_tokens = config_manager.config.max_output_tokens
        
        # Get style to apply (from kwargs or default)
        style_name = style or kwargs.get("style", self.default_style)
        print(f"GrammarStyleModule: Applying {style_name} style rules")
        
        # Load the appropriate style rules
        style_rules = self.load_style_rules(style_name)
        
        # Log the original query for topic tracking
        print(f"GrammarStyleModule: Processing content for topic: '{enhancement.original_query}'")
        
        llm = config_manager.get_llm()
        
        # Prepare input for the grammar/style prompt
        full_input_text = enhancement.improved_text
        
        # Estimate available input tokens for the prompt
        prompt_overhead = estimate_tokens(
            self.prompt.template.format(
                input_text="", 
                style_template=style_name,
                max_tokens=max_output_tokens
            )
        )
        
        available_input_tokens = config_manager.config.max_context_tokens - max_output_tokens - prompt_overhead
        
        # Truncate input if it exceeds available input tokens
        truncated_input = truncate_text(full_input_text, available_input_tokens)
        
        # Apply grammar and style improvements using the LLM
        prompt_text = self.prompt.format(
            input_text=truncated_input,
            style_template=style_name,
            max_tokens=max_output_tokens
        )
        
        # For Ollama, don't pass max_tokens parameter
        if config_manager.config.provider == "ollama":
            response = llm.invoke(prompt_text)
        else:
            response = llm.invoke(prompt_text, max_tokens=max_output_tokens)
            
        final_text = response.content  # Extract content from AIMessage object
        
        # Analyze final text for style adherence
        style_enforcement = self.enforce_style(final_text, style_rules)
        
        # Create a log of grammar and style changes
        style_log = [
            {
                "type": "style_application",
                "style": style_name,
                "description": f"Applied {style_name} style rules to content"
            }
        ]
        
        # Add grammar fix logs
        grammar_fixes = []
        for issue in style_enforcement["grammar_issues"]:
            for instance in issue["instances"]:
                grammar_fixes.append({
                    "type": issue["type"],
                    "original": instance,
                    "suggestion": issue["suggestion"]
                })
        
        # Import the title page generator to ensure we add a title page
        from title_page_generator import TitlePageGenerator
        
        # Check if the document already has a title page
        has_title_page = False
        if "<div align=\"center\">" in final_text[:500] and ("# " in final_text[:500] or "**Author" in final_text[:500]):
            has_title_page = True
            print("GrammarStyleModule: Title page already detected in document")
        
        # If no title page is found, generate and add one
        if not has_title_page:
            print("GrammarStyleModule: No title page found, adding one")
            title_page_generator = TitlePageGenerator()
            
            # Generate title page with document title and generic metadata
            title_page = title_page_generator.generate_title_page(
                title=enhancement.original_query,
                authors=["Author"],  # This could be customized
                date=None,  # Current date will be used
                institution="Institution Name"  # This could be customized
            )
            
            # Prepend title page to the final text
            final_text = title_page + "\n\n" + final_text
            
            # Add to style log
            style_log.append({
                "type": "title_page_addition",
                "description": "Added title page to document"
            })
        
        return StyleOutput(
            final_text=final_text,
            style_log=style_log,
            paragraph_structure=style_enforcement["paragraph_structure"],
            grammar_fixes=grammar_fixes,
            original_query=enhancement.original_query
        )
    
    def reflect(self, output_data: StyleOutput) -> ReflectionOutput:
        """Reflect on the grammar and style results."""
        # Analyze style application success
        structure_issues = output_data.paragraph_structure.get("structure_issues", [])
        total_grammar_fixes = len(output_data.grammar_fixes)
        
        # Calculate a style score based on issues found
        base_score = 10
        structure_penalty = len(structure_issues) * 2
        grammar_penalty = min(total_grammar_fixes, 4)
        style_score = max(1, base_score - structure_penalty - grammar_penalty)
        
        # Create issues list for reflection
        issues = []
        
        # Add paragraph structure issues
        if structure_issues:
            issues.append({
                "type": "paragraph_structure",
                "detail": "; ".join(structure_issues),
                "impact": "Content organization may not meet style requirements",
                "line_ref": "final_text"
            })
        
        # Add grammar issues (if significant)
        if total_grammar_fixes > 3:
            issues.append({
                "type": "grammar_consistency",
                "detail": f"Multiple grammar issues ({total_grammar_fixes}) detected and fixed",
                "impact": "May affect readability and professional appearance",
                "line_ref": "final_text"
            })
        
        # Check topic alignment in final text
        final_text_lower = output_data.final_text.lower()
        query_terms = set(term.lower() for term in output_data.original_query.split() if len(term) > 3)
        
        # Check how many key terms from the query appear in the final text
        matching_terms = [term for term in query_terms if term in final_text_lower]
        topic_alignment_score = len(matching_terms) / len(query_terms) if query_terms else 0
        
        # Add topic drift issues if detected
        topic_drift_issues = []
        if topic_alignment_score < 0.7:
            topic_drift_issues = [{
                "type": "topic_drift",
                "detail": f"Final content has drifted from original query: '{output_data.original_query}'",
                "impact": "Content fails to address user's information need",
                "line_ref": "final_text"
            }]
        
        suggested_actions = []
        
        # Suggest actions based on issues
        if structure_issues:
            suggested_actions.append({
                "module": "grammar_style",
                "action": "Revise paragraph structure to match style requirements",
                "priority": "medium"
            })
        
        if total_grammar_fixes > 3:
            suggested_actions.append({
                "module": "grammar_style",
                "action": "Review for consistent grammar and style application",
                "priority": "medium"
            })
        
        if topic_drift_issues:
            suggested_actions.append({
                "module": "grammar_style", 
                "action": f"Revise content to maintain focus on original topic: '{output_data.original_query}'",
                "priority": "high"
            })
        
        return ReflectionOutput(
            score=style_score,
            strengths=[
                "Applied consistent style formatting",
                "Maintained professional tone",
                "Improved paragraph structure"
            ],
            weaknesses=[
                "Some grammar improvements may alter original meaning",
                "Style enforcement may make text more rigid"
            ] + ([f"Potential topic drift from: '{output_data.original_query}'"] if topic_drift_issues else []),
            issues=issues + topic_drift_issues,
            suggested_actions=suggested_actions,
            confidence=0.85,
            rerun=style_score < 6
        )

# Register module instance with enhanced registry
from enhanced_core import enhanced_registry
enhanced_registry.register(GrammarStyleModule())