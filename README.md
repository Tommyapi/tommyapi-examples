# tommyapi-examples

Small, copy-paste examples for using [TommyAPI](https://tommyapi.com/en/), a pay-as-you-go OpenAI-compatible gateway for Claude, GPT, Gemini, DeepSeek and other models. It is my service. The examples work against any endpoint that speaks the same formats, so swap the base URL if you use something else.

- OpenAI format: `https://tommyapi.com/v1`
- Anthropic format: `https://tommyapi.com`
- Model list and per-model prices: https://tommyapi.com/models/

## Can your model compare three supplier quotes?

Ask for 100 boxes. One vendor has a 120-unit minimum. Another has the lowest unit price but hasn't quoted freight. Then change one detail: that vendor ships in cartons of 24. Does your assistant revise its answer?

[Download the Excel workbook](https://tommyapi.com/examples/quote-sheet/quote-compare.xlsx?utm_source=github&utm_medium=referral&utm_campaign=wb_sheet&utm_content=examples_sheet) and open the Box example tab. Change D13 from 1 to 24. Vendor C now costs 76 yuan more than A even with free shipping. The New quotes tab compares up to six suppliers offline.

[Run the two-turn test and check the math](https://tommyapi.com/examples/quote-check/quote-test-en.txt?utm_source=github&utm_medium=referral&utm_campaign=wb_reconcile&utm_content=examples_case) or [use the JSONL test cases](examples/quotes.jsonl) in your own evals. The data is synthetic. You can use any provider.

For [TommyAPI setup](https://tommyapi.com/en/?utm_source=github&utm_medium=referral&utm_campaign=wb_reconcile&utm_content=examples_setup), the base URL above is for clients that append the API path. A field expecting the full Chat Completions endpoint takes `https://tommyapi.com/v1/chat/completions`. Calls are metered. Some routes may fall back to DeepSeek, so don't use the requested model ID alone to attribute a benchmark.

## OpenCode 2: why does the same URL fail in a different client?

A field labeled **full endpoint** may need `/v1/chat/completions`. In this [OpenCode 2 example](examples/opencode-2.example.json), `baseURL` stops at `https://tommyapi.com/v1`. The client adds the rest.

Run `opencode --version` first. Version 2 uses `providers` (plural). For 1.x, [compare the two formats](https://tommyapi.com/docs/opencode/?utm_source=github&utm_medium=referral&utm_campaign=ta_dec27&utm_content=gh_examples_oc) before copying any settings.

1. Merge the `tommyapi` entry into `providers` in your existing `opencode.json` or `opencode.jsonc`. Keep any other providers.
2. Set `TOMMYAPI_API_KEY` in the environment that launches OpenCode. Keep the key out of the file and out of Git.
3. Restart OpenCode and look for **TommyAPI → Kimi K3** in `/models`. A listing alone doesn't confirm that a request will succeed.

The sample passes [OpenCode's JSON schema](https://opencode.ai/config.json). It's for text chat. Check [Kimi K3 rates](https://tommyapi.com/model/kimi-k3/?utm_source=github&utm_medium=referral&utm_campaign=ta_dec27&utm_content=gh_examples_price) before sending a message. Use a separate test to check image input or tool calls.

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
