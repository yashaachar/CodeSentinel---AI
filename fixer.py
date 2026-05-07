import os
import json
from groq import Groq

API_KEY = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=API_KEY)

SYSTEM_PROMPT = """You are an expert code fixer. The user will give you buggy code.
You must return ONLY the fixed code — no explanation, no markdown, no backticks.
Fix all bugs including: memory leaks, division by zero, uninitialized variables, out of bounds access, security issues.
Return only the raw fixed code."""

def fix_code(code: str, language: str) -> str:
    prompt = f"Fix all bugs in this {language} code and return only the fixed code:\n\n{code}"

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=4000
        )
        raw = response.choices[0].message.content.strip()

        # Remove markdown if present
        if raw.startswith("```"):
            parts = raw.split("```")
            raw = parts[1] if len(parts) > 1 else raw
            lines = raw.split("\n")
            if lines[0].strip() in ["cpp", "python", "js", "java", "c", "typescript"]:
                raw = "\n".join(lines[1:])

        return raw.strip()

    except Exception as e:
        return f"// Error generating fix: {str(e)}\n\n{code}"
