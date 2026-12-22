import os


def test_jsonc_stripping_preserves_urls_and_strings(harness):
    harness.write_fragment("a", """{
  // full-line comment
  "permissions": [
    /* block comment */
    { "action": "shell", "resource": "echo http://example.com//path", "effect": "allow" }
  ]
}
""")
    out = harness.merge("a")
    assert out["permissions"] == [
        {"action": "shell", "resource": "echo http://example.com//path", "effect": "allow"}
    ]


def test_jsonc_stripping_handles_trailing_comment(harness):
    harness.write_fragment("a", """{
  "permissions": [
    { "action": "shell", "resource": "ls *", "effect": "allow" } // trailing
  ]
}
""")
    out = harness.merge("a")
    assert out["permissions"][0]["resource"] == "ls *"


def test_unknown_fragment_errors(harness):
    proc = harness.run("nope", check=False)
    assert proc.returncode != 0
    assert "unknown fragment 'nope'" in proc.stderr
    assert "Available fragments:" in proc.stderr


def test_no_args_shows_usage(harness):
    proc = harness.run(check=False)
    assert proc.returncode != 0
    assert "specify at least one fragment name" in proc.stderr
    assert "Usage:" in proc.stderr


def test_missing_jq_errors(harness):
    harness.write_fragment("a", {"permissions": []})
    env = os.environ.copy()
    env["PATH"] = "/usr/bin:/bin"  # likely excludes jq in isolated env? safer to use a fake empty path dir
    # Build a PATH that contains only basic tools but not jq.
    # Find dirname of required tools (bash/python3/mktemp/sed) and keep them; exclude jq by using a temp bin dir.
    # Simpler: set PATH to a temp dir with symlinks to needed commands except jq.
    import shutil, tempfile, pathlib
    with tempfile.TemporaryDirectory() as bindir:
        for cmd in ["bash", "python3", "mktemp", "sed", "dirname", "basename", "cat", "rm", "env"]:
            p = shutil.which(cmd)
            if p:
                pathlib.Path(bindir, cmd).symlink_to(p)
        env["PATH"] = bindir
        proc = harness.run("a", env=env, check=False)
    assert proc.returncode != 0
    assert "jq is required" in proc.stderr


def test_invalid_json_after_strip_errors(harness):
    harness.write_fragment("a", "{ not json")
    proc = harness.run("a", check=False)
    assert proc.returncode != 0
