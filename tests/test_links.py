import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"```.*?```", re.DOTALL)
SKIP_PREFIXES = ("http://", "https://", "mailto:")


def markdown_files() -> list[Path]:
    files = [path for path in ROOT.rglob("*.md") if ".git" not in path.parts]
    return files


class LinkTests(unittest.TestCase):
    def test_relative_links_exist(self) -> None:
        missing: list[str] = []
        for path in markdown_files():
            text = FENCE.sub("", path.read_text(encoding="utf-8"))
            for target in LINK.findall(text):
                if target.startswith(SKIP_PREFIXES) or target.startswith("#"):
                    continue
                relative = target.split("#", 1)[0]
                if not relative:
                    continue
                resolved = (path.parent / relative).resolve()
                if not resolved.exists():
                    missing.append(f"{path.relative_to(ROOT)} -> {target}")
        self.assertEqual(missing, [], "\n".join(missing))

    def test_language_table_matches_files(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("[README.my.md](README.my.md)", readme)
        self.assertTrue((ROOT / "README.my.md").exists())
        self.assertTrue((ROOT / "docs" / "i18n" / "README.md").exists())

    def test_published_payment_addresses(self) -> None:
        tron = "TRuMb8F2DRAnAkkJq28e72SwxSaQjGDNth"
        evm = "0xf8766be6d62f80c7e5f37af4a07f4faca0dac9fe"
        binance = "https://app.binance.com/uni-qr/2VuuSfAT"
        published = (
            ROOT / "PRICING.md",
            ROOT / "README.md",
            ROOT / "README.my.md",
        )
        for path in published:
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count(tron), 1, path.name)
            self.assertEqual(text.count(evm), 2, path.name)
            self.assertEqual(text.count(binance), 1, path.name)
            self.assertIn("DreamFaith", text)
            self.assertIn("TRC20", text)
            self.assertIn("BEP20", text)
            self.assertIn("ERC20", text)
        stale = ("ADDRESS_" + "TBD", "USDT_TRC20_" + "ADDRESS_" + "TBD", "USDT_ERC20_" + "ADDRESS_" + "TBD")
        for path in ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.parts or path.suffix not in {".md", ".py", ".mjs"}:
                continue
            text = path.read_text(encoding="utf-8")
            for needle in stale:
                self.assertNotIn(needle, text, path)

    def test_readme_does_not_embed_a_missing_image(self) -> None:
        for name in ("README.md", "README.my.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn("![Office Agents demo](docs/media/demo.gif)", text.split("```")[0])
