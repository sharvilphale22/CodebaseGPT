from tree_sitter import Language, Parser
import tree_sitter_javascript

# Initialize JavaScript parser
JS_LANGUAGE = Language(tree_sitter_javascript.language())
parser = Parser(JS_LANGUAGE)


def get_node_text(node, source_bytes):
    return source_bytes[node.start_byte:node.end_byte].decode("utf-8")


def get_line_number(node, source_bytes):
    return node.start_point.row + 1


def analyze_javascript(file_path, source_code):

    source_bytes = source_code.encode("utf-8")
    tree = parser.parse(source_bytes)
    root_node = tree.root_node

    functions = []
    classes = []
    imports = []
    function_calls = []

    def traverse(node, current_function=None):

        # 1. Function declarations
        if node.type == "function_declaration":

            name_node = node.child_by_field_name("name")
            parameters_node = node.child_by_field_name("parameters")

            function_name = (
                get_node_text(name_node, source_bytes)
                if name_node else "anonymous"
            )

            functions.append({
                "name": function_name,
                "parameters": (
                    get_node_text(parameters_node, source_bytes)
                    if parameters_node else ""
                ),
                "line": get_line_number(node, source_bytes),
                "end_line": node.end_point.row + 1
            })

            for child in node.children:
                traverse(child, function_name)

            return

        # 2. Arrow functions and function expressions
        if node.type == "variable_declarator":

            value_node = node.child_by_field_name("value")
            name_node = node.child_by_field_name("name")

            if value_node and value_node.type in {
                "arrow_function",
                "function_expression"
            }:

                function_name = (
                    get_node_text(name_node, source_bytes)
                    if name_node else "anonymous"
                )

                parameters_node = value_node.child_by_field_name("parameters")

                functions.append({
                    "name": function_name,
                    "parameters": (
                        get_node_text(parameters_node, source_bytes)
                        if parameters_node else ""
                    ),
                    "line": get_line_number(node, source_bytes),
                    "end_line": value_node.end_point.row + 1
                })

                for child in node.children:
                    if child == value_node:
                        traverse(child, function_name)
                    else:
                        traverse(child, current_function)

                return

        # 3. Classes
        if node.type == "class_declaration":

            name_node = node.child_by_field_name("name")

            classes.append({
                "name": (
                    get_node_text(name_node, source_bytes)
                    if name_node else "anonymous"
                ),
                "line": get_line_number(node, source_bytes),
                "end_line": node.end_point.row + 1
            })

        # 4. Imports
        if node.type == "import_statement":

            imports.append({
                "statement": get_node_text(node, source_bytes),
                "line": get_line_number(node, source_bytes)
            })

        # 5. Function calls
        if node.type == "call_expression":

            function_node = node.child_by_field_name("function")

            if function_node:

                function_calls.append({
                    "name": get_node_text(function_node, source_bytes),
                    "line": get_line_number(node, source_bytes),
                    "caller_function": current_function
                })

        # 6. Traverse children
        for child in node.children:
            traverse(child, current_function)

    traverse(root_node)

    return {
        "file_path": file_path,
        "functions": functions,
        "classes": classes,
        "imports": imports,
        "function_calls": function_calls,
        "has_syntax_errors": root_node.has_error
    }
