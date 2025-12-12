import tree_sitter_java as ts_java
from tree_sitter import Language, Parser, QueryCursor, Query

JAVA_LANGUAGE = Language(ts_java.language())
parser = Parser(JAVA_LANGUAGE)
query = JAVA_LANGUAGE.query("(method_declaration) @method")

code = b"class A { void foo() {} }"
tree = parser.parse(code)

print("Trying QueryCursor(query)...")
try:
    cursor = QueryCursor(query)
    print("Success: QueryCursor(query)")
except Exception as e:
    print("Failed QueryCursor(query):", e)
    
    print("Trying QueryCursor()...")
    try:
        cursor = QueryCursor()
        print("Success: QueryCursor()")
    except Exception as e:
        print("Failed QueryCursor():", e)

# If we got a cursor, try matches
if 'cursor' in locals():
    try:
        print("Trying cursor.matches(query, node)...")
        # If cursor was created with query, maybe matches doesn't need query?
        # Or maybe it does.
        if hasattr(cursor, 'matches'):
            matches = cursor.matches(query, tree.root_node)
            print("Matches found")
        else:
            print("Cursor has no matches method")
            print("Cursor attributes:", dir(cursor))
    except Exception as e:
        print("Matches failed:", e)
