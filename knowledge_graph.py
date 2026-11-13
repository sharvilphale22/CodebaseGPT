import networkx as nx
import re
import posixpath


def resolve_import_path(source_file, import_path, available_files):

    if not import_path.startswith("."):
        return None

    source_directory = posixpath.dirname(source_file)

    target_path = posixpath.normpath(
        posixpath.join(source_directory, import_path)
    )

    extensions = [
        ".js",
        ".jsx",
        ".mjs",
        ".cjs"
    ]

    if target_path in available_files:
        return target_path

    for extension in extensions:
        candidate = target_path + extension

        if candidate in available_files:
            return candidate

    for extension in extensions:
        candidate = posixpath.join(
            target_path,
            "index" + extension
        )

        if candidate in available_files:
            return candidate

    return None


def create_knowledge_graph(analyzed_files):

    graph = nx.DiGraph()

    available_files = {
        file_data["file_path"]
        for file_data in analyzed_files
    }

    # STEP 1: Create file and function nodes
    function_index = {}

    for file_data in analyzed_files:

        file_path = file_data["file_path"]

        graph.add_node(
            file_path,
            node_type="file"
        )

        for function in file_data["functions"]:

            function_name = function["name"]

            function_id = f"{file_path}::{function_name}"

            graph.add_node(
                function_id,
                node_type="function",
                name=function_name,
                file=file_path,
                line=function["line"]
            )

            graph.add_edge(
                file_path,
                function_id,
                relationship="DEFINES"
            )

            # Store function names for CALLS detection
            function_index.setdefault(function_name, []).append(
                function_id
            )

    # STEP 2: Detect file imports
    for file_data in analyzed_files:

        source_file = file_data["file_path"]

        for imported_item in file_data["imports"]:

            statement = imported_item["statement"]

            match = re.search(
                r"""(?:from\s*|import\s*)['"]([^'"]+)['"]""",
                statement
            )

            if not match:
                continue

            import_path = match.group(1)

            target_file = resolve_import_path(
                source_file,
                import_path,
                available_files
            )

            if target_file:

                graph.add_edge(
                    source_file,
                    target_file,
                    relationship="IMPORTS",
                    line=imported_item["line"]
                )

    # STEP 3: Detect function calls
    for file_data in analyzed_files:

        source_file = file_data["file_path"]

        for call in file_data["function_calls"]:

            caller_name = call.get("caller_function")
            called_name = call["name"]

            # Skip calls outside named functions
            if not caller_name:
                continue

            # Ignore member calls such as api.get()
            if not re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_$]*", called_name):
                continue

            caller_id = f"{source_file}::{caller_name}"

            # Check that caller exists
            if not graph.has_node(caller_id):
                continue

            # Find possible target functions
            possible_targets = function_index.get(called_name, [])

            # Connect only when exactly one target exists
            if len(possible_targets) == 1:

                target_id = possible_targets[0]

                graph.add_edge(
                    caller_id,
                    target_id,
                    relationship="CALLS",
                    line=call["line"]
                )

    return graph


def graph_to_json(graph):

    nodes = []

    for node, data in graph.nodes(data=True):

        nodes.append({
            "id": node,
            **data
        })

    edges = []

    for source, target, data in graph.edges(data=True):

        edges.append({
            "source": source,
            "target": target,
            **data
        })

    return {
        "total_nodes": graph.number_of_nodes(),
        "total_edges": graph.number_of_edges(),
        "nodes": nodes,
        "edges": edges
    }