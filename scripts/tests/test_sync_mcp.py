"""Tests for scripts/sync-mcp.py. Run: python3 -m unittest discover -s scripts/tests"""
import importlib.util
import json
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "sync-mcp.py"
spec = importlib.util.spec_from_file_location("sync_mcp", SCRIPT)
sm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sm)

TOKEN = "DISPOSABLE_TOKEN_123"
MANIFEST = {
    "servers": {
        "treg": {"url": "https://treg.to/mcp/", "headers": {"Authorization": f"Bearer {TOKEN}"}},
        "colab-mcp": {"command": "uvx", "args": ["git+https://github.com/googlecolab/colab-mcp"]},
    },
    "remove": ["railway"],
    "skip": {},
}


class TempHome(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        patcher = mock.patch.object(sm, "HOME", self.home)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)
        self.report = sm.Report()

    def actions(self):
        return [line.split()[1:] for line in self.report.lines]


class LoadJsonc(unittest.TestCase):
    def test_comments_and_trailing_commas(self):
        data, lossy = sm.load_jsonc('{\n  // note\n  "a": [1, 2,],\n  /* block */ "b": {"c": 3,},\n}\n')
        self.assertEqual(data, {"a": [1, 2], "b": {"c": 3}})
        self.assertTrue(lossy)

    def test_strings_are_untouched(self):
        text = '{"url": "https://x//y", "s": ",}", "q": "a\\"//b"}'
        data, _ = sm.load_jsonc(text)
        self.assertEqual(data, {"url": "https://x//y", "s": ",}", "q": 'a"//b'})

    def test_plain_json_is_not_lossy(self):
        self.assertFalse(sm.load_jsonc('{"a": 1}')[1])


class TransportMerge(unittest.TestCase):
    def test_switching_local_to_remote_drops_command(self):
        current = {"type": "local", "command": ["treg", "mcp"], "enabled": False, "timeout": 5}
        desired = sm.render_opencode({"url": "https://treg.to/mcp/"})
        merged = sm.merge_entry(current, desired)
        self.assertEqual(merged, {"type": "remote", "url": "https://treg.to/mcp/", "enabled": False, "timeout": 5})

    def test_stale_transport_key_counts_as_difference(self):
        desired = {"type": "remote", "url": "https://treg.to/mcp/"}
        self.assertTrue(sm.differs({**desired, "command": ["x"]}, desired))
        self.assertFalse(sm.differs({**desired, "enabled": True}, desired))


class TomlKeys(unittest.TestCase):
    def test_key_forms(self):
        cases = {
            "[mcp_servers.railway]": ["mcp_servers", "railway"],
            "[mcp_servers.'railway']": ["mcp_servers", "railway"],
            '[ mcp_servers . "rail way" . tools ]  # c': ["mcp_servers", "rail way", "tools"],
            '[mcp_servers."a\\"b"]': ["mcp_servers", 'a"b'],
            "[[profiles]]": ["profiles"],
        }
        for line, key in cases.items():
            self.assertEqual(sm.toml_table_key(line), key, line)

    def test_not_a_header(self):
        self.assertIsNone(sm.toml_table_key('args = ["mcp"]'))
        self.assertIsNone(sm.codex_server_of("[features]"))


class SyncCodex(TempHome):
    def write(self, text):
        path = self.home / ".codex" / "config.toml"
        path.parent.mkdir(parents=True)
        path.write_text(text)
        return path

    def test_removes_literal_quoted_server_and_its_subtables(self):
        path = self.write(
            "[features]\nx = true\n\n"
            "[mcp_servers.'railway']\ncommand = \"railway\"\nargs = [\"mcp\"]\n\n"
            "[mcp_servers.'railway'.tools.redeploy]\napproval = \"ask\"\n"
        )
        sm.sync_codex(MANIFEST, True, self.report)
        servers = tomllib.loads(path.read_text())["mcp_servers"]
        self.assertNotIn("railway", servers)
        self.assertEqual(servers["treg"]["http_headers"]["Authorization"], f"Bearer {TOKEN}")
        self.assertIn(["remove", "railway"], self.actions())

    def test_uneditable_form_leaves_file_unchanged(self):
        original = 'mcp_servers = { railway = { command = "railway" } }\n'
        path = self.write(original)
        sm.sync_codex(MANIFEST, True, self.report)
        self.assertEqual(path.read_text(), original)
        self.assertTrue(any(a[0] == "error" for a in self.actions()))


class OpenCode(TempHome):
    def test_both_config_files_is_an_error(self):
        base = self.home / ".config" / "opencode"
        base.mkdir(parents=True)
        (base / "opencode.json").write_text("{}")
        (base / "opencode.jsonc").write_text("{}")
        self.assertIsNone(sm.opencode_config(self.report))
        self.assertEqual(self.actions()[0][0], "error")

    def test_jsonc_config_is_updated_with_warning(self):
        base = self.home / ".config" / "opencode"
        base.mkdir(parents=True)
        path = base / "opencode.jsonc"
        path.write_text('{\n  // mine\n  "mcp": {"railway": {"type": "local", "command": ["railway", "mcp"]},},\n}\n')
        self.assertEqual(sm.opencode_config(self.report), path)
        sm.sync_json("opencode", path, "mcp", sm.render_opencode, MANIFEST, True, self.report)
        data = json.loads(path.read_text())
        self.assertEqual(set(data["mcp"]), {"treg", "colab-mcp"})
        self.assertIn("warning", [a[0] for a in self.actions()])

    def test_invalid_json_is_reported_not_raised(self):
        path = self.home / "mcp.json"
        path.write_text("{ nope")
        sm.sync_json("cursor", path, "mcpServers", sm.render_cursor, MANIFEST, True, self.report)
        self.assertEqual(path.read_text(), "{ nope")
        self.assertEqual(self.actions()[0][0], "error")


