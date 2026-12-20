import time
from ollama import Client

client = Client(host="http://127.0.0.1:11434")

MODEL = "qwen3:8b"

def test_llm_connection():
    start_time = time.perf_counter()

    try:
        response = client.chat(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Act as a supply chain business analyst. "
                        "Explain inventory stockout risk in 50 words."
                    )
                }
            ],
            think=False
        )

        elapsed_time = time.perf_counter() - start_time

        print("LLM connection successful!")
        print(f"Model: {MODEL}")
        print(f"Response time: {elapsed_time:.2f} seconds")
        print("\nAI Response:")
        print(response.message.content)

    except Exception as error:
        print(f"LLM connection failed: {error}")
        raise


if __name__ == "__main__":
    test_llm_connection()