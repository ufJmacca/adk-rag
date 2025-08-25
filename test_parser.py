
import json
from parser import parse_python_file

def test_parser():
    test_file = "parser_test_cases.py"
    chunks = parse_python_file(test_file)

    # Based on the simple line-number-based chunking, the code after the last
    # definition will be included in the last chunk.
    expected_chunk_count = 4
    assert len(chunks) == expected_chunk_count, f"Expected {expected_chunk_count} chunks, but got {len(chunks)}"

    expected_symbols = [
        "module_initial",
        "func_one",
        "MyClass",
        "async_func",
    ]
    output_symbols = [chunk['metadata']['symbol_name'] for chunk in chunks]
    assert output_symbols == expected_symbols, f"Expected symbols {expected_symbols}, but got {output_symbols}"

    # Verify the content of the last chunk to confirm the known limitation
    last_chunk_content = chunks[-1]['content']
    assert 'if __name__ == "__main__":' in last_chunk_content, "Last chunk should contain the trailing code."

    print("Parser test passed successfully!")

if __name__ == "__main__":
    test_parser()
