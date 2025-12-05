import json
import os
from pathlib import Path
from typing import Dict, List, Optional
import requests
from langchain_core.tools import tool
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "")

# Fallback to local JSON if no API access
GITHUB_PROFILE_PATH = Path(__file__).parent.parent.parent / "data" / "github_profile.json"


class GitHubProfileFetcher:
    """Handles GitHub API interactions for profile and repository data."""

    def __init__(self, username: str, token: Optional[str] = None):
        self.username = username
        self.token = token
        self.base_url = "https://api.github.com"
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
        }
        if token:
            self.headers["Authorization"] = f"token {token}"

    def _make_request(self, endpoint: str) -> Optional[Dict]:
        """Make a request to GitHub API."""
        try:
            response = requests.get(
                f"{self.base_url}{endpoint}",
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"GitHub API request failed: {e}")
            return None

    def get_user_profile(self) -> Optional[Dict]:
        """Fetch user profile information."""
        return self._make_request(f"/users/{self.username}")

    def get_user_repos(self, sort: str = "updated", per_page: int = 100) -> List[Dict]:
        """Fetch user repositories."""
        repos = self._make_request(
            f"/users/{self.username}/repos?sort={sort}&per_page={per_page}"
        )
        return repos if repos else []

    def get_repo_details(self, repo_name: str) -> Optional[Dict]:
        """Fetch detailed information about a specific repository."""
        return self._make_request(f"/repos/{self.username}/{repo_name}")

    def get_repo_languages(self, repo_name: str) -> Optional[Dict]:
        """Fetch programming languages used in a repository."""
        return self._make_request(f"/repos/{self.username}/{repo_name}/languages")

    def get_repo_commits(self, repo_name: str, per_page: int = 10) -> List[Dict]:
        """Fetch recent commits for a repository."""
        commits = self._make_request(
            f"/repos/{self.username}/{repo_name}/commits?per_page={per_page}"
        )
        return commits if commits else []

    def get_user_events(self, per_page: int = 30) -> List[Dict]:
        """Fetch recent user activity/events."""
        events = self._make_request(
            f"/users/{self.username}/events?per_page={per_page}"
        )
        return events if events else []


def load_github_profile_local() -> dict:
    """
    Loads GitHub profile data from local JSON file as fallback.

    Returns:
        dict: GitHub profile data
    """
    try:
        if not GITHUB_PROFILE_PATH.exists():
            return {"error": "GitHub profile data file not found"}

        with open(GITHUB_PROFILE_PATH, 'r', encoding='utf-8') as f:
            profile_data = json.load(f)

        return profile_data

    except json.JSONDecodeError as e:
        return {"error": f"Invalid JSON format: {str(e)}"}
    except Exception as e:
        return {"error": f"Failed to load profile: {str(e)}"}


def format_profile_summary(profile: Dict, repos: List[Dict]) -> str:
    """Format GitHub profile data into a readable summary."""

    # Calculate statistics
    total_stars = sum(repo.get('stargazers_count', 0) for repo in repos)
    total_forks = sum(repo.get('forks_count', 0) for repo in repos)

    # Get primary languages
    languages = {}
    for repo in repos:
        lang = repo.get('language')
        if lang:
            languages[lang] = languages.get(lang, 0) + 1

    top_languages = sorted(languages.items(), key=lambda x: x[1], reverse=True)[:5]

    summary = f"""
GitHub Profile Summary for {profile.get('name', profile.get('login', 'N/A'))}

Username: {profile.get('login', 'N/A')}
Profile URL: {profile.get('html_url', 'N/A')}
Bio: {profile.get('bio', 'N/A')}
Location: {profile.get('location', 'N/A')}
Company: {profile.get('company', 'N/A')}
Blog/Website: {profile.get('blog', 'N/A')}
Twitter: {profile.get('twitter_username', 'N/A')}

Statistics:
- Public Repositories: {profile.get('public_repos', 0)}
- Followers: {profile.get('followers', 0)}
- Following: {profile.get('following', 0)}
- Total Stars Received: {total_stars}
- Total Forks: {total_forks}

Top Programming Languages:
"""

    for lang, count in top_languages:
        summary += f"- {lang}: {count} repositories\n"

    summary += "\nTop Repositories:\n"

    # Sort repos by stars and get top 10
    top_repos = sorted(repos, key=lambda x: x.get('stargazers_count', 0), reverse=True)[:10]

    for i, repo in enumerate(top_repos, 1):
        summary += f"\n{i}. {repo.get('name', 'N/A')}"
        summary += f"\n   Description: {repo.get('description', 'No description')}"
        summary += f"\n   Language: {repo.get('language', 'N/A')}"
        summary += f"\n   Stars: {repo.get('stargazers_count', 0)} | Forks: {repo.get('forks_count', 0)}"
        summary += f"\n   URL: {repo.get('html_url', 'N/A')}"
        if repo.get('homepage'):
            summary += f"\n   Homepage: {repo.get('homepage')}"
        summary += "\n"

    return summary


@tool
def get_github_profile() -> str:
    """
    Fetches and returns comprehensive GitHub profile information including repositories,
    statistics, and top projects. Use this tool when asked about GitHub profile,
    projects, repositories, or coding activity.

    Returns:
        str: A formatted summary of the GitHub profile with statistics and top repositories.
    """

    if not GITHUB_USERNAME:
        # Try to load from local file
        profile_data = load_github_profile_local()
        if "error" in profile_data:
            return f"Unable to fetch GitHub profile: {profile_data['error']}. Please set GITHUB_USERNAME in .env file."
        return str(profile_data)

    try:
        fetcher = GitHubProfileFetcher(GITHUB_USERNAME, GITHUB_TOKEN)

        # Fetch profile and repositories
        profile = fetcher.get_user_profile()
        if not profile:
            return "Failed to fetch GitHub profile. Please check your GitHub username and token."

        repos = fetcher.get_user_repos()

        # Format and return summary
        return format_profile_summary(profile, repos)

    except Exception as e:
        return f"Error fetching GitHub profile: {str(e)}"


