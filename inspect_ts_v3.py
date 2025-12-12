import tree_sitter_java as ts_java
from tree_sitter import Language, Parser

JAVA_LANGUAGE = Language(ts_java.language())
query = JAVA_LANGUAGE.query("(method_declaration) @method")

print("Attributes:")
for attr in dir(query):
    print(attr)
