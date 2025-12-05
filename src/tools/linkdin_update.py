import json
from pathlib import Path
from langchain_core.tools import tool

LINKEDIN_PROFILE_PATH = Path(__file__).parent.parent.parent / "data" / "linkedin_profile.json"

def load_linkedin_profile() -> dict:
    """
    Loads LinkedIn profile data from local JSON file.

    Returns:
        dict: LinkedIn profile data including name, headline, experience, education, etc.
    """
    try:
        if not LINKEDIN_PROFILE_PATH.exists():
            return {"error": "LinkedIn profile data file not found"}

        with open(LINKEDIN_PROFILE_PATH, 'r', encoding='utf-8') as f:
            profile_data = json.load(f)

        return profile_data

    except json.JSONDecodeError as e:
        return {"error": f"Invalid JSON format: {str(e)}"}
    except Exception as e:
        return {"error": f"Failed to load profile: {str(e)}"}


@tool
def linkdin_updates() -> str:
    """
    Fetches and returns the latest LinkedIn profile information for Kaveen C Deshapriya.
    Use this tool when asked about LinkedIn profile, professional summary, work experience, or education.

    Returns:
        str: A formatted summary of the LinkedIn profile including name, headline, experience, and education.
    """
    profile_data = load_linkedin_profile()

    if "error" in profile_data:
        return f"Unable to fetch LinkedIn profile: {profile_data['error']}"

    # Format the output as a readable summary
    summary = f"""
LinkedIn Profile Summary for {profile_data.get('name', 'N/A')}

Headline: {profile_data.get('headline', 'N/A')}
Location: {profile_data.get('location', 'N/A')}
Profile URL: {profile_data.get('profile_url', 'N/A')}

About:
{profile_data.get('about', 'N/A')}

Experience:
"""

    for i, exp in enumerate(profile_data.get('experience', []), 1):
        summary += f"\n{i}. {exp.get('title', 'N/A')} at {exp.get('company', 'N/A')}"
        summary += f"\n   Duration: {exp.get('duration', 'N/A')}"
        if exp.get('location'):
            summary += f"\n   Location: {exp.get('location')}"
        if exp.get('description'):
            summary += f"\n   {exp.get('description')}"
        summary += "\n"

    summary += "\nEducation:\n"
    for i, edu in enumerate(profile_data.get('education', []), 1):
        summary += f"\n{i}. {edu.get('school', 'N/A')}"
        summary += f"\n   Degree: {edu.get('degree', 'N/A')}"
        summary += f"\n   Duration: {edu.get('duration', 'N/A')}"
        if edu.get('description'):
            summary += f"\n   {edu.get('description')}"
        summary += "\n"

    # Add skills if available
    if profile_data.get('skills'):
        summary += "\nSkills:\n"
        skills = profile_data.get('skills', [])
        summary += ", ".join(skills)

    return summary
