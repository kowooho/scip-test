import tree_sitter_java as ts_java
from tree_sitter import Language, Parser

JAVA_LANGUAGE = Language(ts_java.language())
parser = Parser(JAVA_LANGUAGE)
query = JAVA_LANGUAGE.query("(method_declaration) @method")

code = b"class A { void foo() {} }"
tree = parser.parse(code)

captures = query.captures(tree.root_node)
for i, capture in enumerate(captures):
    print(f"Capture {i}: {capture}")
    print(f"Type: {type(capture)}")
    if isinstance(capture, tuple):
        print(f"Item 0 type: {type(capture[0])}")
        print(f"Item 1 type: {type(capture[1])}")
    else:
        print("Not a tuple")
