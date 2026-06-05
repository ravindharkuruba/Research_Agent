import requests

print("Testing all possible URLs...\n")

urls = [
    "http://localhost:7139/ollama/v1/chat/completions",
    "http://localhost:7139/openai/v1/chat/completions",
    "http://localhost:7139/api/chat",
    "http://localhost:7139/ollama/api/chat",
    "http://localhost:7139/openai/api/v1/chat/completions",
]

for url in urls:
    try:
        response = requests.post(
            url,
            json={
                "model": "llama3.2:latest",
                "messages": [{"role": "user", "content": "hi"}]
            },
            timeout=5
        )
        print(f"✅ WORKS: {url} → {response.status_code}")
    except Exception as e:
        print(f"❌ FAILED: {url} → {e}")
