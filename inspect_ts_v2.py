import tree_sitter_java as ts_java
from tree_sitter import Language, Parser

JAVA_LANGUAGE = Language(ts_java.language())
parser = Parser(JAVA_LANGUAGE)
query = JAVA_LANGUAGE.query("(method_declaration) @method")

print("Type:", type(query))
attrs = dir(query)
print("Attributes:", attrs)

if 'matches' in attrs:
    print("matches exists")
else:
    print("matches DOES NOT exist")

if 'captures' in attrs:
    print("captures exists")
else:
    print("captures DOES NOT exist")
