from openai import OpenAI
import sys

# Configuration
BASE_URL = "https://0v4cp05jh80yja-8000.proxy.runpod.net/v1"
API_KEY = "EMPTY"
MODEL_NAME = "/workspace/qwen3-30b-int4_coder"

def test_connection():
    print(f"Testing connection to {BASE_URL}...")
    client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

    try:
        # 1. List Models
        print("\n1. Listing available models...")
        models = client.models.list()
        available_models = [m.id for m in models.data]
        print(f"Available models: {available_models}")
        
        if MODEL_NAME not in available_models:
            print(f"WARNING: Configured model '{MODEL_NAME}' not found in list.")
            print(f"Using first available model: {available_models[0]}")
            target_model = available_models[0]
        else:
            print(f"Model '{MODEL_NAME}' found.")
            target_model = MODEL_NAME

        # 2. Test Completion
        print(f"\n2. Testing completion with model '{target_model}'...")
        response = client.chat.completions.create(
            model=target_model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'Hello, World!' in Korean."}
            ],
            max_tokens=50
        )
        
        print("Response:")
        print(response.choices[0].message.content)
        print("\nSUCCESS: Connection and generation verified.")

    except Exception as e:
        print(f"\nERROR: Connection failed.")
        print(e)
        sys.exit(1)

if __name__ == "__main__":
    test_connection()