@tool
def get_repository_details(repo_name: str) -> str:
    """
    Fetches detailed information about a specific GitHub repository including
    languages used, recent commits, and statistics.

    Args:
        repo_name: The name of the repository to fetch details for

    Returns:
        str: Detailed information about the repository
    """

    if not GITHUB_USERNAME:
        return "GitHub username not configured. Please set GITHUB_USERNAME in .env file."

    try:
        fetcher = GitHubProfileFetcher(GITHUB_USERNAME, GITHUB_TOKEN)

        # Fetch repository details
        repo = fetcher.get_repo_details(repo_name)
        if not repo:
            return f"Repository '{repo_name}' not found."

        # Fetch languages
        languages = fetcher.get_repo_languages(repo_name)

        # Fetch recent commits
        commits = fetcher.get_repo_commits(repo_name, per_page=5)

        # Format output
        details = f"""
Repository: {repo.get('name', 'N/A')}
Description: {repo.get('description', 'No description')}
URL: {repo.get('html_url', 'N/A')}
Homepage: {repo.get('homepage', 'N/A')}

Statistics:
- Stars: {repo.get('stargazers_count', 0)}
- Forks: {repo.get('forks_count', 0)}
- Watchers: {repo.get('watchers_count', 0)}
- Open Issues: {repo.get('open_issues_count', 0)}
- Size: {repo.get('size', 0)} KB
- Default Branch: {repo.get('default_branch', 'main')}
- Created: {repo.get('created_at', 'N/A')}
- Last Updated: {repo.get('updated_at', 'N/A')}
- Last Pushed: {repo.get('pushed_at', 'N/A')}

Topics: {', '.join(repo.get('topics', [])) if repo.get('topics') else 'None'}

Programming Languages:
"""

        if languages:
            total_bytes = sum(languages.values())
            for lang, bytes_count in sorted(languages.items(), key=lambda x: x[1], reverse=True):
                percentage = (bytes_count / total_bytes) * 100
                details += f"- {lang}: {percentage:.1f}%\n"
        else:
            details += "No language data available\n"

        details += "\nRecent Commits:\n"

        if commits:
            for i, commit in enumerate(commits, 1):
                commit_data = commit.get('commit', {})
                details += f"\n{i}. {commit_data.get('message', 'No message')[:100]}"
                details += f"\n   Author: {commit_data.get('author', {}).get('name', 'N/A')}"
                details += f"\n   Date: {commit_data.get('author', {}).get('date', 'N/A')}"
                details += f"\n   SHA: {commit.get('sha', 'N/A')[:7]}\n"
        else:
            details += "No recent commits available\n"

        return details

    except Exception as e:
        return f"Error fetching repository details: {str(e)}"


@tool
def get_github_activity() -> str:
    """
    Fetches recent GitHub activity and events for the user including
    commits, pull requests, issues, and other contributions.

    Returns:
        str: Summary of recent GitHub activity
    """

    if not GITHUB_USERNAME:
        return "GitHub username not configured. Please set GITHUB_USERNAME in .env file."

    try:
        fetcher = GitHubProfileFetcher(GITHUB_USERNAME, GITHUB_TOKEN)

        events = fetcher.get_user_events(per_page=20)

        if not events:
            return "No recent activity found."

        activity = f"Recent GitHub Activity for {GITHUB_USERNAME}:\n\n"

        event_counts = {}
        for event in events:
            event_type = event.get('type', 'Unknown')
            event_counts[event_type] = event_counts.get(event_type, 0) + 1

        activity += "Activity Summary:\n"
        for event_type, count in sorted(event_counts.items(), key=lambda x: x[1], reverse=True):
            activity += f"- {event_type}: {count}\n"

        activity += "\nRecent Events:\n"

        for i, event in enumerate(events[:10], 1):
            event_type = event.get('type', 'Unknown')
            repo_name = event.get('repo', {}).get('name', 'N/A')
            created_at = event.get('created_at', 'N/A')

            activity += f"\n{i}. {event_type} in {repo_name}"
            activity += f"\n   Time: {created_at}"

            # Add specific details based on event type
            payload = event.get('payload', {})

            if event_type == 'PushEvent':
                commits = payload.get('commits', [])
                activity += f"\n   Commits: {len(commits)}"
                if commits:
                    activity += f"\n   Latest: {commits[0].get('message', '')[:60]}"

            elif event_type == 'PullRequestEvent':
                pr = payload.get('pull_request', {})
                activity += f"\n   Action: {payload.get('action', 'N/A')}"
                activity += f"\n   PR: {pr.get('title', 'N/A')[:60]}"

            elif event_type == 'IssuesEvent':
                issue = payload.get('issue', {})
                activity += f"\n   Action: {payload.get('action', 'N/A')}"
                activity += f"\n   Issue: {issue.get('title', 'N/A')[:60]}"

            elif event_type == 'CreateEvent':
                activity += f"\n   Created: {payload.get('ref_type', 'N/A')}"

            activity += "\n"

        return activity

    except Exception as e:
        return f"Error fetching GitHub activity: {str(e)}"


# Export tools for agent use
__all__ = ['get_github_profile', 'get_repository_details', 'get_github_activity']
