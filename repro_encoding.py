import tree_sitter_typescript as ts_typescript
from tree_sitter import Language, Parser

TSX_LANGUAGE = Language(ts_typescript.language_tsx())
parser = Parser(TSX_LANGUAGE)

# Code with multi-byte characters (Chinese comment)
code_str = """
// 只处理 changelog 文件
function checkLogSegment(node: any) {
  return true;
}
"""
code_bytes = code_str.encode("utf-8")

parser = Parser(TSX_LANGUAGE)
tree = parser.parse(code_bytes)

query = TSX_LANGUAGE.query("(function_declaration) @func")
matches = query.matches(tree.root_node)

for _, captures in matches:
    for name, nodes in captures.items():
        for node in nodes:
            print(f"Node: {name}")
            print(f"Byte range: {node.start_byte} - {node.end_byte}")
            
            # Incorrect slicing (current implementation)
            sliced_str = code_str[node.start_byte:node.end_byte]
            print(f"String slice (WRONG): {sliced_str!r}")
            
            # Correct slicing
            sliced_bytes = code_bytes[node.start_byte:node.end_byte]
            print(f"Byte slice (CORRECT): {sliced_bytes.decode('utf-8')!r}")
