#!/bin/sh
curl -sS https://tommyapi.com/v1/chat/completions \
  -H "Authorization: Bearer $TOMMYAPI_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"deepseek-v4.1-flash","messages":[{"role":"user","content":"Hello"}]}'
