import pytest


def classify(rule):
    if rule.get("resource") == "*" and rule.get("effect") != "deny":
        return "base"
    if rule.get("effect") == "deny":
        return "deny"
    if rule.get("effect") == "ask":
        return "ask"
    return "allow"


BUCKET_ORDER = {"base": 0, "allow": 1, "ask": 2, "deny": 3}


@pytest.mark.parametrize(
    "rule,expected_bucket",
    [
        ({"action": "shell", "resource": "*", "effect": "ask"}, "base"),
        ({"action": "shell", "resource": "*", "effect": "allow"}, "base"),
        ({"action": "external_directory", "resource": "*", "effect": "ask"}, "base"),
        ({"action": "shell", "resource": "*", "effect": "deny"}, "deny"),  # wildcard deny is NOT base
        ({"action": "shell", "resource": "git push *", "effect": "deny"}, "deny"),
        ({"action": "shell", "resource": "git push *", "effect": "ask"}, "ask"),
        ({"action": "shell", "resource": "git *", "effect": "allow"}, "allow"),
        ({"action": "shell", "resource": "ls *", "effect": "weird"}, "allow"),  # unknown effect -> allow
    ],
)
def test_rule_classification(harness, rule, expected_bucket):
    harness.write_fragment("rule", {"permissions": [rule]})
    out = harness.merge("rule")
    assert out["permissions"] == [rule]
    assert classify(rule) == expected_bucket


def test_bucket_compile_order_is_fixed(harness):
    harness.write_fragment("mixed", {
        "permissions": [
            {"action": "shell", "resource": "git push *", "effect": "ask"},
            {"action": "shell", "resource": "git *", "effect": "allow"},
            {"action": "shell", "resource": "*", "effect": "ask"},
            {"action": "shell", "resource": "rm *", "effect": "deny"},
        ]
    })
    out = harness.merge("mixed")
    assert [r["effect"] for r in out["permissions"]] == ["ask", "allow", "ask", "deny"]
    assert [r["resource"] for r in out["permissions"]] == ["*", "git *", "git push *", "rm *"]


def test_mixed_buckets_across_fragments_respect_fixed_order(harness):
    # Intentionally give fragments in "bad" order.
    harness.write_fragment("deny", {"permissions": [{"action": "shell", "resource": "rm *", "effect": "deny"}]})
    harness.write_fragment("ask", {"permissions": [{"action": "shell", "resource": "git push *", "effect": "ask"}]})
    harness.write_fragment("allow", {"permissions": [{"action": "shell", "resource": "git *", "effect": "allow"}]})
    harness.write_fragment("base", {"permissions": [{"action": "shell", "resource": "*", "effect": "ask"}]})

    out = harness.merge("deny", "ask", "allow", "base")
    resources = [r["resource"] for r in out["permissions"]]
    assert resources == ["*", "git *", "git push *", "rm *"]

    # also confirm every rule ended up in the expected bucket position
    buckets_seen = [classify(r) for r in out["permissions"]]
    assert buckets_seen == sorted(buckets_seen, key=lambda b: BUCKET_ORDER[b])
