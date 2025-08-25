
import json
import sys
from parser import parse_python_file

def main():
    output_file = "parsed_data.jsonl"
    with open(output_file, 'w') as out_f:
        for file_path in sys.stdin:
            file_path = file_path.strip()
            if not file_path or not file_path.endswith('.py'):
                continue
            
            try:
                chunks = parse_python_file(file_path)
                for chunk in chunks:
                    if 'contributing/samples' in file_path:
                        chunk['metadata']['source_type'] = 'sample'
                    elif 'src/google/adk' in file_path:
                        chunk['metadata']['source_type'] = 'source_code'
                    elif 'tests/integration' in file_path:
                        chunk['metadata']['source_type'] = 'test'
                    else:
                        chunk['metadata']['source_type'] = 'unknown'

                    out_f.write(json.dumps(chunk) + '\n')
            except Exception as e:
                print(f"Error parsing {file_path}: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
