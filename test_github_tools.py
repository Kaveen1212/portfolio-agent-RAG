"""
Test script for GitHub profile tools.
Demonstrates how to use the GitHub API integration.
"""

from src.tools.github_profile import (
    get_github_profile,
    get_repository_details,
    get_github_activity
)


def main():
    print("=" * 80)
    print("GitHub Profile Tools Test")
    print("=" * 80)

    # Test 1: Get GitHub Profile
    print("\n1. Fetching GitHub Profile...")
    print("-" * 80)
    profile_result = get_github_profile.invoke({})
    print(profile_result)

    # Test 2: Get Repository Details
    print("\n\n2. Fetching Repository Details (example: portfolio)...")
    print("-" * 80)
    repo_result = get_repository_details.invoke({"repo_name": "portfolio"})
    print(repo_result)

    # Test 3: Get GitHub Activity
    print("\n\n3. Fetching Recent GitHub Activity...")
    print("-" * 80)
    activity_result = get_github_activity.invoke({})
    print(activity_result)

    print("\n" + "=" * 80)
    print("Test Complete!")
    print("=" * 80)


if __name__ == "__main__":
    main()
