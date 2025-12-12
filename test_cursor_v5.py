import tree_sitter_java as ts_java
from tree_sitter import Language, Parser, QueryCursor, Query

JAVA_LANGUAGE = Language(ts_java.language())
parser = Parser(JAVA_LANGUAGE)
query = JAVA_LANGUAGE.query("(method_declaration) @method")

code = b"class A { void foo() {} }"
tree = parser.parse(code)
node = tree.root_node

print("Trying QueryCursor(query, node)...")
try:
    cursor = QueryCursor(query, node)
    print("Success: QueryCursor(query, node)")
    print("Cursor attributes:", dir(cursor))
    
    # Check if it's iterable
    print("Iterating cursor...")
    for m in cursor:
        print(m)
except Exception as e:
    print("Failed QueryCursor(query, node):", e)
