"""
CodeBuddy Agent Package

This package contains the core components of the AI coding agent:
- graph: LangGraph workflow definition
- prompts: Prompt templates for agents
- states: Pydantic data models
- tools: File system tools
"""

from agent.graph import run_agent, agent
from agent.states import Plan, TaskPlan, ImplementationTask, CoderState, File
from agent.tools import (
    write_file,
    read_file,
    list_files,
    get_current_directory,
    run_cmd,
    PROJECT_ROOT,
)

__all__ = [
    # Workflow
    "run_agent",
    "agent",
    # States
    "Plan",
    "TaskPlan",
    "ImplementationTask",
    "CoderState",
    "File",
    # Tools
    "write_file",
    "read_file",
    "list_files",
    "get_current_directory",
    "run_cmd",
    "PROJECT_ROOT",
]

