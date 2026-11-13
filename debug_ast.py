from github_loader import extract_repository_files
from ast_analyzer import analyze_javascript

repo = extract_repository_files(
    "https://github.com/sharvilphale22/Sandip-bus-tracking"
)

target_files = [
    "pages/AdminDashboard.jsx",
    "pages/StudentDashboard.jsx"
]

for file in repo["files"]:

    if file["file_path"] in target_files:

        result = analyze_javascript(
            file["file_path"],
            file["content"]
        )

        total_lines = len(file["content"].splitlines())

        print("\nFile:", file["file_path"])
        print("Actual lines:", total_lines)
        print("Syntax errors:", result["has_syntax_errors"])

        for call in result["function_calls"]:

            if call["line"] < 1 or call["line"] > total_lines:
                print("INVALID CALL:", call)

print("\nDebugging completed!")