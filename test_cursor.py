import tree_sitter_java as ts_java
from tree_sitter import Language, Parser, QueryCursor

JAVA_LANGUAGE = Language(ts_java.language())
parser = Parser(JAVA_LANGUAGE)
query = JAVA_LANGUAGE.query("(method_declaration) @method")

code = b"class A { void foo() {} }"
tree = parser.parse(code)

cursor = QueryCursor()
print("Matches:")
for match in cursor.matches(query, tree.root_node):
    print(match)

print("Captures:")
for capture in cursor.captures(query, tree.root_node):
    print(capture)
