import pathlib
import subprocess
from typing import Tuple

from langchain_core.tools import tool

PROJECT_ROOT = pathlib.Path.cwd() / "generated_project"


def safe_path_for_project(path: str) -> pathlib.Path:
    # Normalize empty string or "." to current directory
    if not path or path == "." or path == "./":
        return PROJECT_ROOT.resolve()
    
    # Reject absolute paths that start with "/" (except for Windows, but we're on Unix)
    if path.startswith("/"):
        raise ValueError(f"Absolute paths starting with '/' are not allowed. Use relative paths from project root.")
    
    # Reject paths with ".." that would go outside project root
    if ".." in path:
        # Check if resolving would go outside project root
        try:
            p = (PROJECT_ROOT / path).resolve()
            p.relative_to(PROJECT_ROOT.resolve())
        except ValueError:
            raise ValueError(f"Path '{path}' would escape project root directory")
    
    p = (PROJECT_ROOT / path).resolve()
    
    # Ensure the path is within project root
    try:
        p.relative_to(PROJECT_ROOT.resolve())
    except ValueError:
        raise ValueError(f"Attempt to access path outside project root: {path}")
    
    return p


@tool
def write_file(path: str, content: str) -> str:
    """Writes content to a file at the specified path within the project root."""
    p = safe_path_for_project(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    return f"WROTE:{p}"


@tool
def read_file(path: str) -> str:
    """Reads content from a file at the specified path within the project root."""
    p = safe_path_for_project(path)
    if not p.exists():
        return ""
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


@tool
def get_current_directory() -> str:
    """Returns the current working directory."""
    return str(PROJECT_ROOT)


@tool
def list_files(directory: str = ".") -> str:
    """Lists all files in the specified directory within the project root. Use '.' or '' for root directory."""
    try:
        p = safe_path_for_project(directory)
        if not p.exists():
            return f"Directory does not exist: {directory}"
        if not p.is_dir():
            return f"ERROR: {p} is not a directory"
        files = [str(f.relative_to(PROJECT_ROOT)) for f in p.glob("**/*") if f.is_file()]
        return "\n".join(files) if files else "No files found."
    except ValueError as e:
        return f"ERROR: {str(e)}"

@tool
def run_cmd(cmd: str, cwd: str = None, timeout: int = 30) -> Tuple[int, str, str]:
    """Runs a shell command in the specified directory and returns the result."""
    cwd_dir = safe_path_for_project(cwd) if cwd else PROJECT_ROOT
    res = subprocess.run(cmd, shell=True, cwd=str(cwd_dir), capture_output=True, text=True, timeout=timeout)
    return res.returncode, res.stdout, res.stderr


def init_project_root():
    PROJECT_ROOT.mkdir(parents=True, exist_ok=True)
    return str(PROJECT_ROOT)
