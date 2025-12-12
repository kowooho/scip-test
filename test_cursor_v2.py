import tree_sitter_java as ts_java
from tree_sitter import Language, Parser, QueryCursor, Query

JAVA_LANGUAGE = Language(ts_java.language())
parser = Parser(JAVA_LANGUAGE)
# Try creating Query directly if language.query is deprecated
try:
    query = Query(JAVA_LANGUAGE, "(method_declaration) @method")
except Exception as e:
    print("Query constructor failed:", e)
    query = JAVA_LANGUAGE.query("(method_declaration) @method")

code = b"class A { void foo() {} }"
tree = parser.parse(code)

print("QueryCursor attributes:", dir(QueryCursor))

cursor = QueryCursor()
print("Cursor created")

# Try matches
try:
    print("Trying cursor.matches(query, node)...")
    matches = cursor.matches(query, tree.root_node)
    print("Matches type:", type(matches))
    for m in matches:
        print("Match:", m)
except Exception as e:
    print("cursor.matches failed:", e)

# Try captures if matches fails or just to see
try:
    print("Trying cursor.captures(query, node)...")
    captures = cursor.captures(query, tree.root_node)
    print("Captures type:", type(captures))
    for c in captures:
        print("Capture:", c)
except Exception as e:
    print("cursor.captures failed:", e)
