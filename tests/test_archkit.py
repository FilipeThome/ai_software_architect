import io
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import archkit  # noqa: E402


class ScaffoldTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_new_creates_every_required_file_and_keeps_the_source(self):
        req = self.tmp / "prd.md"
        req.write_text("Product: checkout", encoding="utf-8")
        package = archkit.scaffold("checkout", "Checkout", self.tmp, req)
        for rel in archkit.REQUIRED_PACKAGE_FILES:
            self.assertTrue((package / rel).is_file(), rel)
        self.assertFalse((package / "adr.md").exists())
        self.assertEqual((package / "requirements.source.md").read_text(encoding="utf-8"), "Product: checkout")
        self.assertIn("Checkout", (package / "decision.md").read_text(encoding="utf-8"))
        self.assertNotIn("{{", (package / "arc42.md").read_text(encoding="utf-8"))

    def test_new_refuses_an_existing_package_and_a_bad_slug(self):
        archkit.scaffold("a", "A", self.tmp, None)
        with self.assertRaises(archkit.ArchError):
            archkit.scaffold("a", "A", self.tmp, None)
        with self.assertRaises(archkit.ArchError):
            archkit.scaffold("Bad Slug", "A", self.tmp, None)

    def test_fresh_scaffold_fails_check_on_placeholders(self):
        package = archkit.scaffold("draft", "Draft", self.tmp, None)
        errors = archkit.check_package(package)
        self.assertTrue(any("placeholder left" in e for e in errors))

    def test_adr_numbers_follow_and_titles_become_ascii_kebab(self):
        package = archkit.scaffold("p", "P", self.tmp, None)
        first = archkit.new_adr(package, "Adopt naïve café caching")
        second = archkit.new_adr(package, "Split billing")
        self.assertEqual(first.name, "0002-adopt-naive-cafe-caching.md")
        self.assertEqual(second.name, "0003-split-billing.md")
        self.assertIn("# 0003. Split billing", second.read_text(encoding="utf-8"))


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.package = self.tmp / "pkg"
        shutil.copytree(archkit.FIXTURE, self.package)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit(self, rel, old, new):
        path = self.package / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_fixture_passes_final_check(self):
        self.assertEqual(archkit.check_package(self.package, final=True), [])

    def test_more_than_three_forces_fail(self):
        self.edit("decision.md", "Forces: 1 latency; 2 simplicity", "Forces: a; b; c; d")
        self.assertTrue(any("rank at most 3" in e for e in archkit.check_package(self.package)))

    def test_missing_decision_line_fails(self):
        self.edit("decision.md", "Rejected: microservices", "Discarded: microservices")
        self.assertTrue(any("`Rejected:`" in e for e in archkit.check_package(self.package)))

    def test_final_needs_accept_and_approval(self):
        self.edit("review.md", "Verdict: accept", "Verdict: changes required")
        self.edit("decision.md", "Decision: approved", "Decision: proposed")
        self.assertEqual(archkit.check_package(self.package), [])
        errors = archkit.check_package(self.package, final=True)
        self.assertTrue(any("Verdict: accept" in e for e in errors))
        self.assertTrue(any("Decision: approved" in e for e in errors))

    def test_open_high_threat_blocks_final(self):
        self.edit("threat-model.md", "| mitigated |", "| open |")
        self.assertTrue(any("still open" in e for e in archkit.check_package(self.package, final=True)))

    def test_adr_gap_and_bad_status_fail(self):
        (self.package / "adr" / "0002-modular-monolith.md").rename(self.package / "adr" / "0003-modular-monolith.md")
        self.edit("adr/0001-record-architecture-decisions.md", "Status: accepted", "Status: done")
        errors = archkit.check_package(self.package)
        self.assertTrue(any("without gaps" in e for e in errors))
        self.assertTrue(any("Status must be" in e for e in errors))

    def test_guidelines_reject_unknown_ids_and_missing_sections(self):
        self.edit("guidelines.md", "COL-SMALL: small", "DES-NOPE: small")
        self.edit("guidelines.md", "## Agent contract", "## Handoff")
        errors = archkit.check_package(self.package)
        self.assertTrue(any("DES-NOPE is not defined" in e for e in errors))
        self.assertTrue(any("missing `## Agent contract`" in e for e in errors))

    def test_id_families_resolve_and_licenses_are_not_ids(self):
        known = {"SCD-AUTHN-1", "DES-SRP", "CC-NAMES"}
        cited, unknown = archkit.unresolved_ids("SCD-AUTHN; DES-SRP; CC-BY-4.0 license; DES-XYZ", known)
        self.assertEqual(unknown, {"DES-XYZ"})
        self.assertNotIn("CC-BY-4", cited)

    def test_guidelines_need_at_least_one_catalog_id_and_ignore_requirement_ids(self):
        path = self.package / "guidelines.md"
        text = path.read_text(encoding="utf-8")
        for token in ("ARC-DEP", "DES-SRP", "TST-PYRAMID", "SEC-LP", "COL-SMALL", "TF-03"):
            text = text.replace(token, "rule")
        path.write_text(text, encoding="utf-8")
        errors = archkit.check_package(self.package)
        self.assertIn("guidelines.md: cites no catalog ID", errors)
        self.assertFalse(any("QA-1" in e or "T-1" in e for e in errors))

    def test_unknown_mermaid_type_and_missing_listed_diagram_fail(self):
        self.edit("diagrams/context.mmd", "C4Context", "boxes")
        self.edit("decision.md", "diagrams/container.mmd", "diagrams/deployment.mmd")
        errors = archkit.check_package(self.package)
        self.assertTrue(any("Mermaid diagram type" in e for e in errors))
        self.assertTrue(any("deployment.mmd, which does not exist" in e for e in errors))


