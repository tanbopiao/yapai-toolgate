# -*- coding: utf-8 -*-
"""牙牌×瓮城桥接单测。wengcheng_sandbox 不在 sys.path 时整组跳过。"""

from __future__ import annotations

import os
import sys
import unittest

# 桥接测试需要瓮城：优先用同工作区克隆（.tmp/wengcheng-survey），没有则跳过
_WENGCHENG_CANDIDATES = [
    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 "..", "..", "wengcheng-survey"),
]

try:
    from wengcheng_sandbox import SandboxPolicy  # noqa: F401

    HAS_WENGCHENG = True
except ImportError:
    for _p in _WENGCHENG_CANDIDATES:
        if os.path.isdir(os.path.join(_p, "wengcheng_sandbox")):
            sys.path.insert(0, os.path.abspath(_p))
            try:
                from wengcheng_sandbox import SandboxPolicy  # noqa: F401

                HAS_WENGCHENG = True
                break
            except ImportError:
                continue
    else:
        HAS_WENGCHENG = False

from yapai_toolgate import ToolGate, ToolRoster  # noqa: E402
from yapai_toolgate.wengcheng_bridge import gated_run_snippet  # noqa: E402


@unittest.skipUnless(HAS_WENGCHENG, "wengcheng_sandbox not available")
class TestWengchengBridge(unittest.TestCase):
    def test_01_fail_closed_without_pass(self):
        """零在牌：默认全拒，代码不入瓮、无执行产物。"""
        out = gated_run_snippet("print('should not run')")
        self.assertEqual(out["verdict"], "deny")
        self.assertEqual(out["reason"], "no_pass")
        self.assertIsNone(out["run"])

    def test_02_issued_pass_allows_run(self):
        """发牌后放行：代码入瓮执行，产物为瓮城结构化结果。"""
        r = ToolRoster()
        g = ToolGate(r)
        r.issue("wengcheng.run_snippet", description="瓮城代码执行")
        out = gated_run_snippet("print('hello')", gate=g)
        self.assertEqual(out["verdict"], "allow")
        self.assertTrue(out["run"]["ok"])
        self.assertEqual(out["run"]["stdout"].strip(), "hello")

    def test_03_revoke_blocks_again(self):
        """缴牌后复拒：revoke 即刻收窄工具面。"""
        r = ToolRoster()
        g = ToolGate(r)
        r.issue("wengcheng.run_snippet")
        r.revoke("wengcheng.run_snippet")
        out = gated_run_snippet("print('x')", gate=g)
        self.assertEqual(out["verdict"], "deny")
        self.assertIsNone(out["run"])

    def test_04_audit_trail_records_bridge_checks(self):
        """桥接验牌入巡牌清册：deny/allow 全留痕。"""
        r = ToolRoster()
        g = ToolGate(r)
        gated_run_snippet("pass", gate=g)
        r.issue("wengcheng.run_snippet")
        gated_run_snippet("pass", gate=g)
        log = g.audit_log()
        self.assertEqual([e["verdict"] for e in log], ["deny", "allow"])

    def test_05_policy_passthrough(self):
        """SandboxPolicy 原样透传：时限策略在瓮城侧生效。"""
        r = ToolRoster()
        g = ToolGate(r)
        r.issue("wengcheng.run_snippet")
        policy = SandboxPolicy(timeout_s=5, memory_mb=256)
        out = gated_run_snippet("print('ok')", policy=policy, gate=g)
        self.assertTrue(out["run"]["ok"])


if __name__ == "__main__":
    unittest.main()
