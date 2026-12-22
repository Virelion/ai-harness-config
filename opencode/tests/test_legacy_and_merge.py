def test_legacy_bucket_object_supported(harness):
    harness.write_fragment("legacy", {
        "permissions": {
            "base": [{"action": "shell", "resource": "*", "effect": "ask"}],
            "allow": [{"action": "shell", "resource": "git *", "effect": "allow"}],
            "ask": [{"action": "shell", "resource": "git push *", "effect": "ask"}],
            "deny": [{"action": "shell", "resource": "rm -rf *", "effect": "deny"}],
        }
    })
    out = harness.merge("legacy")
    assert out["permissions"] == [
        {"action": "shell", "resource": "*", "effect": "ask"},
        {"action": "shell", "resource": "git *", "effect": "allow"},
        {"action": "shell", "resource": "git push *", "effect": "ask"},
        {"action": "shell", "resource": "rm -rf *", "effect": "deny"},
    ]


def test_mixed_legacy_bucket_and_native_array(harness):
    harness.write_fragment("legacy", {
        "permissions": {
            "base": [],
            "allow": [{"action": "shell", "resource": "ls *", "effect": "allow"}],
            "ask": [],
            "deny": [],
        }
    })
    harness.write_fragment("native", {
        "permissions": [
            {"action": "shell", "resource": "*", "effect": "ask"},
            {"action": "shell", "resource": "git push *", "effect": "ask"},
        ]
    })
    out = harness.merge("native", "legacy")
    assert out["permissions"] == [
        {"action": "shell", "resource": "*", "effect": "ask"},
        {"action": "shell", "resource": "ls *", "effect": "allow"},
        {"action": "shell", "resource": "git push *", "effect": "ask"},
    ]


def test_non_permission_fields_deep_merge(harness):
    harness.write_fragment("a", {
        "model": "m1",
        "providers": {"ollama": {"models": {"a": {"limit": {"context": 1}}}}},
        "arr": [1, 2],
        "nested": {"x": 1},
    })
    harness.write_fragment("b", {
        "model": "m2",
        "providers": {"ollama": {"models": {"b": {"limit": {"context": 2}}}}},
        "arr": [3],
        "nested": {"y": 2},
    })
    out = harness.merge("a", "b")
    assert out["model"] == "m2"  # scalar last-wins
    assert out["arr"] == [1, 2, 3]  # arrays append
    assert out["nested"] == {"x": 1, "y": 2}  # object deep merge
    assert out["providers"]["ollama"]["models"]["a"]["limit"]["context"] == 1
    assert out["providers"]["ollama"]["models"]["b"]["limit"]["context"] == 2


def test_permissions_key_removed_from_non_permission_merge_result_when_empty(harness):
    harness.write_fragment("a", {"model": "m1"})
    out = harness.merge("a")
    assert out == {"model": "m1"}
    assert "permissions" not in out
