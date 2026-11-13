import os

IGNORED_DIRECTORIES = {
    "node_modules",
    ".git",
    "dist",
    "build",
    "venv",
    "__pycache__",
    ".next",
    ".venv",
    "coverage"
}

IGNORED_FILES = {
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "composer.lock"
}

ALLOWED_EXTENSIONS = {
    ".py",
    ".js",
    ".cjs",
    ".jsx",
    ".ts",
    ".tsx",
    ".html",
    ".css",
    ".json",
    ".md",
    ".java",
    ".cpp",
    ".c",
    ".h",
    ".go",
    ".rs",
    ".php",
    ".sql",
    ".yaml",
    ".yml",
    ".toml",
    ".sh"
}

MAX_FILE_SIZE = 200 * 1024


def should_process_file(file_path, file_size):

    parts = file_path.split("/")

    if any(part in IGNORED_DIRECTORIES for part in parts):
        return False

    if any(part.startswith(".") for part in parts):
        return False

    filename = os.path.basename(file_path)

    if filename in IGNORED_FILES:
        return False

    _, extension = os.path.splitext(file_path)

    if extension.lower() not in ALLOWED_EXTENSIONS:
        return False

    if file_size > MAX_FILE_SIZE:
        return False

    return True
