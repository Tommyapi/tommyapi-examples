import os
from openai import OpenAI

client = OpenAI(base_url="https://tommyapi.com/v1", api_key=os.environ["TOMMYAPI_KEY"])
stream = client.chat.completions.create(
    model=os.environ.get("MODEL", "deepseek-v4.1-flash"),
    messages=[{"role": "user", "content": "Count from one to five"}],
    stream=True,
)
for chunk in stream:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
print()
