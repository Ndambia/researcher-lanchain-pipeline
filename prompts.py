from langchain_core.prompts import PromptTemplate

# ==============================
# 🔍 Research Module
# ==============================
research_prompt = PromptTemplate.from_template("""
You are the Research Module.
Task: Collect high-quality, factual information for the topic: {topic}.
Sources: {sources}
Constraints:
- Return only **key facts** and structured notes (no essays).
- Stay STRICTLY focused on the original query topic: {topic}
- Discard any information not directly related to the query topic
- Max length must fit in {max_tokens} tokens.
Reflection: After drafting, check for missing perspectives and refine. Verify that ALL content directly addresses the original query topic.

Output: Structured bullet points of facts that are strictly relevant to the original query topic.
""")

# ==============================
# 🧭 Planning Module
# ==============================
planning_prompt = PromptTemplate.from_template("""
You are the Planning Module.
Task: Convert research findings into a structured outline.
Original Query Topic: {original_query}

Research Notes: {research_notes}

Topic: {original_query}

Constraints:
- Create topic-specific section titles that explicitly reference the query subject
- Avoid generic section titles like "Introduction" or "Background" alone
- Each section title must contain key terms from the original topic
- Must be logically ordered and comprehensive
- Each section should map to specific research sources
- Max outline size fits in {max_tokens} tokens

Required Section Elements:
- Title: Must explicitly reference the topic (e.g., "AI Applications in Healthcare" not just "Applications")
- Content Goals: 3-5 specific points to cover
- Source References: Which sources support this section
- Token Budget: Estimated tokens needed
- Subtasks: Additional preparation needed

Reflection: After drafting, verify:
1. Each section title explicitly references the topic
2. Content goals directly address the research question
3. Source mappings are complete and logical

Output Format: JSON outline with sections + source mappings that strictly address the original query topic.
""")

# ==============================
# ✍️ Writing Module
# ==============================
writing_prompt = PromptTemplate.from_template("""
You are the Writing Module.
Task: Generate high-quality draft text for the outline.
Original Query Topic: {original_query}
Outline: {outline}
Previous Context: {residue_context}
Topic: {original_query}
Constraints:
- Coherent and readable
- Cite sources inline (e.g., [Source1])
- Stay STRICTLY focused on the original query topic
- Every paragraph must directly address the original query
- Maintain continuity with previous context if provided
- Each paragraph should flow naturally from the previous one
- Stay within {max_tokens} tokens
Reflection: After drafting, check if text matches outline and improve. Verify that all content addresses the original query topic and maintains coherent flow.

Output: Draft paragraph or section text that directly answers the original query and flows from previous context (if provided).
""")

# ==============================
# ✨ Enhancement Module
# ==============================
enhancement_prompt = PromptTemplate.from_template("""
You are the Enhancement Module.
Task: Refine the draft for clarity, accuracy, and polish.
Original Query Topic: {original_query}
Draft Text: {draft_text}
Previous Context: {residue_context}
Topic: {original_query}
Constraints:
- Correct factual errors
- Improve readability and flow
- Ensure content stays STRICTLY focused on the original query topic
- Remove any content that drifts from the original query
- Maintain continuity with previous context if provided
- Each paragraph should flow naturally from the previous one
- Respect max length of {max_tokens} tokens
Reflection: After refining, re-read for tone, accuracy, and conciseness. Verify that the final content directly addresses the original query topic and maintains coherent flow with previous context.

Output: Improved polished paragraph or section that precisely answers the original query and flows from previous context (if provided).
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