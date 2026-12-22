# tommyapi-examples

Small, copy-paste examples for using [TommyAPI](https://tommyapi.com/en/), a pay-as-you-go OpenAI-compatible gateway for Claude, GPT, Gemini, DeepSeek and other models. It is my service. The examples work against any endpoint that speaks the same formats, so swap the base URL if you use something else.

- OpenAI format: `https://tommyapi.com/v1`
- Anthropic format: `https://tommyapi.com`
- Model list and per-model prices: https://tommyapi.com/models/

## Claude Code

```bash
export ANTHROPIC_BASE_URL="https://tommyapi.com"
export ANTHROPIC_AUTH_TOKEN="sk-YOUR_KEY"
export ANTHROPIC_MODEL="claude-sonnet-5-5"
claude
```

PowerShell: `$env:ANTHROPIC_BASE_URL="https://tommyapi.com"`, and the same for the other two.

## Cursor

Settings, Models, turn on "Override OpenAI Base URL", enter `https://tommyapi.com/v1`, paste the key, add a custom model name (for example `claude-sonnet-5-5`), then press Verify.

## Cline

Provider "OpenAI Compatible", base URL `https://tommyapi.com/v1`, your key, and a model ID from the catalog.

## Scripts

- [`examples/chat.py`](examples/chat.py): OpenAI Python SDK, chat completion
- [`examples/stream.py`](examples/stream.py): streaming
- [`examples/chat.sh`](examples/chat.sh): plain curl

Set `TOMMYAPI_KEY` first. Pick a model from the catalog.

## Topping up with USDT

In the console wallet choose USDT as the payment method. The checkout page shows the exact amount and a receiving address. TRON (TRC-20) is the default, and Ethereum, BNB Chain and Polygon are available through "switch network". Send the exact amount shown including decimals, since that is how the transfer is matched to the order. Credit arrives after on-chain confirmations, usually a few minutes on TRON.

The console shows balances in CNY. 1 USDT buys 6.6 CNY of credit.

## Problems

Upstream models go down now and then. Status is in the catalog, and failed requests are not billed. If a transfer does not show up, email the transaction hash and your account email to 743222251@qq.com.

MIT licensed.
