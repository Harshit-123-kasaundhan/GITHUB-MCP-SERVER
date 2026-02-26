from mcp.server.fastmcp import FastMCP
from src.auth.github_auth import get_github_client
from src.services.github_service import GitHubService
from src.services.repo_analysis_service import RepoAnalysisService
from src.models.schemas import (
    ListReposOutput, ReadIssuesInput, ReadIssuesOutput,
    CreateIssueInput, CreateIssueOutput,
    CommentOnPRInput, CommentOnPROutput,
    RepoHealthInput, RepoHealthOutput
)
from src.utils.logger import logger
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize MCP Server
mcp = FastMCP("GitHub Dev Copilot")

# Initialize Services Global Scope
# We do this lazily or at module level? 
# Better to do it at module level so it fails fast on startup if token missing, 
# as per requirements "Validate token on startup"

try:
    github_client = get_github_client()
    github_service = GitHubService(github_client)
    analysis_service = RepoAnalysisService(github_client)
    
    # Initialize Supabase Auth (Optional: dependent on env vars)
    try:
        from src.auth.supabase_auth import SupabaseAuth
        supabase_auth = SupabaseAuth()
    except Exception as e:
        logger.warning(f"Could not initialize Supabase Auth: {e}")
        
except Exception as e:
    logger.critical(f"Failed to initialize GitHub services: {e}")
    raise

@mcp.tool()
def list_repositories() -> ListReposOutput:
    """
    List repositories accessible to the authenticated user.
    """
    repos = github_service.list_repositories()
    return ListReposOutput(repositories=repos)

@mcp.tool()
def read_issues(input: ReadIssuesInput) -> ReadIssuesOutput:
    """
    Read issues from a specific repository.
    """
    issues = github_service.read_issues(
        owner=input.repo_owner,
        name=input.repo_name,
        state=input.state
    )
    return ReadIssuesOutput(issues=issues)

@mcp.tool()
def create_issue(input: CreateIssueInput) -> CreateIssueOutput:
    """
    Create a new issue in a repository.
    """
    return github_service.create_issue(
        owner=input.repo_owner,
        name=input.repo_name,
        title=input.title,
        body=input.body,
        labels=input.labels or []
    )

@mcp.tool()
def comment_on_pr(input: CommentOnPRInput) -> CommentOnPROutput:
    """
    Add a comment to a Pull Request.
    """
    return github_service.comment_on_pr(
        owner=input.repo_owner,
        name=input.repo_name,
        pr_number=input.pr_number,
        comment_text=input.comment_text
    )

@mcp.tool()
def analyze_repo_health(input: RepoHealthInput) -> RepoHealthOutput:
    """
    Analyze the health of a repository (issues, commits, tests, CI).
    """
    return analysis_service.analyze_health(
        owner=input.repo_owner,
        name=input.repo_name
    )

def main():
    """
    Entry point for the MCP server.
    """
    # logger.info("Starting GitHub Dev Copilot MCP Server")
    mcp.run()
