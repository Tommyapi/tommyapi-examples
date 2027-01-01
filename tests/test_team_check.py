"""No network, key, client profile or payment required."""
import contextlib
import importlib.util
import io
import json
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal as D
from pathlib import Path
from unittest.mock import patch

script = Path(__file__).resolve().parents[1] / "examples" / "team_check.py"
spec = importlib.util.spec_from_file_location("team_check", script)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

NOW = datetime(2027, 1, 1, tzinfo=timezone.utc)
MODEL = "gpt-6.3-astra"


def catalog():
    return {
        "generated_at": NOW.isoformat(), "currency": "CNY", "group": "default",
        "models": [{
            "id": MODEL, "kind": "text", "availability": "available",
            "pricing": {
                "mode": "tokens", "currency": "CNY", "group": "default",
                "input_per_million": D("8"), "output_per_million": 40,
            },
        }],
    }


def invoke(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = check.main(args + ["--json"])
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


class TeamCheckTests(unittest.TestCase):
    def setUp(self):
        guard = patch.object(check.http.client, "HTTPSConnection", side_effect=AssertionError("no network"))
        self.guard = guard.start()
        self.addCleanup(guard.stop)

    def run_plan(self, *args, code=0):
        exit_code, text, err = invoke(list(args))
        self.assertEqual(exit_code, code, err)
        self.assertFalse(err)
        return json.loads(text)

    def test_sample_is_offline(self):
        r = self.run_plan()
        self.assertEqual(r["mode"], "dated-example")
        self.assertFalse(r["account_checked"] or r["model_call_sent"])
        self.assertEqual(r["requests"], 250)
        self.assertEqual(r["total_cny"], "9")
        self.assertEqual(r["requests_in_budget"], 277)
        self.assertEqual(r["whole_tasks_without_extras"], 55)
        self.assertEqual(r["remaining_requests"], 27)
        self.guard.assert_not_called()

    def test_last_request_inside_budget(self):
        r = self.run_plan("--extra", "27")
        self.assertEqual(r["total_cny"], "9.972")
        self.assertEqual(r["remaining_requests"], 0)

    def test_first_request_over_budget(self):
        r = self.run_plan("--extra", "28", code=3)
        self.assertEqual(r["budget_left_cny"], "-0.008")
        self.assertTrue(r["over_budget"])

    def test_extra_applies_to_entire_batch(self):
        r = self.run_plan("--extra", "30", code=3)
        self.assertEqual((r["total_requests"], r["total_cny"]), (280, "10.08"))
        self.assertEqual(r["extra_cny"], "1.08")

    def test_exact_limit_and_zero(self):
        self.assertEqual(self.run_plan("--budget", "9.00")["budget_left_cny"], "0")
        self.assertEqual(self.run_plan("--budget", "0", code=3)["requests_in_budget"], 0)

    def test_small_price_keeps_precision(self):
        r = self.run_plan("--model", "deepseek-v4.1-flash", "--tasks", "1", "--per-task", "1")
        self.assertEqual(r["total_cny"], "0.000637")

    def test_other_model(self):
        self.assertEqual(self.run_plan("--model", "kimi-k3")["total_cny"], "3.375")

    def test_invalid_numbers(self):
        for a in (["--budget", "-1"], ["--input", "NaN"], ["--budget", "1.001"],
                  ["--input", "0", "--output", "0"], ["--tasks", "0"], ["--per-task", "0"],
                  ["--extra", "3.5"], ["--extra", "1000000"], ["--budget", "1e6"]):
            with self.subTest(a=a):
                self.assertEqual(invoke(a + ["--live"])[0], 2)
        self.guard.assert_not_called()

    def test_address_is_not_a_url_parameter(self):
        secret = "not-a-real-key"
        code, out, err = invoke(["--site", secret, "--live"])
        self.assertEqual(code, 2)
        self.assertNotIn(secret, out + err)
        self.guard.assert_not_called()

    def test_input_and_account_errors_have_different_advice(self):
        rows = [self.run_plan("--issue", issue) for issue in check.ISSUES]
        self.assertEqual(len(set(r["check"] for r in rows)), len(check.ISSUES))
        self.assertIn("account balance", self.run_plan("--issue", "account")["check"])
        self.assertIn("spending limit", self.run_plan("--issue", "limit")["check"])
        self.assertEqual(invoke(["--issue", "403", "--live"])[0], 2)

    def test_three_sites_two_distinct_fields(self):
        for label, host in check.SITES.items():
            r = self.run_plan("--site", label)
            self.assertEqual(r["base_url"], "https://" + host + "/v1")
            self.assertEqual(r["chat_endpoint"], r["base_url"] + "/chat/completions")

    def test_status_failure_does_not_quote(self):
        with patch.object(check, "read_public", return_value={"success": False}) as req:
            code, text, _ = invoke(["--live"])
            self.assertEqual((code, text), (2, ""))
            self.assertEqual(req.call_count, 1)

    def test_live_uses_catalog_not_example(self):
        data = catalog()
        data["generated_at"] = datetime.now(timezone.utc).isoformat()
        data["models"][0]["pricing"]["input_per_million"] = 3
        with patch.object(check, "read_public", side_effect=[{"success": True}, data]) as req:
            r = self.run_plan("--live")
            self.assertEqual(r["total_cny"], "6.5")
            self.assertEqual([x.args[1] for x in req.call_args_list], ["/api/status", "/catalog.json"])

    def test_no_redirect_or_post(self):
        with patch.object(check.http.client, "HTTPSConnection") as conn:
            con = conn.return_value
            con.getresponse.return_value.status = 302
            with self.assertRaises(check.CheckError):
                check.read_public("tommyapi.com", "/api/status")
            self.assertEqual(con.request.call_count, 1)
            self.assertEqual(con.request.call_args.args, ("GET", "/api/status"))
            self.assertNotIn("Authorization", con.request.call_args.kwargs["headers"])
            con.close.assert_called_once()

    def test_refuses_nonpublic_paths(self):
        for host, path in [("elsewhere.invalid", "/catalog.json"), ("tommyapi.com", "/v1/chat/completions")]:
            with self.assertRaises(check.CheckError):
                check.read_public(host, path)
        self.guard.assert_not_called()

    def test_rejects_bad_times(self):
        for value in ["invalid", "2027-01-01", (NOW - timedelta(days=2)).isoformat(), (NOW + timedelta(hours=1)).isoformat()]:
            with self.assertRaises(check.CheckError):
                check.select_prices(dict(catalog(), generated_at=value), MODEL, NOW)

    def test_invalid_price(self):
        for value in (False, "3", 0, -1, D("NaN"), D("Infinity"), None):
            data = catalog()
            data["models"][0]["pricing"]["input_per_million"] = value
            with self.assertRaises(check.CheckError):
                check.select_prices(data, MODEL, NOW)

    def test_unavailable_media_tier_or_wrong_group(self):
        for field, value in (("availability", "down"), ("kind", "image"), ("id", "other")):
            data = catalog()
            data["models"][0][field] = value
            with self.assertRaises(check.CheckError):
                check.select_prices(data, MODEL, NOW)
        for field, value in (("mode", "per_image"), ("tiers", []), ("group", "other"), ("currency", "USD")):
            data = catalog()
            data["models"][0]["pricing"][field] = value
            with self.assertRaises(check.CheckError):
                check.select_prices(data, MODEL, NOW)

    def test_ambiguous_model(self):
        data = catalog()
        data["models"] *= 2
        with self.assertRaises(check.CheckError):
            check.select_prices(data, MODEL, NOW)


if __name__ == "__main__":
    unittest.main()
