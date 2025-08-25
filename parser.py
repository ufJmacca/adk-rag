import json
import re
import sys

def parse_python_file(file_path):
    """
    Parses a Python file and splits it into logical chunks based on class and
    function definitions.
    """
    with open(file_path, 'r') as f:
        lines = f.readlines()

    definition_indices = []
    for i, line in enumerate(lines):
        if re.match(r"^(async\s+def|def|class)\s+", line):
            definition_indices.append(i)

    chunks = []
    last_index = 0

    if not definition_indices:
        # Whole file is one chunk
        content = "".join(lines)
        if content.strip():
            chunks.append({
                "chunk_id": f"{file_path}::module",
                "content": content,
                "metadata": {
                    "file_path": file_path,
                    "source_type": "unknown",
                    "content_type": "full_file",
                }
            })
        return chunks

    # Handle content before the first definition
    if definition_indices[0] > 0:
        content = "".join(lines[0:definition_indices[0]])
        if content.strip():
            chunks.append({
                "chunk_id": f"{file_path}::module_initial",
                "content": content,
                "metadata": {
                    "file_path": file_path,
                    "source_type": "unknown",
                    "content_type": "module_level_code",
                    "symbol_name": "module_initial"
                }
            })

    # Process each definition as a chunk
    for i, start_index in enumerate(definition_indices):
        end_index = definition_indices[i + 1] if i + 1 < len(definition_indices) else len(lines)
        content = "".join(lines[start_index:end_index])

        # Extract symbol name and type
        match = re.match(r"^(async\s+def|def|class)\s+([\w_]+)", lines[start_index])
        content_type = "unknown"
        symbol_name = "unknown"
        if match:
            type_keyword, name = match.groups()
            content_type = "python_class" if type_keyword == "class" else "python_function"
            symbol_name = name

        metadata = {
            "file_path": file_path,
            "source_type": "unknown", # Will be filled in later phases
            "content_type": content_type,
            "symbol_name": symbol_name,
        }

        # Extract docstring
        if content_type in ["python_function", "python_class"]:
            try:
                lines_after_def = content.split('\n', 1)[1]
                # Corrected regex
                docstring_match = re.search(r'^\s*("""(.*?)"""|"''(.*?) VVV)', lines_after_def, re.DOTALL)
                if docstring_match:
                    docstring = docstring_match.group(2) or docstring_match.group(3)
                    metadata["docstring"] = docstring.strip()
            except IndexError:
                pass # No lines after def

        chunks.append({
            "chunk_id": f"{file_path}::{symbol_name}",
            "content": content,
            "metadata": metadata
        })

    return chunks

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python parser.py <file_path>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    parsed_chunks = parse_python_file(file_path)
    print(json.dumps(parsed_chunks, indent=2))