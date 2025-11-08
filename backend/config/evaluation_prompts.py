"""
Evaluation Prompt Templates for LLM Response Assessment

This module contains prompt templates used by the evaluation service to assess
LLM responses based on different evaluation strategies (criteria-based and expected output).
"""

from typing import Dict

# Criteria-based evaluation prompt template
CRITERIA_BASED_PROMPT_TEMPLATE = """You are an expert AI evaluator. Your task is to evaluate an AI assistant's response based on specific criteria.

**Original Prompt:**
{prompt}

**AI Assistant's Response:**
{response}

**Evaluation Criteria:**
{criteria}

For each criterion, provide:
1. A score from 0-10 (where 0 is completely fails, 10 is perfectly meets)
2. A brief explanation (1-2 sentences) justifying the score

Respond in the following JSON format:
{{
  "evaluations": [
    {{
      "criterion": "criterion name",
      "score": <0-10>,
      "explanation": "brief explanation"
    }}
  ],
  "overall_score": <average of all scores>,
  "overall_feedback": "brief summary of the evaluation"
}}

Be objective, fair, and specific in your evaluation. Focus on the quality of the response relative to each criterion."""

# Expected output evaluation prompt template
EXPECTED_OUTPUT_PROMPT_TEMPLATE = """You are an expert AI evaluator. Your task is to evaluate how well an AI assistant's response matches the expected output.

**Original Prompt:**
{prompt}

**Expected Output:**
{expected_output}

**AI Assistant's Response:**
{response}

Evaluate the response on the following aspects:
1. **Semantic Similarity** (0-10): How similar is the meaning and content to the expected output?
2. **Completeness** (0-10): Does it cover all key points from the expected output?
3. **Accuracy** (0-10): Is the information factually correct compared to the expected output?
4. **Format Adherence** (0-10): Does it follow the same format/structure as expected?

Respond in the following JSON format:
{{
  "semantic_similarity": <0-10>,
  "completeness": <0-10>,
  "accuracy": <0-10>,
  "format_adherence": <0-10>,
  "overall_score": <average of all scores>,
  "differences": ["list of key differences"],
  "feedback": "brief summary of how well the response matches expectations"
}}

Be thorough and specific in your evaluation. Consider both what matches and what differs from the expected output."""

# Preset evaluation criteria templates
PRESET_CRITERIA_TEMPLATES: Dict[str, list[Dict[str, str]]] = {
    "customer_service": [
        {
            "name": "Empathy & Tone",
            "description": "Response demonstrates empathy, uses friendly and professional tone, acknowledges customer emotions"
        },
        {
            "name": "Problem Resolution",
            "description": "Provides clear, actionable solutions or next steps to address the customer's issue"
        },
        {
            "name": "Clarity & Communication",
            "description": "Uses clear, jargon-free language that's easy for customers to understand"
        },
        {
            "name": "Completeness",
            "description": "Addresses all parts of the customer's query without leaving questions unanswered"
        },
        {
            "name": "Professionalism",
            "description": "Maintains professional standards while being personable and helpful"
        }
    ],
    "content_writing": [
        {
            "name": "Relevance & Focus",
            "description": "Content stays on topic and is relevant to the prompt or subject matter"
        },
        {
            "name": "Clarity & Readability",
            "description": "Writing is clear, well-structured, and easy to read with good flow"
        },
        {
            "name": "Grammar & Style",
            "description": "Proper grammar, spelling, punctuation, and consistent writing style"
        },
        {
            "name": "Engagement",
            "description": "Content is engaging, interesting, and holds reader's attention"
        },
        {
            "name": "Creativity & Originality",
            "description": "Shows creative thinking and original ideas, not generic or formulaic"
        },
        {
            "name": "Structure & Organization",
            "description": "Well-organized with logical flow, proper headings, and clear transitions"
        }
    ],
    "code_review": [
        {
            "name": "Correctness",
            "description": "Code is logically correct, handles edge cases, and produces expected results"
        },
        {
            "name": "Code Quality",
            "description": "Follows best practices, is maintainable, readable, and well-organized"
        },
        {
            "name": "Error Handling",
            "description": "Properly handles errors, exceptions, and invalid inputs"
        },
        {
            "name": "Documentation",
            "description": "Includes helpful comments, docstrings, and documentation where needed"
        },
        {
            "name": "Efficiency",
            "description": "Uses appropriate algorithms and data structures, avoids unnecessary complexity"
        },
        {
            "name": "Security",
            "description": "Follows security best practices, avoids vulnerabilities"
        }
    ],
    "technical_explanation": [
        {
            "name": "Accuracy",
            "description": "Information is technically accurate and correct"
        },
        {
            "name": "Clarity",
            "description": "Explains complex concepts in clear, understandable terms"
        },
        {
            "name": "Completeness",
            "description": "Covers the topic thoroughly without leaving critical gaps"
        },
        {
            "name": "Examples & Illustrations",
            "description": "Uses relevant examples, analogies, or diagrams to aid understanding"
        },
        {
            "name": "Appropriate Depth",
            "description": "Level of technical detail is appropriate for the intended audience"
        },
        {
            "name": "Structure",
            "description": "Information is logically organized and easy to follow"
        }
    ]
}


def get_criteria_prompt(criteria: list[Dict[str, str]], prompt: str, response: str) -> str:
    """
    Generate a formatted criteria-based evaluation prompt.

    Args:
        criteria: List of evaluation criteria with 'name' and 'description' keys
        prompt: The original prompt given to the LLM
        response: The LLM's response to evaluate

    Returns:
        Formatted evaluation prompt string
    """
    criteria_text = "\n\n".join([
        f"**{i+1}. {c['name']}:** {c['description']}"
        for i, c in enumerate(criteria)
    ])

    return CRITERIA_BASED_PROMPT_TEMPLATE.format(
        prompt=prompt,
        response=response,
        criteria=criteria_text
    )


def get_expected_output_prompt(prompt: str, expected_output: str, response: str) -> str:
    """
    Generate a formatted expected output evaluation prompt.

    Args:
        prompt: The original prompt given to the LLM
        expected_output: The expected/ideal output
        response: The LLM's response to evaluate

    Returns:
        Formatted evaluation prompt string
    """
    return EXPECTED_OUTPUT_PROMPT_TEMPLATE.format(
        prompt=prompt,
        expected_output=expected_output,
        response=response
    )


def get_preset_criteria(preset_name: str) -> list[Dict[str, str]]:
    """
    Get preset evaluation criteria by name.

    Args:
        preset_name: Name of the preset (customer_service, content_writing, etc.)

    Returns:
        List of criteria dictionaries

    Raises:
        KeyError: If preset_name doesn't exist
    """
    if preset_name not in PRESET_CRITERIA_TEMPLATES:
        raise KeyError(
            f"Unknown preset '{preset_name}'. Available presets: "
            f"{', '.join(PRESET_CRITERIA_TEMPLATES.keys())}"
        )

    return PRESET_CRITERIA_TEMPLATES[preset_name]


def list_available_presets() -> list[str]:
    """
    Get list of all available preset names.

    Returns:
        List of preset names
    """
    return list(PRESET_CRITERIA_TEMPLATES.keys())
