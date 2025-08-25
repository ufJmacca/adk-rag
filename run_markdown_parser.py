
import json
import sys
from markdown_parser import parse_markdown_file

def main():
    output_file = "parsed_data.jsonl"
    with open(output_file, 'a') as out_f: # Append mode
        for file_path in sys.stdin:
            file_path = file_path.strip()
            if not file_path or not file_path.endswith(('.md', '.mdx')):
                continue
            
            try:
                chunks = parse_markdown_file(file_path)
                for chunk in chunks:
                    # The source_type is already set to 'documentation' in the parser
                    out_f.write(json.dumps(chunk) + '\n')
            except Exception as e:
                print(f"Error parsing {file_path}: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
