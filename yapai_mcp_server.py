# -*- coding: utf-8 -*-
"""牙牌·工具准入门 —— MCP stdio 服务（FastMCP）。

工具：issue_tool（发牌）/ revoke_tool（缴牌）/ visible_tools（在牌清册）
/ check_call（验牌，deny 返回引路提示）/ audit_log（巡牌清册）。

运行：yapai-mcp-server  或  python yapai_mcp_server.py
"""

from __future__ import annotations

from typing import Any, Dict

from mcp.server.fastmcp import FastMCP

from yapai_toolgate import ToolGate, ToolRoster

mcp = FastMCP("yapai-toolgate")

_roster = ToolRoster()
_gate = ToolGate(_roster)


@mcp.tool()
def issue_tool(tool_name: str, description: str = "", redirect_hint: str = "") -> Dict[str, Any]:
    """发牌：把工具列入本会话允许清单（重复发牌去重）。"""
    card = _roster.issue(tool_name, description=description, redirect_hint=redirect_hint)
    return {"ok": True, "pass": card.to_dict(), "visible_tools": _gate.visible_tools()}


@mcp.tool()
def revoke_tool(tool_name: str) -> Dict[str, Any]:
    """缴牌：缴回后该工具立即失格。无牌可缴时 ok=false 并附 reason=not_issued。"""
    revoked = _roster.revoke(tool_name)
    result: Dict[str, Any] = {
        "ok": revoked,
        "tool_name": tool_name,
        "visible_tools": _gate.visible_tools(),
    }
    if not revoked:
        result["reason"] = "not_issued"
    return result


@mcp.tool()
def visible_tools() -> Dict[str, Any]:
    """在牌清册：智能体视角只看见在牌工具。"""
    return {"ok": True, "visible_tools": _gate.visible_tools()}


@mcp.tool()
def check_call(tool_name: str) -> Dict[str, Any]:
    """验牌：调用前核验。deny 时返回 reason 与 redirect（引至正途）。"""
    decision = _gate.check(tool_name)
    return decision.to_dict()


@mcp.tool()
def audit_log() -> Dict[str, Any]:
    """巡牌清册：每次验牌的留痕，按发生顺序。"""
    return {"ok": True, "entries": _gate.audit_log()}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
