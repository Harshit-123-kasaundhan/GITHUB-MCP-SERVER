from typing import List, Optional, Literal
from github import Github, Repository, Issue, PullRequest
from src.utils.logger import logger
from src.utils.rate_limiter import rate_limit_retry, rate_limit_retry
from src.models.schemas import RepoInfo, IssueInfo, CreateIssueOutput, CommentOnPROutput

class GitHubService:
    def __init__(self, github_client: Github):
        self.g = github_client

    def _get_repo(self, owner: str, name: str) -> Repository.Repository:
        full_name = f"{owner}/{name}"
        logger.debug(f"Fetching repository: {full_name}")
        return self.g.get_repo(full_name)

    @rate_limit_retry()
    def list_repositories(self) -> List[RepoInfo]:
        logger.info("Listing repositories for authenticated user")
        repos = self.g.get_user().get_repos()
        # Limiting to a reasonable number to avoid huge payloads if user has thousands, 
        # but spec doesn't say limit. We'll list normally.
        results = []
        for repo in repos:
            results.append(RepoInfo(
                repo_name=repo.name,
                owner=repo.owner.login,
                is_private=repo.private,
                default_branch=repo.default_branch,
                language=repo.language,
                stars=repo.stargazers_count
            ))
        return results

    @rate_limit_retry()
    def read_issues(self, owner: str, name: str, state: Literal["open", "closed", "all"] = "open") -> List[IssueInfo]:
        logger.info(f"Reading issues for {owner}/{name} (state={state})")
        repo = self._get_repo(owner, name)
        # PyGithub expects 'open', 'closed', 'all' which matches our Literal
        gh_issues = repo.get_issues(state=state)
        
        results = []
        # Limiting to 50 recent issues to avoid overwhelming context, as a best practice
        for issue in gh_issues[:50]: 
            results.append(IssueInfo(
                issue_id=issue.id,
                issue_number=issue.number,
                title=issue.title,
                state=issue.state,
                labels=[l.name for l in issue.labels],
                created_at=issue.created_at.isoformat(),
                author=issue.user.login
            ))
        return results

    @rate_limit_retry()
    def create_issue(self, owner: str, name: str, title: str, body: str, labels: List[str] = []) -> CreateIssueOutput:
        logger.info(f"Creating issue in {owner}/{name}: {title}")
        repo = self._get_repo(owner, name)
        # Validate/Fetch labels? PyGithub create_issue accepts strings for labels if they exist.
        issue = repo.create_issue(title=title, body=body, labels=labels)
        return CreateIssueOutput(
            issue_url=issue.html_url,
            issue_number=issue.number,
            status=issue.state
        )

    @rate_limit_retry()
    def comment_on_pr(self, owner: str, name: str, pr_number: int, comment_text: str) -> CommentOnPROutput:
        logger.info(f"Commenting on PR #{pr_number} in {owner}/{name}")
        repo = self._get_repo(owner, name)
        pr = repo.get_pull(pr_number)
        comment = pr.create_issue_comment(comment_text)
        return CommentOnPROutput(
            comment_id=comment.id,
            comment_url=comment.html_url
        )
