import tree_sitter_java as ts_java
from tree_sitter import Language, Parser

JAVA_LANGUAGE = Language(ts_java.language())
parser = Parser(JAVA_LANGUAGE)
query = JAVA_LANGUAGE.query("(method_declaration) @method")

code = b"class A { void foo() {} }"
tree = parser.parse(code)

print("Matches:")
for match in query.matches(tree.root_node):
    print(match)
