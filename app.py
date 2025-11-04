"""
Streamlit web interface for the AI coding agent.

This module provides a user-friendly web interface where users can:
- Enter a project description
- Trigger the agent workflow
- View progress and results
- Browse generated files
"""

import os
import pathlib
import streamlit as st
from typing import Dict, Any
import zipfile
import io

from agent.graph import run_agent
from agent.states import Plan, TaskPlan

# Project root for generated files
PROJECT_ROOT = pathlib.Path.cwd() / "generated_project"

# Page configuration
st.set_page_config(
    page_title="CodeBuddy - AI Coding Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .status-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .status-success {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .status-error {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
    }
    .status-info {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
    }
</style>
""", unsafe_allow_html=True)


def display_plan(plan: Plan) -> None:
    """Display the project plan in a formatted way."""
    st.subheader("📋 Project Plan")
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Name:** {plan.name}")
        st.write(f"**Description:** {plan.description}")
        st.write(f"**Tech Stack:** {plan.techstack}")
    
    with col2:
        st.write("**Features:**")
        for feature in plan.features:
            st.write(f"- {feature}")
    
    st.write("**Files to Create:**")
    for file in plan.files:
        st.write(f"- `{file.path}`: {file.purpose}")


def display_task_plan(task_plan: TaskPlan) -> None:
    """Display the implementation task plan."""
    st.subheader("🏗️ Implementation Plan")
    st.write(f"**Total Steps:** {len(task_plan.implementation_steps)}")
    
    for idx, task in enumerate(task_plan.implementation_steps, 1):
        with st.expander(f"Step {idx}: {task.filepath}"):
            st.write(f"**File:** `{task.filepath}`")
            st.write(f"**Task:** {task.task_description}")


def create_zip_archive() -> bytes:
    """Create a ZIP archive of all generated files."""
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for file_path in PROJECT_ROOT.rglob("*"):
            if file_path.is_file():
                arcname = file_path.relative_to(PROJECT_ROOT)
                zip_file.write(file_path, arcname)
    zip_buffer.seek(0)
    return zip_buffer.getvalue()


def display_generated_files() -> None:
    """Display all generated files with their contents."""
    st.subheader("📁 Generated Files")
    
    if not PROJECT_ROOT.exists():
        st.info("No files generated yet.")
        return
    
    # Get all files recursively
    files = list(PROJECT_ROOT.rglob("*"))
    files = [f for f in files if f.is_file()]
    
    if not files:
        st.info("No files found in the project directory.")
        return
    
    # Download all files as ZIP button
    col1, col2 = st.columns([1, 4])
    with col1:
        try:
            zip_data = create_zip_archive()
            st.download_button(
                label="📦 Download All Files (ZIP)",
                data=zip_data,
                file_name="generated_project.zip",
                mime="application/zip",
                use_container_width=True,
                key="download_all_files"
            )
        except Exception as e:
            st.error(f"Error creating ZIP: {str(e)}")
    with col2:
        st.caption(f"Total files: {len(files)}")
    
    st.markdown("---")
    
    # Group files by directory
    files_by_dir: Dict[str, list] = {}
    for file in sorted(files):
        rel_path = file.relative_to(PROJECT_ROOT)
        dir_path = str(rel_path.parent) if rel_path.parent != pathlib.Path(".") else "root"
        if dir_path not in files_by_dir:
            files_by_dir[dir_path] = []
        files_by_dir[dir_path].append(rel_path)
    
    # Display files
    for directory, file_list in sorted(files_by_dir.items()):
        if directory != "root":
            st.write(f"**📂 {directory}/**")
        else:
            st.write("**📂 Root/**")
        
        for file_path in file_list:
            full_path = PROJECT_ROOT / file_path
            with st.expander(f"📄 {file_path}"):
                try:
                    content = full_path.read_text(encoding="utf-8")
                    st.code(content, language=detect_language(file_path))
                    
                    # Download button for individual file
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.caption(f"Size: {len(content)} bytes")
                    with col2:
                        st.download_button(
                            label="⬇️ Download",
                            data=content,
                            file_name=file_path.name,
                            mime="text/plain",
                            key=f"download_{file_path}",
                            use_container_width=True
                        )
                except Exception as e:
                    st.error(f"Error reading file: {str(e)}")


def detect_language(file_path: pathlib.Path) -> str:
    """Detect programming language from file extension."""
    ext = file_path.suffix.lower()
    lang_map = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".html": "html",
        ".css": "css",
        ".json": "json",
        ".md": "markdown",
        ".txt": "text",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".toml": "toml",
        ".sh": "bash",
        ".sql": "sql",
        ".xml": "xml",
    }
    return lang_map.get(ext, "text")


def main() -> None:
    """Main Streamlit application."""
    # Header
    st.markdown('<p class="main-header">🤖 CodeBuddy</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-Powered Coding Agent - Generate Complete Projects from Natural Language</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("ℹ️ About")
        st.write("""
        CodeBuddy uses a multi-agent workflow:
        1. **Planner**: Creates a structured project plan
        2. **Architect**: Breaks down the plan into tasks
        3. **Coder**: Implements each task using tools
        """)
    
    # Initialize session state
    if "result" not in st.session_state:
        st.session_state.result = None
    if "error" not in st.session_state:
        st.session_state.error = None
    if "is_running" not in st.session_state:
        st.session_state.is_running = False
    
    # Main content area
    tab1, tab2 = st.tabs(["🚀 Generate Project", "📂 Browse Files"])
    
    with tab1:
        st.header("Enter Your Project Description")
        
        # Example prompts
        example_prompts = [
            "Create a simple calculator website with HTML, CSS, and JavaScript",
            "Build a Python Flask web app with a todo list feature",
            "Make a React component for a weather dashboard",
        ]
        
        selected_example = st.selectbox(
            "Or choose an example:",
            ["None"] + example_prompts
        )
        
        # Text input for user prompt
        if selected_example != "None":
            user_prompt = st.text_area(
                "Project Description:",
                value=selected_example,
                height=150,
                help="Describe the project you want to generate"
            )
        else:
            user_prompt = st.text_area(
                "Project Description:",
                height=150,
                placeholder="e.g., Create a simple blog website with user authentication...",
                help="Describe the project you want to generate"
            )
        
        # Generate button
        col1, col2, col3 = st.columns([1, 1, 4])
        with col1:
            generate_button = st.button("🚀 Generate Project", type="primary", use_container_width=True)
        with col2:
            clear_button = st.button("🔄 Clear Results", use_container_width=True)
        
        if clear_button:
            st.session_state.result = None
            st.session_state.error = None
            st.rerun()
        
        # Execute agent
        if generate_button:
            if not user_prompt.strip():
                st.error("Please enter a project description.")
            else:
                st.session_state.is_running = True
                st.session_state.error = None
                st.session_state.result = None
                
                # Progress indicator
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                try:
                    status_text.info("🔄 Starting workflow...")
                    progress_bar.progress(10)
                    
                    # Run the agent
                    with st.spinner("AI agents are working on your project..."):
                        result = run_agent(user_prompt)
                        st.session_state.result = result
                    
                    progress_bar.progress(100)
                    status_text.success("✅ Project generation completed!")
                    st.balloons()
                    
                except Exception as e:
                    st.session_state.error = str(e)
                    status_text.error(f"❌ Error: {str(e)}")
                    progress_bar.empty()
                
                finally:
                    st.session_state.is_running = False
                    st.rerun()
        
        # Display results
        if st.session_state.error:
            st.markdown(
                f'<div class="status-box status-error"><strong>Error:</strong> {st.session_state.error}</div>',
                unsafe_allow_html=True
            )
        
        if st.session_state.result:
            result = st.session_state.result
            
            # Display plan
            if "plan" in result:
                st.markdown("---")
                display_plan(result["plan"])
            
            # Display task plan
            if "task_plan" in result:
                st.markdown("---")
                display_task_plan(result["task_plan"])
            
            # Display final status
            if "status" in result:
                status = result["status"]
                if status == "DONE":
                    st.markdown(
                        '<div class="status-box status-success"><strong>✅ Status:</strong> All tasks completed successfully!</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        f'<div class="status-box status-info"><strong>ℹ️ Status:</strong> {status}</div>',
                        unsafe_allow_html=True
                    )
            
            # Progress information
            if "coder_state" in result:
                coder_state = result["coder_state"]
                total_steps = len(coder_state.task_plan.implementation_steps)
                current_step = coder_state.current_step_idx
                st.info(f"**Progress:** {current_step}/{total_steps} steps completed")
    
    with tab2:
        display_generated_files()


if __name__ == "__main__":
    main()

