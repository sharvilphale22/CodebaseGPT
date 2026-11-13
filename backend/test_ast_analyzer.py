from ast_analyzer import analyze_javascript

source_code = """
function loginUser(email, password) {
    return authenticate(email, password);
}

function fetchUsers() {
    const users = getUsers();
    return users;
}
"""

result = analyze_javascript("sample.js", source_code)

print("\nDetected Functions:\n")

for function in result["functions"]:
    print(f"Function: {function['name']}")
    print(f"Parameters: {function['parameters']}")
    print(f"Start Line: {function['line']}")
    print(f"End Line: {function['end_line']}")
    print("-" * 40)

print("Syntax Errors:", result["has_syntax_errors"])