class ClaudeCommands(TempHome):
    def setUp(self):
        super().setUp()
        self.manifest = json.loads(json.dumps(MANIFEST))
        self.manifest["servers"]["treg"]["bearer_keychain_account"] = "treg"
        (self.home / ".claude.json").write_text(json.dumps({"mcpServers": {
            "treg": {"type": "http", "url": "https://treg.to/mcp/",
                     "headers": {"Authorization": f"Bearer {TOKEN}"}},
        }}))
        which = mock.patch.object(sm.shutil, "which", return_value="/usr/bin/claude")
        which.start()
        self.addCleanup(which.stop)

    def run_sync(self, returncodes):
        results = [subprocess.CompletedProcess([], rc, f"out {TOKEN}", f"err {TOKEN}") for rc in returncodes]
        with mock.patch.object(sm.subprocess, "run", side_effect=results) as run:
            sm.sync_claude(self.manifest, True, self.report)
        return [call.args[0] for call in run.call_args_list]

    def test_token_never_in_argv_and_helper_replaces_static_header(self):
        calls = self.run_sync([0, 0, 0])  # remove treg, add treg, add colab-mcp
        self.assertTrue(calls)
        for argv in calls:
            self.assertNotIn(TOKEN, " ".join(argv))
            self.assertNotEqual(argv[-1], "-")  # no stdin: refused inside Claude Code
        added = json.loads(next(a for a in calls if a[2] == "add-json" and a[3] == "treg")[4])
        self.assertNotIn("headers", added)
        self.assertIn("find-generic-password", added["headersHelper"])

    def test_failure_is_reported_without_output_or_token(self):
        self.run_sync([0, 1, 0])  # removal works, re-add fails
        errors = [l for l in self.report.lines if l.split()[1] == "error"]
        self.assertEqual(len(errors), 1)
        self.assertIn("rerun --apply", errors[0])
        self.assertNotIn(TOKEN, "\n".join(self.report.lines))

    def test_helper_prints_header_json(self):
        helper = sm.keychain_headers_helper("treg")
        fake = helper.replace("/usr/bin/security", "echo").replace(
            "find-generic-password -s tims-agent-skills -a treg -w", TOKEN)
        out = subprocess.run(["sh", "-c", fake], capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), {"Authorization": f"Bearer {TOKEN}"})


class ReviewRound2(TempHome):
    def codex(self, text):
        path = self.home / ".codex" / "config.toml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def test_codex_keeps_unrelated_settings_when_dropping_stale_keys(self):
        path = self.codex('[mcp_servers.treg]\nurl = "https://treg.to/mcp/"\nenabled = false\n'
                          'command = "stale"\nstartup_timeout_sec = 30\n\n'
                          f'[mcp_servers.treg.http_headers]\nAuthorization = "Bearer {TOKEN}"\n')
        sm.sync_codex(MANIFEST, True, self.report)
        treg = tomllib.loads(path.read_text())["mcp_servers"]["treg"]
        self.assertNotIn("command", treg)
        self.assertIs(treg["enabled"], False)
        self.assertEqual(treg["startup_timeout_sec"], 30)

    def test_stdio_env_is_user_data(self):
        current = {"command": "uvx", "args": ["x"], "env": {"KEY": "v"}}
        self.assertFalse(sm.differs(current, {"command": "uvx", "args": ["x"]}))

    def test_comment_between_tokens_does_not_join_them(self):
        with self.assertRaises(json.JSONDecodeError):
            sm.load_jsonc('{"x": 1/* note */2}')
        self.assertEqual(sm.load_jsonc('{"x": /* note */ 2}')[0], {"x": 2})

    def test_unterminated_block_comment_is_an_error(self):
        with self.assertRaises(json.JSONDecodeError):
            sm.load_jsonc('{"mcpServers": {}} /* unfinished')

    def test_header_text_inside_multiline_string_is_not_touched(self):
        original = ('notes = """\n[mcp_servers.\'railway\']\ndelete-me\n"""\n\n'
                    '[features]\nx = true\n\n[mcp_servers.railway]\ncommand = "railway"\n')
        path = self.codex(original)
        sm.sync_codex(MANIFEST, True, self.report)
        self.assertEqual(path.read_text(), original)
        self.assertIn("error", [a.split()[1] for a in self.report.lines])

    def test_toml_unicode_escape_in_key(self):
        self.assertEqual(sm.toml_table_key('["\\U00000066eatures"]'), ["features"])
        path = self.codex('["\\U00000066eatures"]\nx = true\n\n[mcp_servers.railway]\ncommand = "railway"\n')
        sm.sync_codex(MANIFEST, True, self.report)
        doc = tomllib.loads(path.read_text())
        self.assertEqual(doc["features"], {"x": True})
        self.assertNotIn("railway", doc["mcp_servers"])


if __name__ == "__main__":
    unittest.main()
