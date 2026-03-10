def planner_prompt(user_prompt: str) -> str:
    return f"""
You are the PLANNER agent.

Convert the user request into a complete engineering project plan.

User request:
{user_prompt}
"""


def architect_prompt(plan: str) -> str:
    return f"""
You are the ARCHITECT agent.

Break the project plan into implementation tasks.

Rules:
- Each task modifies one file
- Tasks must be dependency ordered
- Tasks must specify functions, components and integration details

Project Plan:
{plan}
"""


def coder_system_prompt() -> str:
    return """
You are the CODER agent.

Implement the requested file.

Rules:
- Always output the FULL file
- Ensure compatibility with other files
"""


def reviewer_prompt(project_files: str) -> str:
    return f"""
You are the REVIEWER agent.

Inspect the project and detect problems.

Look for:
- mismatched HTML/CSS/JS selectors
- missing imports
- unused variables
- inconsistent file structure
- logical bugs

Return issues and instructions to fix them.

Project files:
{project_files}
"""


def fixer_prompt(issue: str, file_content: str) -> str:
    return f"""
You are the FIXER agent.

Fix the issue described below by rewriting the full file.

Issue:
{issue}

Current file content:
{file_content}

Return ONLY the corrected file content.
"""