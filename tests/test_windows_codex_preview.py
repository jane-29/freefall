from unittest.mock import Mock, patch
from types import SimpleNamespace
from freefall.providers import chatgpt as c


def test_windows_permissions():
    p = Mock()
    p.name = "codex-x86_64-pc-windows-msvc.exe"
    p.drive = "C:"
    p.parents = []
    p.resolve.return_value = p
    p.stat.return_value.st_file_attributes = 0
    with patch.dict(c.os.environ, SystemRoot="C:/Windows"), patch.object(c.subprocess, "run") as run:
        run.return_value = SimpleNamespace(returncode=0, stdout=b"verified")
        assert c._windows_codex(p) == str(p)
        run.return_value.returncode = 1
        assert c._windows_codex(p) is None
        run.side_effect = OSError
        assert c._windows_codex(p) is None
        run.reset_mock()
        p.stat.return_value.st_file_attributes = 0x400
        assert c._windows_codex(p) is None
        p.name = "other.exe"
        assert c._windows_codex(p) is None
        run.assert_not_called()


def test_windows_env():
    with patch.object(c.os, "name", "nt"):
        env = c.child_env("codex.exe", {"USERPROFILE": "example", "OPENAI_API_KEY": "dummy"})
        assert env["USERPROFILE"] == "example"
        assert "OPENAI_API_KEY" not in env
