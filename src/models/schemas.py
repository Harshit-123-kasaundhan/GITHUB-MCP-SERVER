from pydantic import BaseModel
from typing import List, Optional, Any

# --- Repository Schemas ---
class RepoInfo(BaseModel):
    repo_name: str
    owner: str
    is_private: bool
    default_branch: str
    language: Optional[str]
    stars: int

class ListReposOutput(BaseModel):
    repositories: List[RepoInfo]

# --- Issue Schemas ---
class IssueInfo(BaseModel):
    issue_id: int
    issue_number: int
    title: str
    state: str
    labels: List[str]
    created_at: str
    author: str

class ReadIssuesInput(BaseModel):
    repo_owner: str
    repo_name: str
    state: str = "open"

class ReadIssuesOutput(BaseModel):
    issues: List[IssueInfo]

class CreateIssueInput(BaseModel):
    repo_owner: str
    repo_name: str
    title: str
    body: str
    labels: Optional[List[str]] = None

class CreateIssueOutput(BaseModel):
    issue_url: str
    issue_number: int
    status: str

# --- PR Schemas ---
class CommentOnPRInput(BaseModel):
    repo_owner: str
    repo_name: str
    pr_number: int
    comment_text: str

class CommentOnPROutput(BaseModel):
    comment_id: int
    comment_url: str

# --- Health Analysis Schemas ---
class RepoHealthInput(BaseModel):
    repo_owner: str
    repo_name: str

class RepoHealthOutput(BaseModel):
    health_score: float
    details: dict
