# -*- coding: utf-8 -*-
"""牙牌·工具准入门 —— 单元测试（unittest）。"""

from __future__ import annotations

import unittest

from yapai_toolgate import GateVerdict, ToolGate, ToolRoster


class TestRoster(unittest.TestCase):
    def test_issue_returns_pass(self):
        r = ToolRoster()
        card = r.issue("t1", description="d", redirect_hint="h")
        self.assertEqual(card.tool_name, "t1")
        self.assertEqual(card.description, "d")
        self.assertEqual(card.redirect_hint, "h")

    def test_issue_blank_name_rejected(self):
        r = ToolRoster()
        for bad in ("", "  ", None):
            with self.assertRaises(ValueError):
                r.issue(bad)

    def test_duplicate_issue_idempotent(self):
        r = ToolRoster()
        first = r.issue("t1")
        second = r.issue("t1")
        self.assertIs(first, second)
        self.assertEqual(len(r), 1)

    def test_seq_increments_only_on_new_issue(self):
        r = ToolRoster()
        r.issue("a")
        r.issue("a")
        r.issue("b")
        self.assertEqual(r.get_pass("b").issued_at_seq, 2)

    def test_revoke_true_then_false(self):
        r = ToolRoster()
        r.issue("a")
        self.assertTrue(r.revoke("a"))
        self.assertFalse(r.revoke("a"))

    def test_has_pass_and_get_pass(self):
        r = ToolRoster()
        r.issue("a")
        self.assertTrue(r.has_pass("a"))
        self.assertIsNotNone(r.get_pass("a"))
        self.assertIsNone(r.get_pass("zz"))

    def test_issued_tools_order(self):
        r = ToolRoster()
        for name in ("c", "a", "b"):
            r.issue(name)
        self.assertEqual(r.issued_tools(), ["c", "a", "b"])

    def test_all_passes_order(self):
        r = ToolRoster()
        r.issue("x")
        r.issue("y")
        self.assertEqual([p.tool_name for p in r.all_passes()], ["x", "y"])

    def test_to_dict(self):
        r = ToolRoster()
        card = r.issue("a", description="d")
        d = card.to_dict()
        self.assertEqual(d["tool_name"], "a")
        self.assertEqual(d["description"], "d")


class TestGate(unittest.TestCase):
    def setUp(self):
        self.roster = ToolRoster()
        self.gate = ToolGate(self.roster)

    def test_visible_only_issued(self):
        self.gate.roster.issue("a")
        self.gate.roster.issue("b")
        self.assertEqual(self.gate.visible_tools(), ["a", "b"])

    def test_visible_empty_by_default(self):
        self.assertEqual(self.gate.visible_tools(), [])

    def test_check_allow(self):
        self.gate.roster.issue("a")
        d = self.gate.check("a")
        self.assertTrue(d.allowed)
        self.assertIs(d.verdict, GateVerdict.ALLOW)
        self.assertEqual(d.reason, "pass_valid")

    def test_check_deny_no_pass(self):
        self.gate.roster.issue("ok")
        d = self.gate.check("rogue")
        self.assertFalse(d.allowed)
        self.assertEqual(d.reason, "no_pass")

    def test_deny_redirect_mentions_valid_tools(self):
        self.gate.roster.issue("ok_tool")
        d = self.gate.check("rogue_tool")
        self.assertIn("ok_tool", d.redirect_hint)

    def test_fail_closed_empty_roster(self):
        d = self.gate.check("anything")
        self.assertFalse(d.allowed)
        self.assertEqual(d.reason, "no_pass")

    def test_check_invalid_names(self):
        for bad in ("", "   ", None, 123):
            d = self.gate.check(bad)
            self.assertFalse(d.allowed)
            self.assertEqual(d.reason, "invalid_tool_name")

    def test_revoke_then_deny(self):
        self.gate.roster.issue("a")
        self.gate.roster.revoke("a")
        d = self.gate.check("a")
        self.assertFalse(d.allowed)

    def test_audit_log_sequence(self):
        self.gate.roster.issue("a")
        self.gate.check("a")
        self.gate.check("b")
        self.gate.check("a")
        log = self.gate.audit_log()
        self.assertEqual(len(log), 3)
        self.assertEqual([e["seq"] for e in log], [1, 2, 3])
        self.assertEqual([e["verdict"] for e in log], ["allow", "deny", "allow"])

    def test_audit_log_is_copy(self):
        self.gate.check("x")
        log = self.gate.audit_log()
        log.clear()
        self.assertEqual(len(self.gate.audit_log()), 1)

    def test_clear_audit(self):
        self.gate.check("x")
        self.gate.clear_audit()
        self.assertEqual(self.gate.audit_log(), [])

    def test_default_roster_created(self):
        g = ToolGate()
        self.assertIsInstance(g.roster, ToolRoster)

    def test_decision_to_dict(self):
        self.gate.roster.issue("a")
        d = self.gate.check("a")
        dd = d.to_dict()
        self.assertEqual(dd["verdict"], "allow")
        self.assertEqual(dd["tool_name"], "a")

    def test_issue_after_deny_then_allow(self):
        d1 = self.gate.check("late_tool")
        self.assertFalse(d1.allowed)
        self.gate.roster.issue("late_tool")
        d2 = self.gate.check("late_tool")
        self.assertTrue(d2.allowed)


if __name__ == "__main__":
    unittest.main()


class TestRevokeToolResponse(unittest.TestCase):
    """服务层缴牌响应：无牌可缴须自解释（评测线改进候选回流）。"""

    def test_revoke_unissued_has_reason(self):
        from yapai_mcp_server import revoke_tool
        resp = revoke_tool("never_issued_probe")
        self.assertFalse(resp["ok"])
        self.assertEqual(resp["reason"], "not_issued")

    def test_revoke_issued_no_reason(self):
        from yapai_mcp_server import issue_tool, revoke_tool
        issue_tool("probe_t9")
        resp = revoke_tool("probe_t9")
        self.assertTrue(resp["ok"])
        self.assertNotIn("reason", resp)
