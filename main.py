import argparse
import json
import os
from analyzer import CodeAnalyzer

def main():
    parser = argparse.ArgumentParser(description="RAG Data Generator for Codebase")
    parser.add_argument("--input", required=True, help="Path to the input zip file")
    parser.add_argument("--output", required=True, help="Path to the output JSON file")
    parser.add_argument("--llm-url", default="https://0v4cp05jh80yja-8000.proxy.runpod.net/v1", help="Base URL for LLM API")
    parser.add_argument("--api-key", default="EMPTY", help="API Key for LLM (use 'EMPTY' for vLLM if no auth)")
    parser.add_argument("--model", default="/workspace/qwen3-30b-int4_coder", help="Model name to use (e.g., meta-llama/Meta-Llama-3-8B-Instruct)")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"Error: Input file {args.input} does not exist.")
        return

    print(f"Analyzing {args.input}...")
    analyzer = CodeAnalyzer(llm_base_url=args.llm_url, llm_api_key=args.api_key, model_name=args.model)
    
    try:
        # Stream output to file
        with open(args.output, "w", encoding="utf-8") as f:
            f.write("[\n")
            
            count = 0
            for item in analyzer.analyze_zip(args.input):
                item["index"] = count
                
                if count > 0:
                    f.write(",\n")
                
                json.dump(item, f, indent=4, ensure_ascii=False)
                f.flush() # Ensure data is written immediately
                
                print(f"Generated item {count}: {item['name']}")
                count += 1
            
            f.write("\n]")
            
        print(f"Successfully generated {count} items to {args.output}")
        
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
