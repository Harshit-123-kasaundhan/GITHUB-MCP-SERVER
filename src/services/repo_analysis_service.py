from datetime import datetime, timedelta, timezone
from typing import List
from github import Repository
from src.utils.logger import logger
from src.utils.rate_limiter import rate_limit_retry
from src.models.schemas import RepoHealthOutput

class RepoAnalysisService:
    def __init__(self, github_client):
        self.g = github_client

    @rate_limit_retry()
    def analyze_health(self, owner: str, name: str) -> RepoHealthOutput:
        logger.info(f"Analyzing health for {owner}/{name}")
        repo = self.g.get_repo(f"{owner}/{name}")
        
        # 1. Open Issues
        open_issues_count = repo.open_issues_count
        
        # 2. Stale Issues (no update in 30 days)
        # We need to fetch issues and check updated_at. 
        # Optimization: Only check open issues.
        stale_threshold = datetime.now(timezone.utc) - timedelta(days=30)
        stale_issues_count = 0
        
        # Fetch up to 100 open issues to check for staleness (avoiding fetching ALL for huge repos)
        # Using a relaxed loop
        issues_check = repo.get_issues(state='open')
        count = 0 
        for issue in issues_check:
            if count > 100: break
            if issue.updated_at.replace(tzinfo=timezone.utc) < stale_threshold:
                stale_issues_count += 1
            count += 1
            
        # 3. Recent Commit Activity
        # Check commits in the last 14 days on default branch
        recent_activity_threshold = datetime.now(timezone.utc) - timedelta(days=14)
        commits = repo.get_commits(since=recent_activity_threshold)
        recent_commit_count = commits.totalCount
        
        # 4. Tests Presence
        # Heuristic: Check for common test directories
        contents = repo.get_contents("")
        root_files = [c.name for c in contents]
        test_presence = any(f in root_files for f in ['tests', 'test', 'spec', 'pytest.ini'])
        
        # 5. CI Configuration
        ci_detected = False
        try:
            repo.get_contents(".github/workflows")
            ci_detected = True
        except:
            # Check for other CI files like .travis.yml, circleci, etc if needed.
            if any(f in root_files for f in ['.travis.yml', 'circle.yml', 'jenkinsfile']):
                ci_detected = True
        
        # 6. Health Score & Suggestions
        score = 100
        suggestions = []
        
        if open_issues_count > 50:
            score -= 10
            suggestions.append("High number of open issues. Consider triaging.")
        
        if stale_issues_count > 10:
            score -= 15
            suggestions.append("Many stale issues detected. Close or update them.")
        
        if recent_commit_count == 0:
            score -= 20
            suggestions.append("No recent commit activity (last 14 days). Project may be dormant.")
            
        if not test_presence:
            score -= 25
            suggestions.append("No 'tests' directory or configuration found. Add automated tests.")
            
        if not ci_detected:
            score -= 20
            suggestions.append("No CI/CD configuration detected. Set up GitHub Actions.")
            
        if score < 0: score = 0
            
        return RepoHealthOutput(
            health_score=score,
            details={
                "open_issues_count": open_issues_count,
                "stale_issues_count": stale_issues_count,
                "recent_commit_activity": recent_commit_count,
                "test_presence": test_presence,
                "ci_detected": ci_detected,
                "improvement_suggestions": suggestions
            }
        )
