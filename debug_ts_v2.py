import tree_sitter_typescript as ts_typescript
from tree_sitter import Language, Parser

TSX_LANGUAGE = Language(ts_typescript.language_tsx())
parser = Parser(TSX_LANGUAGE)

# Improved query
query = TSX_LANGUAGE.query("""
    (function_declaration) @func
    (method_definition) @method
    (public_field_definition value: (arrow_function)) @arrow_method
    (variable_declarator value: (arrow_function)) @arrow_var
    (variable_declarator value: (function_expression)) @func_var
""")

with open("repro_ts.tsx", "rb") as f:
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
            
            # Simulate extraction logic
            name_node = node.child_by_field_name("name")
            if name_node:
                print(f"  Name: {code[name_node.start_byte:name_node.end_byte].decode('utf-8')}")
            else:
                print("  Name: anonymous")
            print("-" * 20)
