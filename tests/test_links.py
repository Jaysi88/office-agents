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

    def test_wallet_placeholders_are_not_addresses(self) -> None:
        pricing = (ROOT / "PRICING.md").read_text(encoding="utf-8")
        self.assertIn("<USDT_TRC20_ADDRESS_TBD>", pricing)
        self.assertIn("<USDT_ERC20_ADDRESS_TBD>", pricing)
        self.assertNotRegex(pricing, r"\bT[1-9A-HJ-NP-Za-km-z]{33}\b")
        self.assertNotRegex(pricing, r"0x[a-fA-F0-9]{40}")

    def test_readme_does_not_embed_a_missing_image(self) -> None:
        for name in ("README.md", "README.my.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn("![Office Agents demo](docs/media/demo.gif)", text.split("```")[0])
