# -*- coding: utf-8 -*-
"""牙牌·工具准入门 —— 快速自检（10 项）。全绿方可出仓。

运行：python selftest.py ；退出码 0=全绿，1=有红。
"""

from __future__ import annotations

import sys

from yapai_toolgate import GateVerdict, ToolGate, ToolRoster

_RESULTS = []


def _check(name, fn):
    try:
        fn()
        _RESULTS.append((name, True, ""))
    except Exception as exc:  # noqa: BLE001
        _RESULTS.append((name, False, repr(exc)))


def t01_issue_and_visible():
    r = ToolRoster()
    g = ToolGate(r)
    r.issue("search_web", description="网页检索")
    assert g.visible_tools() == ["search_web"]


def t02_duplicate_issue_idempotent():
    r = ToolRoster()
    r.issue("a")
    r.issue("a")
    assert len(r) == 1


def t03_revoke_hides_tool():
    r = ToolRoster()
    g = ToolGate(r)
    r.issue("a")
    r.revoke("a")
    assert g.visible_tools() == []
    assert r.revoke("a") is False  # 二次缴牌无牌可缴


def t04_check_allow():
    r = ToolRoster()
    g = ToolGate(r)
    r.issue("a")
    d = g.check("a")
    assert d.allowed and d.verdict is GateVerdict.ALLOW


def t05_check_deny_with_redirect():
    r = ToolRoster()
    g = ToolGate(r)
    r.issue("ok_tool")
    d = g.check("rogue_tool")
    assert not d.allowed and d.reason == "no_pass"
    assert d.redirect_hint and "ok_tool" in d.redirect_hint


def t06_fail_closed_when_empty():
    g = ToolGate()  # 零在牌
    d = g.check("anything")
    assert not d.allowed and d.reason == "no_pass"


def t07_invalid_name_denied():
    g = ToolGate()
    for bad in ("", "   ", None):
        d = g.check(bad)
        assert not d.allowed and d.reason == "invalid_tool_name"


def t08_issue_rejects_blank():
    r = ToolRoster()
    try:
        r.issue("  ")
    except ValueError:
        return
    raise AssertionError("空工具名应拒绝发牌")


def t09_audit_log_records_all():
    r = ToolRoster()
    g = ToolGate(r)
    r.issue("a")
    g.check("a")
    g.check("b")
    log = g.audit_log()
    assert [e["verdict"] for e in log] == ["allow", "deny"]
    assert log[0]["seq"] == 1 and log[1]["seq"] == 2


def t10_order_and_full_passes():
    r = ToolRoster()
    r.issue("b")
    r.issue("a")
    r.issue("c")
    assert r.issued_tools() == ["b", "a", "c"]
    assert [p.tool_name for p in r.all_passes()] == ["b", "a", "c"]


def main() -> int:
    _check("01 发牌即可见", t01_issue_and_visible)
    _check("02 重复发牌去重", t02_duplicate_issue_idempotent)
    _check("03 缴牌即失格", t03_revoke_hides_tool)
    _check("04 在牌验牌放行", t04_check_allow)
    _check("05 无牌拒附引路", t05_check_deny_with_redirect)
    _check("06 零在牌门全关", t06_fail_closed_when_empty)
    _check("07 非法名拒之门外", t07_invalid_name_denied)
    _check("08 空名不发牌", t08_issue_rejects_blank)
    _check("09 巡牌留痕有序", t09_audit_log_records_all)
    _check("10 清册按发牌序", t10_order_and_full_passes)

    ok = True
    for name, passed, err in _RESULTS:
        mark = "√" if passed else "×"
        print("%s %s%s" % (mark, name, ("" if passed else "  -> " + err)))
        ok = ok and passed
    print("自检 %d 项，%s" % (len(_RESULTS), "全绿" if ok else "有红"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
