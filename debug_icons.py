import tree_sitter_typescript as ts_typescript
from tree_sitter import Language, Parser

TSX_LANGUAGE = Language(ts_typescript.language_tsx())
parser = Parser(TSX_LANGUAGE)

# Current query in analyzer.py
query = TSX_LANGUAGE.query("""
    (function_declaration) @func
    (method_definition) @method
    (public_field_definition value: (arrow_function)) @arrow_method
    (variable_declarator value: (arrow_function)) @arrow_var
    (variable_declarator value: (function_expression)) @func_var
""")

with open("repro_icons.tsx", "rb") as f:
    code = f.read()

tree = parser.parse(code)
matches = query.matches(tree.root_node)

print("Matches found:", len(matches))
for i, (pattern_index, captures) in enumerate(matches):
    print(f"Match {i}:")
    for name, nodes in captures.items():
        for node in nodes:
            print(f"  Capture: {name}")
            print(f"  Type: {node.type}")
            print(f"  Text: {code[node.start_byte:node.end_byte].decode('utf-8')}")
            print("-" * 20)
