"""Run from a checkout with Python 3.10+. Only the two public samples are read."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = {
    "opencode-2.astra.json": ("gpt-6.3-astra", "GPT-6.3 Astra"),
    "opencode-2.example.json": ("kimi-k3", "Kimi K3"),
}


def read_samples():
    for name, (model, label) in SAMPLES.items():
        data = (ROOT / "examples" / name).read_text(encoding="utf-8")
        yield name, model, label, json.loads(data)


class OpenCodeSamples(unittest.TestCase):
    def test_v2_shape(self):
        for name, _, _, data in read_samples():
            with self.subTest(name=name):
                self.assertEqual(set(data), {"$schema", "providers"})
                self.assertEqual(data["$schema"], "https://opencode.ai/config.json")
                self.assertEqual(set(data["providers"]), {"tommyapi"})

    def test_provider_and_environment(self):
        for name, _, _, data in read_samples():
            with self.subTest(name=name):
                provider = data["providers"]["tommyapi"]
                self.assertEqual(set(provider), {"package", "name", "settings", "models", "env"})
                self.assertEqual(provider["name"], "TommyAPI")
                self.assertEqual(provider["package"], "@opencode/ai/providers/openai-compatible")
                self.assertEqual(provider["env"], ["TOMMYAPI_API_KEY"])

    def test_base_not_full_chat_endpoint(self):
        for name, _, _, data in read_samples():
            with self.subTest(name=name):
                options = data["providers"]["tommyapi"]["settings"]
                self.assertEqual(options, {"baseURL": "https://tommyapi.com/v1"})

    def test_one_named_model_per_example(self):
        for name, model, label, data in read_samples():
            with self.subTest(name=name):
                models = data["providers"]["tommyapi"]["models"]
                self.assertEqual(models, {model: {"name": label}})

    def test_readme_and_chinese_guide_point_to_both(self):
        for page in ("README.md", "docs/opencode-preflight.zh.md"):
            content = (ROOT / page).read_text(encoding="utf-8")
            for name, model, label, _ in read_samples():
                with self.subTest(page=page, name=name):
                    self.assertIn("examples/" + name + ")", content)
                    self.assertIn(label, content)
                    self.assertIn(model, content)


if __name__ == "__main__":
    unittest.main()
