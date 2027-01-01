"""Plan a text batch without a key or a model call. Python 3.10+, standard library."""
import argparse
import http.client
import json
import re
import sys
from datetime import datetime, timezone
from decimal import Decimal

SITES = {"main": "tommyapi.com", "cn": "cn.tommyapi.com", "sg": "sg.tommyapi.com"}
EXAMPLE_TIME = "2027-01-01T18:00:03.654232+00:00"
# The worked example is not a fallback for a failed lookup.
EXAMPLE = {
    "gpt-6.3-astra": ("8", "40"),
    "deepseek-v4.1-flash": ("0.182", "0.546"),
    "kimi-k3": ("3", "15"),
}
ISSUES = {
    "401": "Check which variable the client reads and which service issued the key. Never paste it here.",
    "403": "Pause retries. Check the exact error in your client: account, key limit, or model permission?",
    "account": "用户额度不足: check account balance and order status. Do not pay twice.",
    "limit": "令牌额度不足: check the spending limit for that key. A higher limit adds no funds.",
    "permission": "Check the model ID, key restrictions and group permissions. A top-up may not help.",
}


class CheckError(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        # Do not echo invalid arguments: someone might have pasted a key.
        self.exit(2, "Invalid option or number. See --help. Never enter a key here.\n")


def count(text):
    if not re.fullmatch(r"0|[1-9][0-9]{0,5}|1000000", text):
        raise argparse.ArgumentTypeError("Expected an integer from 0 to 1000000.")
    return int(text)


def cny(text):
    if not re.fullmatch(r"(0|[1-9][0-9]{0,6})(\.[0-9]{1,2})?", text):
        raise argparse.ArgumentTypeError("Expected a CNY amount with at most two decimal places.")
    return Decimal(text)


def read_public(host, path):
    if host not in SITES.values() or path not in ("/api/status", "/catalog.json"):
        raise CheckError("Only TommyAPI public status and prices are allowed.")
    con = http.client.HTTPSConnection(host, timeout=10)
    try:
        con.request("GET", path, headers={"Accept": "application/json", "User-Agent": "TommyAPI-TeamCheck/1"})
        response = con.getresponse()
        if response.status != 200:
            raise CheckError(f"Public GET {path}: HTTP {response.status}. No redirects or retries.")
        raw = response.read(4_000_001)
        if len(raw) > 4_000_000:
            raise CheckError("Public response too large.")
        obj = json.loads(raw.decode("utf-8"), parse_float=Decimal)
        if not isinstance(obj, dict):
            raise CheckError("Expected a public JSON object.")
        return obj
    except (OSError, http.client.HTTPException, ValueError, RecursionError) as exc:
        raise CheckError(f"Could not read {path}. Check the network and service status.") from exc
    finally:
        con.close()


def select_prices(catalog, model, now):
    if catalog.get("currency") != "CNY" or catalog.get("group") != "default":
        raise CheckError("Expected the CNY default group.")
    try:
        timestamp = datetime.fromisoformat(catalog["generated_at"].replace("Z", "+00:00"))
        age = (now - timestamp).total_seconds()
    except (AttributeError, KeyError, TypeError, ValueError, OverflowError) as exc:
        raise CheckError("Catalog has no valid timezone-aware date.") from exc
    if not -300 <= age <= 86400:
        raise CheckError("The catalog clock is ahead or more than a day old.")
    models = catalog.get("models")
    if not isinstance(models, list):
        raise CheckError("No public models found.")
    rows = [m for m in models if isinstance(m, dict) and m.get("id") == model]
    if len(rows) != 1 or rows[0].get("availability") != "available" or rows[0].get("kind") != "text":
        raise CheckError("Expected one listed, available text model.")
    p = rows[0].get("pricing")
    if not isinstance(p, dict) or p.get("mode") != "tokens" or p.get("currency") != "CNY" or p.get("group") != "default":
        raise CheckError("Unexpected billing unit. Check the catalog.")
    if any("tier" in k.lower() for k in p):
        raise CheckError("Tiered rates need a per-request calculation. Use the full price calculator.")
    rates = []
    for field in ("input_per_million", "output_per_million"):
        val = p.get(field)
        if type(val) not in (int, Decimal) or not re.fullmatch(r"[0-9]{1,5}(\.[0-9]{1,8})?", str(val)):
            raise CheckError("Price missing or outside this calculator's precision.")
        value = Decimal(val)
        if not 0 < value <= 10000:
            raise CheckError("No usable positive price.")
        rates.append(value)
    return tuple(rates), timestamp.isoformat()


def fmt(value):
    text = format(value, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def estimate(rates, inputs, outputs, tasks, per_task, extra, budget):
    """All calls have the same input and output lengths. No cache reads or writes."""
    if any(type(n) is not int or not 0 <= n <= 1_000_000 for n in (inputs, outputs, tasks, per_task, extra)):
        raise CheckError("Counts must be non-negative integers no greater than 1000000.")
    if not tasks or not per_task or inputs + outputs == 0 or tasks * per_task + extra > 1_000_000:
        raise CheckError("Use 1 to 1000000 total requests and at least one token per request.")
    unit = (inputs * rates[0] + outputs * rates[1]) / 1_000_000
    normal = tasks * per_task
    total = (normal + extra) * unit
    limit = int(budget // unit)
    return {
        "requests": normal, "extra_requests": extra, "total_requests": normal + extra,
        "per_request_cny": fmt(unit), "base_cny": fmt(normal * unit), "extra_cny": fmt(extra * unit),
        "total_cny": fmt(total), "budget_cny": fmt(budget), "budget_left_cny": fmt(budget - total),
        "requests_in_budget": limit, "whole_tasks_without_extras": limit // per_task,
        "extra_requests_in_budget": max(0, limit - normal),
        "remaining_requests": max(0, limit - normal - extra), "over_budget": total > budget,
    }


def main(argv=None):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--live", action="store_true", help="Read only public status and rates via HTTPS.")
    parser.add_argument("--site", choices=SITES, default="main")
    parser.add_argument("--model", choices=EXAMPLE, default="gpt-6.3-astra")
    parser.add_argument("--tasks", type=count, default=50)
    parser.add_argument("--per-task", type=count, default=5, help="Requests per task.")
    parser.add_argument("--extra", type=count, default=0, help="Additional requests across the entire batch.")
    parser.add_argument("--input", type=count, default=2000, help="Input tokens per request.")
    parser.add_argument("--output", type=count, default=500, help="Output tokens per request.")
    parser.add_argument("--budget", type=cny, default=Decimal(10), help="Planning figure, not an account limit.")
    parser.add_argument("--issue", choices=ISSUES, help="Show a troubleshooting tip offline. No log or key needed.")
    parser.add_argument("--json", action="store_true")
    a = parser.parse_args(argv)
    host = SITES[a.site]
    base = f"https://{host}/v1"
    if a.issue:
        if a.live:
            parser.error("Do not mix an offline error explanation with --live.")
        hint = {"issue": a.issue, "check": ISSUES[a.issue], "help": f"https://{host}/support/#error-" + ("401" if a.issue == "401" else "403")}
        print(json.dumps(hint) if a.json else hint["check"] + "\n" + hint["help"])
        return 0
    try:
        args = (a.input, a.output, a.tasks, a.per_task, a.extra, a.budget)
        rates = tuple(Decimal(s) for s in EXAMPLE[a.model])
        timestamp = EXAMPLE_TIME
        plan = estimate(rates, *args)
        if a.live:
            if read_public(host, "/api/status").get("success") is not True:
                raise CheckError("Public status is not ready.")
            rates, timestamp = select_prices(read_public(host, "/catalog.json"), a.model, datetime.now(timezone.utc))
            plan = estimate(rates, *args)
    except CheckError as exc:
        print(json.dumps({"error": str(exc)}) if a.json else str(exc), file=sys.stderr)
        return 2
    info = {
        "mode": "live-public" if a.live else "dated-example", "catalog_time": timestamp,
        "catalog_url": f"https://{host}/catalog.json" if a.live else "https://tommyapi.com/catalog.json",
        "billing_group": "default", "model": a.model, "base_url": base,
        "chat_endpoint": base + "/chat/completions", "input_tokens": a.input, "output_tokens": a.output,
        "tasks": a.tasks, "per_task": a.per_task, "input_cny_per_million": fmt(rates[0]),
        "output_cny_per_million": fmt(rates[1]), "model_call_sent": False, "account_checked": False,
        "scope": "Identical text requests, no cache. Excludes tools and media. Budget is not enforced.", **plan,
    }
    if a.json:
        print(json.dumps(info, indent=2))
    else:
        print(f"{info['mode']} | {timestamp} | {a.model} | CNY, default group")
        print("SDK base URL:", base)
        print("Exact Chat Completions endpoint:", info["chat_endpoint"])
        print(f"Per request: {a.input} input, {a.output} output tokens. CNY {plan['per_request_cny']}.")
        print(f"{a.tasks} x {a.per_task} requests: CNY {plan['base_cny']}. {a.extra} extra: CNY {plan['extra_cny']}.")
        print(f"Total: CNY {plan['total_cny']} / {plan['budget_cny']} | fits {plan['requests_in_budget']} requests.")
        if plan["over_budget"]:
            print("OVER BUDGET by CNY " + fmt(-Decimal(plan["budget_left_cny"])))
        else:
            print(f"Room for {plan['remaining_requests']} more requests after this batch.")
        print(info["scope"], "No account or model tested.")
    return 3 if plan["over_budget"] else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
