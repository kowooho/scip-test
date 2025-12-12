import tree_sitter_java as ts_java
from tree_sitter import Language, Parser

JAVA_LANGUAGE = Language(ts_java.language())
parser = Parser(JAVA_LANGUAGE)
query = JAVA_LANGUAGE.query("(method_declaration) @method")

code = b"class A { void foo() {} }"
tree = parser.parse(code)

print("Trying query.matches(node)...")
matches = query.matches(tree.root_node)
print("Matches found:", len(matches))
for i, match in enumerate(matches):
    print(f"Match {i}: {match}")
    print(f"Type: {type(match)}")
    if isinstance(match, tuple):
        print(f"Item 0 type: {type(match[0])}")
        print(f"Item 1 type: {type(match[1])}")