class ConnectTest(unittest.TestCase):
    def setUp(self):
        self.connectors = archkit.load_connectors()

    def test_stdio_command(self):
        cmd = archkit.connect_command("drawio", self.connectors["drawio"], "user", {})
        self.assertEqual(cmd[:5], ["claude", "mcp", "add", "--scope", "user"])
        self.assertEqual(cmd[5:8], ["drawio", "--", "npx"])

    def test_http_command_puts_name_and_url_last(self):
        cmd = archkit.connect_command("lucid", self.connectors["lucid"], "project", {})
        self.assertIn("--transport", cmd)
        self.assertEqual(cmd[-2:], ["lucid", "https://mcp.lucid.app/mcp"])

    def test_google_needs_a_client_id(self):
        with self.assertRaises(archkit.ArchError):
            archkit.connect_command("google-docs", self.connectors["google-docs"], "user", {})
        cmd = archkit.connect_command("google-docs", self.connectors["google-docs"], "user",
                                      {"GOOGLE_OAUTH_CLIENT_ID": "id-123"})
        self.assertIn("id-123", cmd)
        self.assertIn("--callback-port", cmd)

    def test_dry_run_prints_and_runs_nothing(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = archkit.main(["connect", "drawio", "miro", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("mcp.miro.com", out.getvalue())

    def test_unknown_connector_is_an_error(self):
        self.assertEqual(archkit.main(["connect", "nope", "--dry-run"]), 2)


class WritingTest(unittest.TestCase):
    def test_each_dash_mark_is_flagged(self):
        for mark, label in (("\u2014", "em dash"), ("\u2013", "en dash"), ("-", "spaced hyphen")):
            errors = archkit.writing_errors(f"A saga {mark} a sequence of steps.", "x.md")
            self.assertEqual(len(errors), 1, mark)
            self.assertIn(label, errors[0])

    def test_dashes_fail_inside_fenced_blocks_and_hyphens_do_not(self):
        fenced = "```text\nRejected: microservices \u2014 one team\ncore - invest\n```"
        self.assertEqual(len(archkit.writing_errors(fenced, "x.md")), 1)

    def test_spaced_hyphen_next_to_bold_or_code_is_flagged(self):
        for text in ("- **Saga** - a sequence of steps.", "Run `make x` - then stop."):
            self.assertEqual(len(archkit.writing_errors(text, "x.md")), 1, text)

    def test_maths_code_spans_lists_and_compounds_pass(self):
        text = "Keep D = |A + I - 1| near 0.\n- a list item\n| --- | --- |\nRun `a - b` in a well-known tool."
        self.assertEqual(archkit.writing_errors(text, "x.md"), [])

    def test_catalog_id_is_read_without_a_dash(self):
        self.assertIn("DES-SRP", archkit.CATALOG_ID.findall("- **DES-SRP Single responsibility**: one reason."))
        self.assertEqual(archkit.CATALOG_ID.findall("| EU-U.S. DPF | transfers |"), [])


class FrameworkTest(unittest.TestCase):
    def test_repository_validates(self):
        self.assertEqual(archkit.validate(), [])


if __name__ == "__main__":
    unittest.main()
