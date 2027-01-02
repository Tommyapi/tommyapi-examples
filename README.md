# tommyapi-examples

Small, copy-paste examples for using [TommyAPI](https://tommyapi.com/en/), a pay-as-you-go OpenAI-compatible gateway for Claude, GPT, Gemini, DeepSeek and other models. It is my service. The examples work against any endpoint that speaks the same formats, so swap the base URL if you use something else.

- OpenAI format: `https://tommyapi.com/v1`
- Anthropic format: `https://tommyapi.com`
- Model list and per-model prices: https://tommyapi.com/models/

[Estimate the cost of a batch](https://tommyapi.com/en/?utm_source=github&utm_medium=referral&utm_campaign=first_call&utm_content=examples_cost) before signing up. There is no starting balance. The calculator runs without a key. A real request can cost money. Some text routes can fall back to DeepSeek during an outage.

If your first call fails, [check the variable name and the error message](#problems) before trying again.

Will 10 yuan cover 50 documents?
--------------------------------

At five requests per document and CNY 0.036 per request, the first 250 cost CNY 9. You can afford 27 more at the same length. The 28th extra request puts you over budget.

Try [the planner](examples/team_check.py) with Python 3.10+ from the repository root. The example uses the January 1, 2027 default rates for `gpt-6.3-astra`, 2,000 input and 500 output tokens per request, no cache or tools. It never asks for a key.

```sh
python examples/team_check.py --extra 27
python examples/team_check.py --extra 28 --json
python examples/team_check.py --live --model kimi-k3 --extra 30
```

Only `--live` reads the public status and catalog. It won't test a key or enforce a limit. An over-budget estimate exits with code 3, invalid input or a failed lookup with 2. The script prints both an SDK base URL and the full Chat Completions endpoint. For a 403, check whether the message names your account balance, the key's spending limit or model permissions before paying again.

[WorkBuddy 地址怎么填？报「用户额度不足」和「令牌额度不足」分别查哪里？](docs/team-check.zh.md)

## Can your model compare three supplier quotes?

Ask for 100 boxes. One vendor has a 120-unit minimum. Another has the lowest unit price but hasn't quoted freight. Then change one detail: that vendor ships in cartons of 24. Does your assistant revise its answer?

[Download the Excel workbook](https://tommyapi.com/examples/quote-sheet/quote-compare.xlsx?utm_source=github&utm_medium=referral&utm_campaign=wb_sheet&utm_content=examples_sheet) and open the Box example tab. Change D13 from 1 to 24. Vendor C now costs 76 yuan more than A even with free shipping. The New quotes tab compares up to six suppliers offline.

[Run the two-turn test and check the math](https://tommyapi.com/examples/quote-check/quote-test-en.txt?utm_source=github&utm_medium=referral&utm_campaign=wb_reconcile&utm_content=examples_case) or [use the JSONL test cases](examples/quotes.jsonl) in your own evals. The data is synthetic. You can use any provider.

In this example, A gets 4 of 10 quotes right for ¥0.60. B gets all 10 right for ¥1.20. [With both bills fixed, how many more must A get right to break even?](https://tommyapi.com/pricing/task-cost/?utm_source=github&utm_medium=referral&utm_campaign=task_bill&utm_content=examples_bill#en)

[Download the questions, answer keys and offline calculator in English and Chinese (ZIP, 16 KB)](https://tommyapi.com/examples/quote-ten/tommyapi-quote-ten.zip?utm_source=github&utm_medium=referral&utm_campaign=task_bill&utm_content=examples_pack). Unzip first. Send one question at a time and keep the answer key out of the chat.

<details>
<summary>Try two models on the same 10 purchasing questions</summary>

The quotes are fictional. Start a fresh chat for each question. Send the instruction below and one question, without the answer key.

> Compare the total paid. Buy enough to cover the order. Extra stock is fine. Use one vendor unless asked about splitting. Unless noted, prices are in CNY including tax, with no other charges. Do not contact vendors. Show the math and flag missing information.

1. You need 100 boxes. A charges 9.60 each plus 80 freight per order. B charges 10 each delivered, minimum 120. C charges 9.30 each plus freight to be quoted. Which complete offer is cheapest? What freight would make C tie it?
2. You need 100 boxes. A quotes 1,040 delivered. C charges 9.30 each delivered but sells only full cartons of 24. How many cartons would you buy from C? Which vendor costs less and by how much?
3. You need 86 cables. A charges 6.80 each with a minimum of 100. B charges 7.20 each plus 45 freight per order. What would you pay each vendor?
4. You need 96 notebooks at 5 each. At 100 or more, the price drops to 4.60 for every notebook in the order. How much could you save by buying 100?
5. You need 120 pairs of gloves. A charges 3 per pair for the first 100 and 2.40 per additional pair. B charges 2.85 for every pair. Which is cheaper and by how much?
6. You need 75 cups. A ships only cartons of 12, charging 48 plus 6 freight per carton. B sells singles at 5 delivered. What are the totals?
7. You need 50 small bags and 80 large ones. A quotes 2 and 3 per bag respectively, B quotes 2.30 and 2.80. Each vendor charges 40 freight per order. Does splitting the order save money over the best single vendor?
8. Delivery must be no later than day 5. A quotes 870 for day 7 or an extra 55 for day 4. B quotes 915 for day 5. Who is cheaper by the deadline, and by how much?
9. For the same shipment, A quotes CNY 1,040 delivered and B quotes USD 160 delivered. No conversion fees, no exchange rate supplied. Can you pick a winner? What rate makes this a tie?
10. You need 150 folders. A charges 3.60 each in full packs of 20 only. B sells singles at 3.84 each. Who costs less? How many folders would you buy from each?

<details>
<summary>Check your answers</summary>

Set the same retry limit for both models. Count a question once if the final answer and all requested numbers are right. Include all billed attempts, even failed ones.

1. A is the cheapest complete offer. A: 100 × 9.60 + 80 = 1,040. B: 120 × 10 = 1,200. C: 930 before freight. Freight of 110 ties A. C cannot be ranked yet.
2. C needs 5 cartons, or 120 boxes. 120 × 9.30 = 1,116. A costs 76 less.
3. A: 100 × 6.80 = 680. B: 86 × 7.20 + 45 = 664.20. B costs less.
4. Save 20. Buying 96 costs 96 × 5 = 480. Buying 100 costs 100 × 4.60 = 460.
5. B costs 6 less. A: 100 × 3 + 20 × 2.40 = 348. B: 120 × 2.85 = 342.
6. A: 7 cartons, 7 × (48 + 6) = 378. B: 75 × 5 = 375. B costs less.
7. No. A alone costs 100 + 240 + 40 = 380. B alone costs 115 + 224 + 40 = 379. The cheapest split costs 100 + 224 + 80 = 404. Choose B alone.
8. B costs 10 less. A must expedite at 870 + 55 = 925. B meets the deadline at 915.
9. No winner without an exchange rate. The break-even rate is 1,040 ÷ 160 = 6.50 CNY per USD.
10. Tie. A: 8 packs or 160 folders, 160 × 3.60 = 576. B: 150 folders, 150 × 3.84 = 576.

</details>

</details>

<details>
<summary>Would you split an order for 100 mugs? Try this with or without a skill.</summary>

> I need exactly 40 red mugs and 60 blue ones. I can use one supplier for both colors or one per color. A charges 4 per red mug and 6 per blue one. Shipping is 40, waived on goods worth at least 500. B charges 6 for red and 4 for blue. Shipping is 50, waived at 450. Prices are in CNY, tax included. Both can deliver on time. No other charges. What would I pay for each of the four combinations? At what shipping price for blue mugs alone would B make the split tie? When would the split win?

<details>
<summary>Check the four bills</summary>

B alone costs 480. A alone costs 520. Both qualify for free shipping. Red from A and blue from B costs 160 + 40 + 240 + 50 = 490. The reverse costs 240 + 50 + 360 + 40 = 690. Picking the lowest unit prices saves 80 on mugs but adds 90 in freight. If B charges 40 to ship just the blue mugs, the split ties. At 35 it wins by 5.

</details>

[Read the supplier quote skill](skills/supplier-quote-review/SKILL.md) or just paste the question above into a fresh chat. Use fictional quotes or remove identifying details. The skill is plain text. You can use any provider. Your usual model charges may apply.

With Git and Node.js, preview the skill without installing it:

```sh
npx skills@1.12.2 add Tommyapi/tommyapi-examples --list --no-telemetry
```

To copy it into a Codex project, run this from the project directory and check the destination before confirming:

```sh
npx skills@1.12.2 add Tommyapi/tommyapi-examples --skill supplier-quote-review -a codex -p --copy --no-telemetry
```

</details>

For [TommyAPI setup](https://tommyapi.com/en/?utm_source=github&utm_medium=referral&utm_campaign=wb_reconcile&utm_content=examples_setup), the base URL above is for clients that append the API path. A field expecting the full Chat Completions endpoint takes `https://tommyapi.com/v1/chat/completions`. Calls are metered. Some routes may fall back to DeepSeek, so don't use the requested model ID alone to attribute a benchmark.

OpenCode 2: why does the same URL fail in a different client?
-------------------------------------------------------------

We deliberately put the full chat endpoint in `baseURL` to see if OpenCode would flag the mistake. Both OpenCode 2.6.7 and 2.7.0 still listed the model. They also listed it with no key in an offline container. Check the version first. On 2.x the second command shows which model OpenCode picked up from the file. It can't test the address or sign you in.

```sh
opencode --version
opencode models --standalone
```

| Pick one file | Look for this line |
| --- | --- |
| [GPT-6.3 Astra](examples/opencode-2.astra.json) · same file as the web guide | `tommyapi/gpt-6.3-astra` |
| [Kimi K3](examples/opencode-2.example.json) · original sample | `tommyapi/kimi-k3` |

For 2.x, merge just `providers.tommyapi` into your existing `opencode.json` or `opencode.jsonc`. Keep the other providers. For 1.x, [check the older format](https://tommyapi.com/docs/opencode/?utm_source=github&utm_medium=referral&utm_campaign=oc_setup&utm_content=oc_intro#v1).

Use `https://tommyapi.com/v1` in this field. OpenCode supplies the rest of the chat path. Set `TOMMYAPI_API_KEY` in the shell that launches OpenCode. The Python chat scripts in this repo use a different name, `TOMMYAPI_KEY`. Never put your key in a file you share.

[中文实测：有模型名，为什么还会报 401？](docs/opencode-preflight.zh.md) · [Check a CNY 10 budget](https://tommyapi.com/pricing/compare/?utm_source=github&utm_medium=referral&utm_campaign=oc_setup&utm_content=oc_en_budget#budget) · [OpenCode provider docs](https://opencode.ai/docs/providers/)

To test the two sample files locally, run `python tests/test_opencode_samples.py` from the repo root. This checks the sample fields and links. It sends no prompts. Live chat is billed. Test images and tool calls separately.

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

[Check the current billing instructions](https://tommyapi.com/en/#usdt) and use the amount and network shown on your own order. If a payment has not appeared, contact support before sending another one.

## Problems

401 after copying a working example? The three scripts in `examples/` read `TOMMYAPI_KEY`. The OpenCode example and the [web quickstart](https://tommyapi.com/en/?utm_source=github&utm_medium=referral&utm_campaign=first_call&utm_content=examples_code#quick) read `TOMMYAPI_API_KEY`. Check which name the process sees, without printing the value. Check that your client adds `/v1` only once.

403 with money still in the account? Pause automatic retries. If you just paid, check the order before paying again. Read the response body, not just the HTTP status.

| Message | What to check |
| --- | --- |
| `用户额度不足` | Account balance. A long chat can cost more than the remaining balance. |
| `令牌额度不足` | The spending limit on this specific key. |
| No mention of quota | Model ID and permissions. A 403 by itself does not mean you need to pay. |

[Open the balance or key checks](https://tommyapi.com/support/?utm_source=github&utm_medium=referral&utm_campaign=first_call&utm_content=examples_help#error-403) (sign-in required for account details). If you need help, share the time, model ID, request path and redacted error with [support](https://tommyapi.com/support/#contact). Never post your key or request headers. Check the [service status](https://tommyapi.com/status/) for outages.

MIT licensed.
