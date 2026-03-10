from dotenv import load_dotenv
from langchain_core.globals import set_verbose, set_debug
from langchain_groq.chat_models import ChatGroq
from langgraph.graph import StateGraph
from langgraph.constants import END

from agent.prompts import *
from agent.states import *
from agent.tools import *

load_dotenv()

set_debug(True)
set_verbose(True)

llm = ChatGroq(model="openai/gpt-oss-120b")


# -------------------------
# PLANNER
# -------------------------
def planner_agent(state: GraphState):

    user_prompt = state.user_prompt

    plan = llm.with_structured_output(Plan).invoke(
        planner_prompt(user_prompt)
    )

    return {"plan": plan}


# -------------------------
# ARCHITECT
# -------------------------
def architect_agent(state: GraphState):

    plan = state.plan

    task_plan = llm.with_structured_output(TaskPlan).invoke(
        architect_prompt(plan.model_dump_json())
    )

    return {"task_plan": task_plan}


# -------------------------
# CODER
# -------------------------
def coder_agent(state: GraphState):

    coder_state = state.coder_state

    if coder_state is None:
        coder_state = CoderState(task_plan=state.task_plan)

    steps = coder_state.task_plan.implementation_steps

    if coder_state.current_step_idx >= len(steps):
        return {"coder_state": coder_state, "status": "DONE"}

    step = steps[coder_state.current_step_idx]

    existing_content = read_file.invoke({
        "path": step.filepath
    })

    prompt = f"""
Task:
{step.task_description}

File:
{step.filepath}

Existing content:
{existing_content}

Write the FULL file.
"""

    response = llm.invoke([
        {"role": "system", "content": coder_system_prompt()},
        {"role": "user", "content": prompt}
    ])

    write_file.invoke({
        "path": step.filepath,
        "content": response.content
    })

    coder_state.current_step_idx += 1

    return {"coder_state": coder_state}


# -------------------------
# REVIEWER
# -------------------------
def reviewer_agent(state: GraphState):

    files = list_files.invoke({"directory": "."})

    project_dump = ""

    for f in files.split("\n"):
        content = read_file.invoke({"path": f})
        project_dump += f"\nFILE:{f}\n{content}\n"

    report = llm.with_structured_output(ReviewReport).invoke(
        reviewer_prompt(project_dump)
    )

    return {"review_report": report}


# -------------------------
# FIXER
# -------------------------
def fixer_agent(state: GraphState):

    report = state.review_report

    for issue in report.issues:

        content = read_file.invoke({
            "path": issue.filepath
        })

        fixed = llm.invoke([
            {"role": "system", "content": "You fix code."},
            {"role": "user", "content": fixer_prompt(issue.fix_instruction, content)}
        ])

        write_file.invoke({
            "path": issue.filepath,
            "content": fixed.content
        })

    return {"status": "DONE"}


# -------------------------
# GRAPH
# -------------------------

graph = StateGraph(GraphState)

graph.add_node("planner", planner_agent)
graph.add_node("architect", architect_agent)
graph.add_node("coder", coder_agent)
graph.add_node("reviewer", reviewer_agent)
graph.add_node("fixer", fixer_agent)

graph.add_edge("planner", "architect")
graph.add_edge("architect", "coder")

graph.add_conditional_edges(
    "coder",
    lambda s: "reviewer" if s.status == "DONE" else "coder",
    {
        "coder": "coder",
        "reviewer": "reviewer"
    }
)

graph.add_edge("reviewer", "fixer")
graph.add_edge("fixer", END)

graph.set_entry_point("planner")

agent = graph.compile()


# -------------------------
# RUN
# -------------------------

if __name__ == "__main__":

    result = agent.invoke(
        {
            "user_prompt": "Build a calculator app using HTML, CSS and JavaScript only"
        },
        {"recursion_limit": 100}
    )

    print("\nFINAL STATE\n")
    print(result)
    print("\nFINAL STATE\n")