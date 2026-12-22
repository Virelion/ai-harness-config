import json


def test_cli_order_does_not_change_output(harness):
    harness.write_fragment("main", {
        "$schema": "https://opencode.ai/config.json",
        "permissions": [
            {"action": "shell", "resource": "*", "effect": "ask"},
            {"action": "external_directory", "resource": "*", "effect": "ask"},
        ],
    })
    harness.write_fragment("git", {
        "permissions": [
            {"action": "shell", "resource": "git *", "effect": "allow"},
            {"action": "shell", "resource": "git push *", "effect": "ask"},
        ],
    })
    harness.write_fragment("linux", {
        "permissions": [
            {"action": "shell", "resource": "ls *", "effect": "allow"},
            {"action": "shell", "resource": "pwd *", "effect": "allow"},
        ],
    })

    out_a = harness.merge("git", "main", "linux")
    out_b = harness.merge("linux", "main", "git")
    out_c = harness.merge("main", "linux", "git")
    assert out_a == out_b == out_c


def test_dedupes_identical_rules_within_bucket(harness):
    harness.write_fragment("a", {"permissions": [
        {"action": "shell", "resource": "ls *", "effect": "allow"},
        {"action": "shell", "resource": "git *", "effect": "allow"},
    ]})
    harness.write_fragment("b", {"permissions": [
        {"action": "shell", "resource": "ls *", "effect": "allow"},
        {"action": "shell", "resource": "pwd *", "effect": "allow"},
    ]})
    out = harness.merge("a", "b")
    perms = out["permissions"]
    assert perms.count({"action": "shell", "resource": "ls *", "effect": "allow"}) == 1
    assert {"action": "shell", "resource": "git *", "effect": "allow"} in perms
    assert {"action": "shell", "resource": "pwd *", "effect": "allow"} in perms


def test_within_bucket_sorted_deterministically(harness):
    harness.write_fragment("z", {"permissions": [
        {"action": "shell", "resource": "zzz *", "effect": "allow"},
        {"action": "shell", "resource": "aaa *", "effect": "allow"},
    ]})
    harness.write_fragment("a", {"permissions": [
        {"action": "shell", "resource": "mmm *", "effect": "allow"},
    ]})
    out = harness.merge("z", "a")
    allow_resources = [r["resource"] for r in out["permissions"] if r["effect"] == "allow"]
    assert allow_resources == sorted(allow_resources)


def test_real_repo_fragments_are_order_independent(real_repo_harness):
    names = ["git", "local-ai", "main", "linux", "gradle", "godot"]
    reversed_names = list(reversed(names))
    alt = ["main", "godot", "git", "gradle", "local-ai", "linux"]

    out_a = real_repo_harness.merge(*names)
    out_b = real_repo_harness.merge(*reversed_names)
    out_c = real_repo_harness.merge(*alt)
    assert out_a == out_b == out_c
    # sanity: permissions present and have the expected precedence shape
    effects = [r["effect"] for r in out_a["permissions"]]
    # base (wildcard asks) come before allows/asks/deny
    assert effects[0] == "ask"
    assert "allow" in effects
    assert "ask" in effects[1:]
