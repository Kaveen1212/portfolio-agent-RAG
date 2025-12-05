# GitHub Profile Tools Documentation

This document explains how to use the GitHub API integration tools for fetching profile information, repository details, and activity data.

## Overview

The GitHub profile tools provide three main functions:

1. **get_github_profile()** - Fetches comprehensive GitHub profile information
2. **get_repository_details(repo_name)** - Gets detailed information about a specific repository
3. **get_github_activity()** - Retrieves recent GitHub activity and events

## Setup

### 1. Environment Variables

Add the following to your `.env` file:

```env
GITHUB_USERNAME="your-github-username"
GITHUB_TOKEN="your-github-personal-access-token"  # Optional but recommended
```

### 2. GitHub Personal Access Token (Optional)

While the tools work without a token, having one provides:
- Higher API rate limits (5000 requests/hour vs 60 requests/hour)
- Access to private repositories (if needed)

**To create a token:**
1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Select scopes: `repo`, `user`
4. Copy the token and add it to your `.env` file

### 3. Fallback JSON File

If you prefer not to use the API, you can manually create a JSON file at:
`data/github_profile.json`

See the existing file for the expected structure.

## Features

### 1. Get GitHub Profile

Fetches comprehensive profile information including:
- User details (name, bio, location, etc.)
- Statistics (repos, followers, stars, forks)
- Top programming languages
- Top 10 repositories by stars

**Usage:**
```python
from src.tools.github_profile import get_github_profile

result = get_github_profile.invoke({})
print(result)
```

**Sample Output:**
```
GitHub Profile Summary for Kaveen C Deshapriya

Username: Kaveen1212
Profile URL: https://github.com/Kaveen1212
Bio: Software Developer | AI Enthusiast
Location: Sri Lanka

Statistics:
- Public Repositories: 25
- Followers: 50
- Following: 30
- Total Stars Received: 100
- Total Forks: 25

Top Programming Languages:
- Python: 10 repositories
- JavaScript: 8 repositories
- TypeScript: 5 repositories

Top Repositories:
1. portfolio
   Description: Personal portfolio with AI chatbot
   Language: TypeScript
   Stars: 15 | Forks: 3
   URL: https://github.com/Kaveen1212/portfolio
```

### 2. Get Repository Details

Fetches detailed information about a specific repository:
- Repository metadata
- Statistics (stars, forks, watchers, issues)
- Programming language breakdown (with percentages)
- Recent commits (last 5)

**Usage:**
```python
from src.tools.github_profile import get_repository_details

result = get_repository_details.invoke({"repo_name": "portfolio"})
print(result)
```

**Sample Output:**
```
Repository: portfolio
Description: Personal portfolio website with AI-powered chatbot
URL: https://github.com/Kaveen1212/portfolio

Statistics:
- Stars: 15
- Forks: 3
- Watchers: 8
- Open Issues: 2
- Size: 5000 KB
- Default Branch: main
- Created: 2024-01-15T10:30:00Z
- Last Updated: 2024-12-04T08:15:00Z

Topics: portfolio, react, ai, chatbot

Programming Languages:
- TypeScript: 65.2%
- Python: 25.8%
- JavaScript: 7.5%
- CSS: 1.5%

Recent Commits:
1. feat: Add AI chatbot integration
   Author: Kaveen C Deshapriya
   Date: 2024-12-04T08:15:00Z
   SHA: a1b2c3d
```

### 3. Get GitHub Activity

Fetches recent GitHub activity including:
- Activity summary by event type
- Last 10 events with details
- Push events with commit counts
- Pull request and issue events

**Usage:**
```python
from src.tools.github_profile import get_github_activity

result = get_github_activity.invoke({})
print(result)
```

**Sample Output:**
```
Recent GitHub Activity for Kaveen1212:

Activity Summary:
- PushEvent: 15
- PullRequestEvent: 5
- IssuesEvent: 3
- CreateEvent: 2

Recent Events:
1. PushEvent in Kaveen1212/portfolio
   Time: 2024-12-04T08:15:00Z
   Commits: 3
   Latest: feat: Add AI chatbot integration

2. PullRequestEvent in Kaveen1212/portfolio
   Time: 2024-12-03T15:30:00Z
   Action: opened
   PR: Add documentation for GitHub tools
```

## Integration with LangChain Agents

These tools are decorated with `@tool` from LangChain, making them easy to integrate into your AI agent:

```python
from langchain.agents import AgentExecutor, create_openai_functions_agent
from src.tools.github_profile import (
    get_github_profile,
    get_repository_details,
    get_github_activity
)

tools = [
    get_github_profile,
    get_repository_details,
    get_github_activity
]

# Create your agent with these tools
agent = create_openai_functions_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools)
```

## API Rate Limits

### Without Token:
- 60 requests per hour per IP address

### With Token:
- 5,000 requests per hour

The tools handle rate limit errors gracefully and return error messages if limits are exceeded.

## Error Handling

The tools include comprehensive error handling:
- Network errors
- Invalid repository names
- API rate limits
- Missing configuration
- Invalid JSON in fallback file

All errors return user-friendly error messages instead of raising exceptions.

## Testing

Run the test script to verify everything is working:

```bash
python test_github_tools.py
```

This will:
1. Fetch your GitHub profile
2. Get details for the "portfolio" repository
3. Retrieve recent activity

## Advanced Usage

### Custom GitHub Instance (GitHub Enterprise)

Modify the `base_url` in the `GitHubProfileFetcher` class:

```python
fetcher = GitHubProfileFetcher(username, token)
fetcher.base_url = "https://github.your-company.com/api/v3"
```

### Pagination

For users with many repositories, you can adjust the `per_page` parameter:

```python
repos = fetcher.get_user_repos(per_page=100)  # Max 100
```

### Custom Sorting

Sort repositories by different criteria:

```python
repos = fetcher.get_user_repos(sort="created")  # Options: created, updated, pushed, full_name
```

## Troubleshooting

### Issue: "GitHub username not configured"
**Solution:** Add `GITHUB_USERNAME` to your `.env` file

### Issue: API rate limit exceeded
**Solution:** Add a `GITHUB_TOKEN` to increase rate limits or wait for the limit to reset

### Issue: Repository not found
**Solution:** Verify the repository name is correct and public (or accessible with your token)

### Issue: "Failed to load profile" from JSON
**Solution:** Check that `data/github_profile.json` exists and contains valid JSON

## Security Notes

- Never commit your GitHub token to version control
- Keep your `.env` file in `.gitignore`
- Use tokens with minimal required scopes
- Rotate tokens regularly

## API Documentation

For more details on the GitHub API, see:
https://docs.github.com/en/rest

## Support

If you encounter issues:
1. Check the error message returned by the tool
2. Verify your `.env` configuration
3. Test your token at https://api.github.com/user
4. Check GitHub's API status page
