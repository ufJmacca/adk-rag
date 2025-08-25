# Plan for Parsing the adk-python Project for RAG

This document outlines a comprehensive plan to parse the `adk-python` repository. The goal is to extract and structure its content for ingestion into a Retrieval-Augmented Generation (RAG) system to power a helpful chatbot for `adk-python` users.

## Phase 1: File Identification and Prioritization (DONE)

The repository's content will be parsed in a prioritized order to ensure the most valuable information for users is ingested first.

1.  **Sample Applications (`contributing/samples/`)**
    *   **Priority:** Highest
    *   **Reasoning:** These are the most critical resource for users. They provide complete, practical, and copy-paste-friendly examples of how to use the `adk-python` library to perform specific tasks. Each of the 70+ subdirectories represents a unique use case.
    *   **Files to Parse:** `*.py`, `README.md` within each sample directory.

2.  **Core Source Code (`src/google/adk/`)**
    *   **Priority:** High
    *   **Reasoning:** The source code is the ultimate source of truth. Docstrings and code structure provide the fine-grained details of every class, method, and function available in the library, which is essential for answering specific technical questions.
    *   **Files to Parse:** All `*.py` files.

3.  **High-Level Markdown Documentation**
    *   **Priority:** Medium
    *   **Reasoning:** These files provide conceptual overviews, setup instructions, and contribution guidelines. They answer high-level questions about the project's purpose, architecture, and how to get started.
    *   **Files to Parse:** `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, and `contributing/adk_project_overview_and_architecture.md`.

4.  **Integration Tests (`tests/integration/`)**
    *   **Priority:** Low
    *   **Reasoning:** While not direct documentation, tests demonstrate how to use library features in a functional context. They can be a source of small, focused code snippets that illustrate specific functionalities.
    *   **Files to Parse:** `test_*.py` files.

## Phase 2: Parsing and Chunking Strategy (DONE)

Different strategies will be applied to different file types to maximize the quality of the extracted data chunks.

### Strategy for Python Files (`.py`) (DONE)

*   **Applies to:** Core Source Code, Sample Applications, Integration Tests
*   **Process:**
    1.  **Initial Split:** Split files into logical blocks based on class and function definitions.
    2.  **Chunking:** Create a separate data chunk for each class and each standalone function.
    3.  **Content:** Each chunk will contain the full signature and body of the function or class, including its docstring.
    4.  **Small File Handling:** For Python files smaller than 20 lines (often `__init__.py` or simple scripts), the entire file will be treated as a single chunk.
*   **Status:** All 474 Python files have been parsed using `parser.py` and the output is stored in `parsed_data.jsonl`.

### Strategy for Markdown Files (`.md`) (DONE)

*   **Applies to:** High-Level Documentation, Sample `README.md` files
*   **Process:**
    1.  **Initial Split:** Split the document by Markdown headings (H1, H2, H3).
    2.  **Chunking:** Create a chunk for each section. A section includes its heading and all the content (text, lists, code blocks) until the next heading of the same or higher level.
    3.  **Code Blocks:** Code blocks within Markdown are highly valuable and will be preserved within their section's chunk.
*   **Status:** All 44 Markdown files have been parsed using `markdown_parser.py` and the output has been appended to `parsed_data.jsonl`.

## Phase 2a: Build Automated Parser (DONE)

To robustly execute Phase 2, a dedicated, tested parser will be built.

1.  **Create Test Cases (`parser_test_cases.py`):** A Python file with a variety of code structures (functions, classes, async defs, top-level code) will be created to act as a testbed.
2.  **Build Parser (`parser.py`):** The core parsing script will be developed. It will take a file path, identify all top-level class and function blocks, and generate structured JSON output for each chunk.
3.  **Build Test Runner (`test_parser.py`):** A script to execute the parser against the test case file and validate the accuracy of the output chunks.
4.  **Execute Full Parsing:** Once validated, the parser will be used to process all files from Phase 1.

## Phase 3: Metadata Strategy (DONE)

Each chunk will be stored with a rich set of metadata to aid the RAG system in retrieval and source attribution.

*   **`file_path`**: (string) The absolute path to the source file (e.g., `/app/adk-python/contributing/samples/hello_world/agent.py`).
*   **`source_type`**: (string enum) The category of the source file. Values: `sample`, `source_code`, `documentation`, `test`.
*   **`content_type`**: (string enum) The type of content in the chunk. Values: `python_class`, `python_function`, `markdown_section`, `full_file`.
*   **`symbol_name`**: (string, optional) The name of the class or function, if applicable (e.g., `HelloWorldAgent.run`).
*   **`docstring`**: (string, optional) The extracted docstring from a class or function.
*   **`section_header`**: (string, optional) The heading of the Markdown section (e.g., "## Core Concepts").

## Phase 4: Proposed Data Structure (DONE)

The parsed data will be structured into a JSON format before being passed to the embedding model and vector database. Here is an example of a single chunk document:

```json
{
  "chunk_id": "adk-python/src/google/adk/agents/agent.py::Agent::run",
  "content": "    def run(self, context: Optional[Dict[str, Any]] = None) -> str:
        """Runs the agent for a single turn."""
        # ... implementation ...",
  "metadata": {
    "file_path": "/app/adk-python/src/google/adk/agents/agent.py",
    "source_type": "source_code",
    "content_type": "python_function",
    "symbol_name": "Agent.run",
    "docstring": "Runs the agent for a single turn."
  }
}
```