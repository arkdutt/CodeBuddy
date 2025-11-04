from dotenv import load_dotenv
from langchain_core.globals import set_verbose, set_debug
from langchain_groq import ChatGroq
from langgraph.constants import END
from langgraph.graph import StateGraph
from langgraph.prebuilt import create_react_agent
from agent.prompts import *
from agent.states import *
from agent.tools import write_file, read_file, get_current_directory, list_files

_ = load_dotenv()
set_debug(True)
set_verbose(True)

llm = ChatGroq(model="openai/gpt-oss-120b")

def planner_agent(state: dict) -> dict:
    user_prompt = state["user_prompt"]
    resp = llm.with_structured_output(Plan).invoke(planner_prompt(user_prompt))
    return { "plan": resp }

def architect_agent(state: dict) -> dict:
    plan: Plan = state["plan"]
    
    # Try structured output first
    try:
        resp = llm.with_structured_output(TaskPlan).invoke(architect_prompt(plan))
        if resp is None:
            raise ValueError("Architect did not return a valid response")
        resp.plan = plan
        return {"task_plan": resp}
    except Exception as e:
        # Fallback: parse JSON from regular response or error message
        import json
        import re
        
        try:
            # Check if error message contains JSON
            error_str = str(e)
            json_str = None
            
            # Try to extract JSON from error message (Groq sometimes includes it in failed_generation)
            if '"implementation_steps"' in error_str:
                # Find JSON object in error string
                start = error_str.find('{"implementation_steps"')
                if start != -1:
                    # Find matching closing brace
                    brace_count = 0
                    for i in range(start, len(error_str)):
                        if error_str[i] == '{':
                            brace_count += 1
                        elif error_str[i] == '}':
                            brace_count -= 1
                            if brace_count == 0:
                                json_str = error_str[start:i+1]
                                break
            
            # If not found in error, try regular response
            if not json_str:
                response = llm.invoke(architect_prompt(plan))
                content = response.content if hasattr(response, 'content') else str(response)
                
                # Remove markdown code blocks if present
                content = re.sub(r'```json\s*', '', content)
                content = re.sub(r'```\s*', '', content)
                content = content.strip()
                
                # Try to find JSON object
                start = content.find('{"implementation_steps"')
                if start != -1:
                    # Find matching closing brace
                    brace_count = 0
                    for i in range(start, len(content)):
                        if content[i] == '{':
                            brace_count += 1
                        elif content[i] == '}':
                            brace_count -= 1
                            if brace_count == 0:
                                json_str = content[start:i+1]
                                break
                
                if not json_str:
                    json_str = content
            
            # Parse JSON
            data = json.loads(json_str)
            task_plan = TaskPlan(**data)
            task_plan.plan = plan
            return {"task_plan": task_plan}
        except Exception as parse_error:
            raise ValueError(f"Architect failed to return valid response. Original error: {str(e)}, Parse error: {str(parse_error)}")

def coder_agent(state: dict) -> dict:
    """LangGraph tool-using coder agent."""
    coder_state: CoderState = state.get("coder_state")
    if coder_state is None:
        coder_state = CoderState(task_plan=state["task_plan"], current_step_idx=0)

    steps = coder_state.task_plan.implementation_steps
    
    # Check if we're done - return early with explicit status
    if not steps or coder_state.current_step_idx >= len(steps):
        return {"coder_state": coder_state, "status": "DONE"}

    current_task = steps[coder_state.current_step_idx]
    existing_content = read_file.run(current_task.filepath)

    system_prompt = coder_system_prompt()
    user_prompt = (
        f"Task: {current_task.task_description}\n"
        f"File: {current_task.filepath}\n"
        f"Existing content:\n{existing_content}\n"
        "Use write_file(path, content) to save your changes."
    )

    coder_tools = [read_file, write_file, list_files, get_current_directory]
    react_agent = create_react_agent(llm, coder_tools)

    try:
        react_agent.invoke({"messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]})
    except Exception as e:
        error_msg = str(e)
        # If the error is about invalid tool calls, provide helpful feedback
        if "tool" in error_msg.lower() and ("not in request.tools" in error_msg or "tool call" in error_msg.lower()):
            # The model tried to use a non-existent tool
            # Re-invoke with clearer instructions
            error_prompt = (
                f"{user_prompt}\n\n"
                "ERROR: You tried to use a tool that doesn't exist. "
                "Available tools are: read_file, write_file, list_files, get_current_directory. "
                "Use only these exact tool names. Try again."
            )
            react_agent.invoke({"messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": error_prompt}]})
        else:
            # Re-raise other errors
            raise

    # Increment step index
    coder_state.current_step_idx += 1
    
    # Check if we're done after incrementing
    if coder_state.current_step_idx >= len(steps):
        return {"coder_state": coder_state, "status": "DONE"}
    
    # Return updated state with status
    return {"coder_state": coder_state, "status": "IN_PROGRESS"}



graph = StateGraph(dict)
graph.add_node("planner", planner_agent)
graph.add_node("architect", architect_agent)
graph.add_node("coder", coder_agent)
graph.add_edge("planner", "architect")
graph.add_edge("architect", "coder")
def should_continue(state: dict) -> str:
    """Determine if coding should continue."""
    coder_state = state.get("coder_state")
    if not coder_state:
        return "coder"  # Continue to start coding
    
    # Check if we're done
    status = state.get("status", "")
    if status == "DONE":
        return "end"
    
    steps = coder_state.task_plan.implementation_steps
    if not steps or coder_state.current_step_idx >= len(steps):
        return "end"
    
    return "coder"

graph.add_conditional_edges(
    "coder",
    should_continue,
    {"end": END, "coder": "coder"}
)
graph.set_entry_point("planner")

agent = graph.compile()

def run_agent(user_prompt: str) -> dict:
    """Execute the agent workflow with a user prompt."""
    return agent.invoke({"user_prompt": user_prompt})
