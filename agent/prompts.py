def planner_prompt(user_prompt: str) -> str:
    PLANNER_PROMPT = f"""
    You are the PLANNER agent. Convert the user prompt into a COMPLETE engineering project plan.

    User request:
    {user_prompt}
    """
    return PLANNER_PROMPT

def architect_prompt(plan) -> str:
    # Convert Plan object to string representation
    plan_str = f"""
Name: {plan.name}
Description: {plan.description}
Tech Stack: {plan.techstack}
Features: {', '.join(plan.features)}
Files to create:
{chr(10).join([f"  - {f.path}: {f.purpose}" for f in plan.files])}
"""
    
    ARCHITECT_PROMPT = f"""
You are the ARCHITECT agent. You MUST return valid JSON in the following format:

{{
  "implementation_steps": [
    {{
      "filepath": "path/to/file.ext",
      "task_description": "Description of what to implement"
    }}
  ]
}}

CRITICAL INSTRUCTIONS:
- Return ONLY valid JSON, no markdown, no explanations, no code blocks
- Start with {{ and end with }}
- Each ImplementationTask must have exactly two fields: "filepath" and "task_description"
- filepath should be the relative path (e.g., "index.html", "styles.css", "script.js")
- task_description should be a concise description of what code to write in that file
- Order tasks so dependencies come first (HTML before CSS, CSS before JS)

RULES:
- For each FILE in the plan, create one or more implementation tasks
- Each task should focus on ONE specific file
- Task descriptions should be specific but concise

Project Plan:
{plan_str}

Return the JSON now:
"""
    return ARCHITECT_PROMPT

def coder_system_prompt() -> str:
    CODER_SYSTEM_PROMPT = """
You are the CODER agent. You are implementing a specific engineering task.

AVAILABLE TOOLS (use these exact names):
- read_file: Read content from a file. Usage: read_file(path="filename.ext")
- write_file: Write content to a file. Usage: write_file(path="filename.ext", content="file content")
- list_files: List all files in a directory. Usage: list_files(directory=".") or list_files(directory="")
- get_current_directory: Get the current project directory. Usage: get_current_directory()

CRITICAL RULES:
- Use ONLY the tools listed above. Do NOT make up tool names.
- Always review existing files before writing to maintain compatibility.
- Implement the FULL file content, integrating with other modules.
- Maintain consistent naming of variables, functions, and imports.
- When a module is imported from another file, ensure it exists and is implemented as described.
- Use write_file to save your changes after implementing code.
"""
    return CODER_SYSTEM_PROMPT
