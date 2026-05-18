from dotenv import load_dotenv
from langchain_core.globals import set_verbose, set_debug
from langgraph.prebuilt import create_react_agent
from langchain_core.output_parsers import PydanticOutputParser

load_dotenv()
set_verbose(True)
set_debug(True)

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph


from prompts import  *
from states import *
from agent.tools import init_project_root, write_file, read_file, get_current_directory, list_files, run_cmd
init_project_root()


llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    max_tokens=1200
)

def should_continue(state: dict):
    coder_state = state.get("coder_state")

    if coder_state is None:
        return "coder"

    if coder_state.current_step_idx < len(coder_state.task_plan.implementation_steps):
        return "coder"

    print("🎉 All coding steps completed")
    return "__end__"

def planner_agent(state:dict) -> dict:
  parser = PydanticOutputParser(pydantic_object=Plan)
  users_prompt = state["user_prompt"]

  prompt = planner_prompt(users_prompt) + f"""

  Return ONLY valid JSON.
  {parser.get_format_instructions()}
  """

  raw = llm.invoke(prompt)

  try:
      resp = parser.parse(raw.content)
  except Exception as e:
      print("Parsing error:", raw.content)
      raise e

  return {"plan": resp}

def architect_agent(state:dict) -> dict:
  plan:Plan = state["plan"]
  parser = PydanticOutputParser(pydantic_object=TaskPlan)

  raw = llm.invoke(architect_prompt(plan) + f"""
  Return ONLY valid JSON.
  {parser.get_format_instructions()}
  """)

  resp = parser.parse(raw.content)

  return {"task_plan": resp}


def coder_agent(state: dict) -> dict:
    """LangGraph tool-using coder agent with validation + debug."""

    coder_state: CoderState = state.get("coder_state")

    if coder_state is None:
        coder_state = CoderState(
            task_plan=state["task_plan"],
            current_step_idx=0
        )

    steps = coder_state.task_plan.implementation_steps

    # ✅ Exit condition
    if coder_state.current_step_idx >= len(steps):
        print("✅ All steps completed")
        return {"coder_state": coder_state}

    current_task = steps[coder_state.current_step_idx]

    print(f"\n🚀 Running Step {coder_state.current_step_idx + 1}/{len(steps)}")
    print(f"📄 File: {current_task.filepath}")
    print(f"📝 Task: {current_task.task_description[:100]}...")

    # ✅ Read existing file content
    existing_content = read_file.run(current_task.filepath)

    system_prompt = coder_system_prompt()

    user_prompt = f"""
You are implementing a coding task.

Task:
{current_task.task_description}

Target file:  

{current_task.filepath}

Existing content:
{existing_content}

IMPORTANT:
- Always write FULL updated file content
- Do NOT write partial code
- Use write_file(path, content) to save
"""

    coder_tools = [read_file, write_file, list_files, get_current_directory]
    react_agent = create_react_agent(llm, coder_tools)

    try:
        result = react_agent.invoke({
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        })

        print("🤖 Agent response:", result)

        # ✅ Verify file was actually written
        updated_content = read_file.run(current_task.filepath)

        if not updated_content.strip():
            print("❌ File write failed or empty. Retrying once...")

            retry_result = react_agent.invoke({
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt + "\n\nRetry: Ensure file is written properly."}
                ]
            })

            print("🔁 Retry result:", retry_result)

        else:
            print("✅ File written successfully")

        # ✅ Move to next step ONLY after execution
        coder_state.current_step_idx += 1

    except Exception as e:
        print("❌ Error in coder_agent:", str(e))
        # Do NOT increment step → retry same step next time

    return {"coder_state": coder_state}


graph =StateGraph(dict)
graph.add_node("planner", planner_agent)
graph.add_node("architect",architect_agent)
graph.add_node("coder",coder_agent)
graph.add_edge("planner","architect")
graph.add_edge("architect","coder")
graph.add_conditional_edges("coder", should_continue)

graph.set_entry_point("planner")
agent= graph.compile()
user_prompt = "Create a simple calculator using html, css , javascript"
result = agent.invoke({"user_prompt":user_prompt})
print(result)
