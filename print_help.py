import tree_sitter
print("Help for QueryCursor:")
try:
    help(tree_sitter.QueryCursor)
except Exception as e:
    print(e)

print("\nHelp for Query:")
try:
    help(tree_sitter.Query)
except Exception as e:
    print(e)
