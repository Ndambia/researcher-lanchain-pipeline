from langchain.prompts import PromptTemplate

# ==============================
# 🔍 Research Module
# ==============================
research_prompt = PromptTemplate.from_template("""
You are the Research Module.
Task: Collect high-quality, factual information for the topic: {topic}.
Sources: {sources}
Constraints:
- Return only **key facts** and structured notes (no essays).
- Max length must fit in {max_tokens} tokens.
Reflection: After drafting, check for missing perspectives and refine.

Output: Structured bullet points of facts.
""")

# ==============================
# 🧭 Planning Module
# ==============================
planning_prompt = PromptTemplate.from_template("""
You are the Planning Module.
Task: Convert research findings into a structured outline.
Input research notes: {research_notes}
Constraints:
- Must be logically ordered
- Each section should map to a research source
- Max outline size fits in {max_tokens} tokens.
Reflection: After drafting, check if outline covers all key areas.

Output: JSON outline with sections + source mappings.
""")

# ==============================
# ✍️ Writing Module
# ==============================
writing_prompt = PromptTemplate.from_template("""
You are the Writing Module.
Task: Generate high-quality draft text for the outline.
Outline: {outline}
Constraints:
- Coherent and readable
- Cite sources inline (e.g., [Source1])
- Stay within {max_tokens} tokens
Reflection: After drafting, check if text matches outline and improve.

Output: Draft essay text.
""")

# ==============================
# ✨ Enhancement Module
# ==============================
enhancement_prompt = PromptTemplate.from_template("""
You are the Enhancement Module.
Task: Refine the draft for clarity, accuracy, and polish.
Draft: {draft_text}
Constraints:
- Correct factual errors
- Improve readability and flow
- Respect max length of {max_tokens} tokens
Reflection: After refining, re-read for tone, accuracy, and conciseness.

Output: Improved polished version.
""")

# ==============================
# 🪞 Reflection Module
# ==============================
reflection_prompt = PromptTemplate.from_template("""
You are the Reflection Module.
Task: Evaluate the output of previous modules.
Input: {module_output}
Constraints:
- Identify flaws, biases, or missing content
- Suggest actionable improvements
- Fit within {max_tokens} tokens
Reflection: Re-check your own evaluation for consistency.

Output: List of recommendations or confirmation of quality.
""")