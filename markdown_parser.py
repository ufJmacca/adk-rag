
import json
import re
import sys

def parse_markdown_file(file_path):
    """
    Parses a Markdown file and splits it into chunks based on headings.
    """
    with open(file_path, 'r') as f:
        lines = f.readlines()

    heading_indices = []
    for i, line in enumerate(lines):
        if re.match(r"^#+\s+", line):
            heading_indices.append(i)

    chunks = []
    last_index = 0

    if not heading_indices:
        # Whole file is one chunk
        content = "".join(lines)
        if content.strip():
            chunks.append({
                "chunk_id": f"{file_path}::full_file",
                "content": content,
                "metadata": {
                    "file_path": file_path,
                    "source_type": "documentation",
                    "content_type": "full_file",
                }
            })
        return chunks

    # Handle content before the first heading
    if heading_indices[0] > 0:
        content = "".join(lines[0:heading_indices[0]])
        if content.strip():
            chunks.append({
                "chunk_id": f"{file_path}::pre_header",
                "content": content,
                "metadata": {
                    "file_path": file_path,
                    "source_type": "documentation",
                    "content_type": "markdown_section",
                    "section_header": ""
                }
            })

    # Process each section as a chunk
    for i, start_index in enumerate(heading_indices):
        end_index = heading_indices[i + 1] if i + 1 < len(heading_indices) else len(lines)
        content = "".join(lines[start_index:end_index])
        header = lines[start_index].strip()

        chunks.append({
            "chunk_id": f"{file_path}::{header}",
            "content": content,
            "metadata": {
                "file_path": file_path,
                "source_type": "documentation",
                "content_type": "markdown_section",
                "section_header": header,
            }
        })

    return chunks

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python markdown_parser.py <file_path>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    parsed_chunks = parse_markdown_file(file_path)
    print(json.dumps(parsed_chunks, indent=2))
