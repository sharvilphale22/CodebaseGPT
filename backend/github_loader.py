import os
import requests

from pathlib import Path
from urllib.parse import urlparse, quote
from dotenv import load_dotenv

from code_processor import should_process_file


# Load environment variables from backend/.env
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

GITHUB_API = "https://api.github.com"

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


# Authenticated GitHub API session
session = requests.Session()

session.headers.update({
    "Accept": "application/vnd.github+json",
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "X-GitHub-Api-Version": "2022-11-28"
})


def parse_github_url(repo_url):

    parsed_url = urlparse(repo_url)

    if parsed_url.netloc.lower() not in {
        "github.com",
        "www.github.com"
    }:
        raise ValueError("Please provide a valid GitHub URL")

    parts = parsed_url.path.strip("/").split("/")

    if len(parts) != 2:
        raise ValueError("Invalid GitHub repository URL")

    owner, repo = parts

    repo = repo.removesuffix(".git")

    return owner, repo


def github_api_get(url, timeout=30):

    if not GITHUB_TOKEN:
        raise ValueError(
            "GitHub token missing. Configure GITHUB_TOKEN in .env"
        )

    response = session.get(url, timeout=timeout)

    if response.status_code == 401:
        raise ValueError(
            "GitHub authentication failed. Check your token."
        )

    if response.status_code == 403:

        remaining = response.headers.get(
            "X-RateLimit-Remaining"
        )

        if remaining == "0":
            reset = response.headers.get(
                "X-RateLimit-Reset",
                "unknown"
            )

            raise ValueError(
                f"GitHub API rate limit exceeded. Reset timestamp: {reset}"
            )

        raise ValueError(
            "GitHub access forbidden. Check token permissions."
        )

    if response.status_code == 404:
        raise ValueError(
            "Repository not found or inaccessible."
        )

    response.raise_for_status()

    return response


def analyze_repository(repo_url):

    owner, repo = parse_github_url(repo_url)

    repo_api = f"{GITHUB_API}/repos/{owner}/{repo}"

    response = github_api_get(repo_api, timeout=20)

    repo_data = response.json()

    branch = repo_data["default_branch"]

    tree_api = (
        f"{GITHUB_API}/repos/{owner}/{repo}"
        f"/git/trees/{quote(branch, safe='')}?recursive=1"
    )

    tree_response = github_api_get(
        tree_api,
        timeout=30
    )

    tree_data = tree_response.json()

    files = []

    for item in tree_data.get("tree", []):

        if item["type"] == "blob":
            files.append(item["path"])

    return {
        "repository": repo_data["full_name"],
        "description": repo_data["description"],
        "default_branch": branch,
        "stars": repo_data["stargazers_count"],
        "language": repo_data["language"],
        "total_files": len(files),
        "files": files[:100],
        "tree_truncated": tree_data.get("truncated", False)
    }


def extract_repository_files(repo_url):

    owner, repo = parse_github_url(repo_url)

    repo_api = f"{GITHUB_API}/repos/{owner}/{repo}"

    response = github_api_get(
        repo_api,
        timeout=20
    )

    repo_data = response.json()

    branch = repo_data["default_branch"]

    tree_api = (
        f"{GITHUB_API}/repos/{owner}/{repo}"
        f"/git/trees/{quote(branch, safe='')}?recursive=1"
    )

    tree_response = github_api_get(
        tree_api,
        timeout=30
    )

    tree_data = tree_response.json()

    extracted_files = []

    skipped_files = 0

    for item in tree_data.get("tree", []):

        if item["type"] != "blob":
            continue

        file_path = item["path"]

        file_size = item.get("size", 0)

        if not should_process_file(file_path, file_size):
            skipped_files += 1
            continue

        raw_url = (
            f"https://raw.githubusercontent.com/"
            f"{owner}/{repo}/{quote(branch, safe='')}/"
            f"{quote(file_path, safe='/')}"
        )

        try:

            # Do not send GitHub API token to raw.githubusercontent.com
            file_response = requests.get(
                raw_url,
                timeout=20
            )

            file_response.raise_for_status()

            content = file_response.content.decode("utf-8")

            extracted_files.append({
                "file_path": file_path,
                "content": content,
                "size": len(file_response.content)
            })

        except (
            requests.RequestException,
            UnicodeDecodeError
        ):

            skipped_files += 1

    return {
        "repository": repo_data["full_name"],
        "total_extracted": len(extracted_files),
        "skipped_files": skipped_files,
        "tree_truncated": tree_data.get("truncated", False),
        "files": extracted_files
    }