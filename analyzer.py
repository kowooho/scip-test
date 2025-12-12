import os
import zipfile
import tempfile
import json
from typing import List, Dict, Any, Optional
import tree_sitter_java as ts_java
import tree_sitter_typescript as ts_typescript
from tree_sitter import Language, Parser
from openai import OpenAI

class CodeAnalyzer:
    def __init__(self, llm_base_url: str = "http://localhost:11434/v1", llm_api_key: str = "ollama", model_name: str = "llama3.1"):
        self.JAVA_LANGUAGE = Language(ts_java.language())
        self.TYPESCRIPT_LANGUAGE = Language(ts_typescript.language_typescript())
        self.TSX_LANGUAGE = Language(ts_typescript.language_tsx())
        
        self.parser = Parser()
        self.client = OpenAI(base_url=llm_base_url, api_key=llm_api_key)
        self.model_name = model_name

    def analyze_zip(self, zip_path: str):
        with tempfile.TemporaryDirectory() as temp_dir:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            for root, _, files in os.walk(temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, temp_dir)
                    
                    if file.endswith(".java"):
                        yield from self.analyze_file(file_path, relative_path, "java")
                    elif file.endswith(".ts"):
                        yield from self.analyze_file(file_path, relative_path, "typescript")
                    elif file.endswith(".tsx"):
                        yield from self.analyze_file(file_path, relative_path, "tsx")
                    elif file.endswith(".js"):
                        yield from self.analyze_file(file_path, relative_path, "typescript")
                    elif file.endswith(".jsx"):
                        yield from self.analyze_file(file_path, relative_path, "tsx")

    def analyze_file(self, file_path: str, relative_path: str, lang_type: str) -> List[Dict[str, Any]]:
        with open(file_path, "rb") as f:
            code = f.read()
        
        if lang_type == "java":
            self.parser.language = self.JAVA_LANGUAGE
            tree = self.parser.parse(code)
            return self._extract_java_methods(tree.root_node, code, relative_path)
        elif lang_type == "typescript":
            self.parser.language = self.TYPESCRIPT_LANGUAGE
            tree = self.parser.parse(code)
            return self._extract_ts_methods(tree.root_node, code, relative_path)
        elif lang_type == "tsx":
            self.parser.language = self.TSX_LANGUAGE
            tree = self.parser.parse(code)
            return self._extract_ts_methods(tree.root_node, code, relative_path)
        
        return []

    def _extract_java_methods(self, node, code: bytes, file_path: str) -> List[Dict[str, Any]]:
        methods = []
        
        # Query for method declarations
        query = self.JAVA_LANGUAGE.query("""
            (method_declaration) @method
        """)
        
        # tree-sitter 0.24.0: matches returns [(pattern_index, {name: [nodes]})]
        matches = query.matches(node)
        
        for _, captures in matches:
            for name, nodes in captures.items():
                for node in nodes:
                    method_code_bytes = code[node.start_byte:node.end_byte]
                    method_code = method_code_bytes.decode("utf-8", errors="replace")
                    
                    # Extract name
                    name_node = node.child_by_field_name("name")
                    name = code[name_node.start_byte:name_node.end_byte].decode("utf-8", errors="replace") if name_node else "anonymous"
                    
                    # Extract docstring (comment immediately preceding)
                    docstring = ""
                    prev = node.prev_sibling
                    if prev and prev.type == "block_comment":
                         docstring = code[prev.start_byte:prev.end_byte].decode("utf-8", errors="replace")
                    
                    # Generate description using LLM
                    generated_info = self._generate_llm_description(name, method_code, docstring)
                    
                    methods.append({
                        "name": name,
                        "signature": self._get_first_line(method_code),
                        "code_type": "Method",
                        "docstring": generated_info.get("docstring", docstring), # Use generated if available
                        "line_from": node.start_point[0] + 1,
                        "line_to": node.end_point[0] + 1,
                        "context": {
                            "module": "unknown", # TODO: infer from package
                            "file_path": file_path,
                            "file_name": os.path.basename(file_path),
                            "struct_name": self._find_parent_class(node, code),
                            "snippet": method_code
                        },
                        "text": generated_info.get("text", "")
                    })
            
        return methods

    def _extract_ts_methods(self, node, code: bytes, file_path: str) -> List[Dict[str, Any]]:
        methods = []
        
        # Query for function declarations, method definitions, and arrow functions in variables
        query = self.TYPESCRIPT_LANGUAGE.query("""
            (function_declaration) @func
            (method_definition) @method
            (public_field_definition value: (arrow_function)) @arrow_method
            (variable_declarator value: (arrow_function)) @arrow_var
            (variable_declarator value: (function_expression)) @func_var
        """)
        
        matches = query.matches(node)
        
        for _, captures in matches:
            for capture_name, nodes in captures.items():
                for node in nodes:
                    # Strict type check to avoid garbage matches (e.g. string literals)
                    if node.type not in ["function_declaration", "method_definition", "public_field_definition", "variable_declarator"]:
                        continue

                    method_code_bytes = code[node.start_byte:node.end_byte]
                    method_code = method_code_bytes.decode("utf-8", errors="replace")
                    
                    name = "anonymous"
                    name_node = node.child_by_field_name("name")
                    if name_node:
                        name = code[name_node.start_byte:name_node.end_byte].decode("utf-8", errors="replace")
                    
                    # Skip if name is still anonymous and it's a variable declarator (shouldn't happen if logic is correct)
                    # or if the code is suspiciously short (garbage collection)
                    if len(method_code) < 10:
                        continue

                    # Extract docstring (comment immediately preceding)
                    docstring = ""
                    # Tree-sitter doesn't always attach comments as siblings in a simple way, 
                    # but usually they are previous named siblings or extras.
                    # Simplified check:
                    prev = node.prev_named_sibling
                    if prev and prev.type == "comment":
                         docstring = code[prev.start_byte:prev.end_byte].decode("utf-8", errors="replace")

                    generated_info = self._generate_llm_description(name, method_code, docstring)

                    methods.append({
                        "name": name,
                        "signature": self._get_first_line(method_code),
                        "code_type": "Method",
                        "docstring": generated_info.get("docstring", docstring),
                        "line_from": node.start_point[0] + 1,
                        "line_to": node.end_point[0] + 1,
                        "context": {
                            "module": "unknown",
                            "file_path": file_path,
                            "file_name": os.path.basename(file_path),
                            "struct_name": self._find_parent_class(node, code),
                            "snippet": method_code
                        },
                        "text": generated_info.get("text", "")
                    })
            
        return methods

    def _find_parent_class(self, node, code: bytes):
        curr = node.parent
        while curr:
            if curr.type == "class_declaration":
                name_node = curr.child_by_field_name("name")
                if name_node:
                    return code[name_node.start_byte:name_node.end_byte].decode("utf-8", errors="replace")
            curr = curr.parent
        return "Global"

    def _get_first_line(self, text: str) -> str:
        return text.split('\n')[0].strip()

    def _generate_llm_description(self, name: str, code: str, existing_doc: str) -> Dict[str, str]:
        prompt = f"""
        Analyze the following code method and generate a Korean docstring and a detailed description text for RAG.
        
        Method Name: {name}
        Existing Docstring: {existing_doc}
        Code:
        {code[:2000]} 
        
        Output JSON format:
        {{
            "docstring": "Korean summary of what the method does.",
            "text": "Detailed Korean description including method name, parameters, return value, and logic flow."
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a helpful code assistant. Output only JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            print(f"LLM generation failed for {name}: {e}")
            return {
                "docstring": existing_doc if existing_doc else "No description available.",
                "text": f"Method {name} defined in code."
            }

if __name__ == "__main__":
    # Test run
    analyzer = CodeAnalyzer()
    # print(analyzer.analyze_zip("test.zip"))
