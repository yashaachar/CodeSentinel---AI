import os
import json
from groq import Groq

API_KEY = os.environ.get("GROQ_API_KEY")
client = Groq(api_key=API_KEY)

SYSTEM_PROMPT = """You are an expert code reviewer. Analyze the given code and return ONLY a JSON array of issues. No explanation, no markdown, no backticks - just raw JSON array.

Each issue must have exactly these fields:
- "line": integer (line number where issue occurs, or 0 if general)
- "severity": string — one of "critical", "warning", "info"
- "title": string (short issue name, max 8 words)
- "description": string (clear explanation of the problem)
- "fix": string (concrete fix suggestion)

Severity guide:
- critical: bugs, crashes, memory leaks, security vulnerabilities, undefined behavior
- warning: bad practices, performance issues, logic errors, unclear code
- info: style suggestions, naming improvements, refactoring hints

If no issues found, return: []
Start your response with [ and end with ]"""


def review_code(code: str, language: str, filepath: str) -> list:
    if not API_KEY:
        return [{"line": 0, "severity": "critical", "title": "API key missing",
                 "description": "GROQ_API_KEY not set.",
                 "fix": "Run: $env:GROQ_API_KEY='your_key_here'"}]

    prompt = f"Review this {language} code and return JSON array of issues:\n\n{code}"

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=4000
        )

        raw = response.choices[0].message.content.strip()
        if not raw:
            return [{"line": 0, "severity": "info", "title": "Empty response",
                     "description": "Model returned no content (possibly ran out of tokens on reasoning).",
                     "fix": "Try increasing max_tokens or reviewing a smaller file."}]

        # Aggressively clean markdown
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]

        # Try every '[' in the text until one decodes into a real issues list
        decoder = json.JSONDecoder()
        issues = []
        idx = 0
        while True:
            start = raw.find("[", idx)
            if start == -1:
                break
            try:
                candidate, _ = decoder.raw_decode(raw[start:])
                if isinstance(candidate, list) and all(isinstance(i, dict) for i in candidate):
                    issues = candidate
                    break
            except json.JSONDecodeError:
                pass
            idx = start + 1

        return issues

    except json.JSONDecodeError as e:
        return [{"line": 0, "severity": "info", "title": "Parse error",
                 "description": f"JSON parse failed: {str(e)}",
                 "fix": "Try running again."}]
    except Exception as e:
        return [{"line": 0, "severity": "critical", "title": "Error",
                 "description": str(e),
                 "fix": "Check your API key and internet connection."}]