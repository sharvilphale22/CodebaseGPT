from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from github_loader import analyze_repository, extract_repository_files
from ast_analyzer import analyze_javascript
from knowledge_graph import create_knowledge_graph, graph_to_json

app = FastAPI(
    title="CodebaseGPT",
    description="AI-Powered Codebase Intelligence Platform",
    version="1.0.0"
)


class RepositoryRequest(BaseModel):
    github_url: str


@app.get("/")
def home():

    return {
        "message": "Welcome to CodebaseGPT!",
        "status": "Backend is running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.post("/analyze-repo")
def analyze_repo(request: RepositoryRequest):

    try:

        result = analyze_repository(request.github_url)

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=502,
            detail="Unable to fetch repository from GitHub"
        )
@app.post("/extract-files")
def extract_files(request: RepositoryRequest):
    try:
        result = extract_repository_files(request.github_url)
        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to extract repository files"
        )
@app.post("/analyze-code")
def analyze_code(request: RepositoryRequest):

    try:
        # Extract repository source files
        repository_data = extract_repository_files(request.github_url)

        analyzed_files = []

        # Analyze JavaScript files
        for file in repository_data["files"]:

            file_path = file["file_path"]

            # Select supported JavaScript files
            if not file_path.endswith((".js", ".jsx", ".mjs", ".cjs")):
                continue

            source_code = file["content"]

            # Perform AST analysis
            analysis = analyze_javascript(file_path, source_code)

            analyzed_files.append(analysis)

        return {
            "repository": repository_data["repository"],
            "total_extracted": repository_data["total_extracted"],
            "total_analyzed": len(analyzed_files),
            "analysis": analyzed_files
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
@app.post("/build-graph")
def build_graph(request: RepositoryRequest):

    try:
        repository_data = extract_repository_files(request.github_url)

        analyzed_files = []

        for file in repository_data["files"]:

            file_path = file["file_path"]

            if not file_path.endswith((".js", ".jsx", ".mjs", ".cjs")):
                continue

            source_code = file["content"]

            analysis = analyze_javascript(file_path, source_code)

            analyzed_files.append(analysis)

        graph = create_knowledge_graph(analyzed_files)

        graph_data = graph_to_json(graph)

        return {
            "repository": repository_data["repository"],
            "total_analyzed": len(analyzed_files),
            "knowledge_graph": graph_data
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))