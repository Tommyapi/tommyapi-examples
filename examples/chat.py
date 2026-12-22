import os
from openai import OpenAI

client = OpenAI(base_url="https://tommyapi.com/v1", api_key=os.environ["TOMMYAPI_KEY"])
r = client.chat.completions.create(
    model=os.environ.get("MODEL", "deepseek-v4.1-flash"),
    messages=[{"role": "user", "content": "Say hi in five words"}],
)
print(r.choices[0].message.content)
