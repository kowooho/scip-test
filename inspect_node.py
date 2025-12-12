import tree_sitter_java as ts_java
from tree_sitter import Language, Parser

JAVA_LANGUAGE = Language(ts_java.language())
parser = Parser(JAVA_LANGUAGE)
code = b"class A {}"
tree = parser.parse(code)
node = tree.root_node

print("Node attributes:")
for attr in dir(node):
    print(attr)
