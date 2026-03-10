from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


# -------------------------
# FILE STRUCTURE
# -------------------------

class File(BaseModel):
    path: str = Field(description="Path to the file in the project")
    purpose: str = Field(description="Purpose of the file")


# -------------------------
# PROJECT PLAN
# -------------------------

class Plan(BaseModel):
    name: str = Field(description="Name of the application")
    description: str = Field(description="Short description of the application")
    techstack: str = Field(description="Technologies used in the project")
    features: List[str] = Field(description="List of application features")
    files: List[File] = Field(description="Files that should exist in the project")


# -------------------------
# IMPLEMENTATION TASKS
# -------------------------

class ImplementationTask(BaseModel):
    filepath: str = Field(description="File to modify")
    task_description: str = Field(description="Detailed coding task")


class TaskPlan(BaseModel):
    implementation_steps: List[ImplementationTask] = Field(
        description="Ordered list of coding tasks"
    )

    # allows extra fields from LLM
    model_config = ConfigDict(extra="allow")


# -------------------------
# REVIEW SYSTEM
# -------------------------

class ReviewIssue(BaseModel):
    filepath: str = Field(description="File containing the issue")
    issue: str = Field(description="Description of the problem")
    fix_instruction: str = Field(description="Instruction describing how to fix it")


class ReviewReport(BaseModel):
    issues: List[ReviewIssue] = Field(
        description="List of detected issues in the project"
    )


# -------------------------
# CODER STATE
# -------------------------

class CoderState(BaseModel):
    task_plan: TaskPlan = Field(description="Implementation plan")
    current_step_idx: int = Field(
        default=0,
        description="Current step being executed"
    )
    current_file_content: Optional[str] = Field(
        default=None,
        description="Content of file currently being edited"
    )


# -------------------------
# GRAPH STATE (LangGraph)
# -------------------------

class GraphState(BaseModel):
    user_prompt: Optional[str] = None
    plan: Optional[Plan] = None
    task_plan: Optional[TaskPlan] = None
    coder_state: Optional[CoderState] = None
    review_report: Optional[ReviewReport] = None
    status: Optional[str] = None