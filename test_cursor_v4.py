import tree_sitter_java as ts_java
from tree_sitter import Language, Parser, QueryCursor, Query

JAVA_LANGUAGE = Language(ts_java.language())
parser = Parser(JAVA_LANGUAGE)
query = JAVA_LANGUAGE.query("(method_declaration) @method")

code = b"class A { void foo() {} }"
tree = parser.parse(code)
node = tree.root_node

print("Trying QueryCursor(node)...")
try:
    cursor = QueryCursor(node)
    print("Success: QueryCursor(node)")
    print("Cursor attributes:", dir(cursor))
    
    # Try matches
    if hasattr(cursor, 'matches'):
        print("Trying cursor.matches(query)...")
        try:
            matches = cursor.matches(query)
            print("Matches found")
            for m in matches:
                print(m)
        except Exception as e:
            print("cursor.matches(query) failed:", e)
            
    # Try captures
    if hasattr(cursor, 'captures'):
        print("Trying cursor.captures(query)...")
        try:
            captures = cursor.captures(query)
            print("Captures found")
            for c in captures:
                print(c)
        except Exception as e:
            print("cursor.captures(query) failed:", e)

except Exception as e:
    print("Failed QueryCursor(node):", e)
