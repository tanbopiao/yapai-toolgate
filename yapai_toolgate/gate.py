# -*- coding: utf-8 -*-
"""牙牌·工具准入门 —— 验牌门（ToolGate）。

道统出处：禁门验牌。守门者只认牌不认人；无牌者不得入，
并按牙牌所书「应到处」引其正途。对应实现：
- visible_tools()：智能体视角只看见在牌工具（可见性裁剪）。
- check()：调用前验牌；零在牌时 fail-closed（门全关）。
- audit_log()：巡牌清册，每次验牌留痕，可回查。
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional

from .roster import ToolRoster


class GateVerdict(str, Enum):
    ALLOW = "allow"
    DENY = "deny"


@dataclass
class GateDecision:
    """一次验牌的裁决。deny 时必附 reason 与 redirect（引至正途）。"""

    verdict: GateVerdict
    tool_name: str
    reason: str = ""
    redirect_hint: str = ""

    @property
    def allowed(self) -> bool:
        return self.verdict is GateVerdict.ALLOW

    def to_dict(self) -> Dict[str, object]:
        return {
            "verdict": self.verdict.value,
            "tool_name": self.tool_name,
            "reason": self.reason,
            "redirect_hint": self.redirect_hint,
        }


class ToolGate:
    """验牌门：绑定一本发牌清册，对外提供可见性裁剪与调用前核验。

    纪律（诚实的边界）：
    - 只鉴别牌，不鉴别人：门不判断调用者身份，只判断工具是否在牌。
    - redirect 只是提示，不强制：引路文案由发牌方提供，门不代执行。
    - 单会话内存态：清册与巡牌记录不落盘，进程结束即散。
    """

    def __init__(self, roster: Optional[ToolRoster] = None) -> None:
        self._roster = roster if roster is not None else ToolRoster()
        self._audit: List[Dict[str, Any]] = []
        self._audit_seq: int = 0

    # ---- 视角 ----

    @property
    def roster(self) -> ToolRoster:
        return self._roster

    def visible_tools(self) -> List[str]:
        """智能体可见的工具面：只有「在牌」的工具才出现在这里。"""
        return self._roster.issued_tools()

    # ---- 验牌 ----

    def check(self, tool_name: str) -> GateDecision:
        """调用前验牌。零在牌时 fail-closed：门全关，任何调用都拒。"""
        self._audit_seq += 1
        if not isinstance(tool_name, str) or not tool_name.strip():
            decision = GateDecision(
                verdict=GateVerdict.DENY,
                tool_name=str(tool_name),
                reason="invalid_tool_name",
            )
            self._record(decision)
            return decision

        card = self._roster.get_pass(tool_name)
        if card is None:
            hint = self._default_redirect(tool_name)
            decision = GateDecision(
                verdict=GateVerdict.DENY,
                tool_name=tool_name,
                reason="no_pass",
                redirect_hint=hint,
            )
            self._record(decision)
            return decision

        decision = GateDecision(
            verdict=GateVerdict.ALLOW,
            tool_name=tool_name,
            reason="pass_valid",
            redirect_hint=card.redirect_hint,
        )
        self._record(decision)
        return decision

    # ---- 巡牌清册 ----

    def audit_log(self) -> List[Dict[str, Any]]:
        """巡牌清册：每次验牌的留痕，按发生顺序。"""
        return list(self._audit)

    def clear_audit(self) -> None:
        """清空巡牌清册（清册本身不因此改变）。"""
        self._audit.clear()

    # ---- 内部 ----

    def _default_redirect(self, tool_name: str) -> str:
        """无牌时的引路：列出在牌工具作为正途，零在牌则提示先发牌。"""
        issued = self._roster.issued_tools()
        if issued:
            return (
                "工具 %s 未在牌（未列入本会话允许清单）。"
                "请改用在牌工具：%s；或由会话主管先 issue() 发牌后再调用。"
                % (tool_name, ", ".join(issued))
            )
        return (
            "工具 %s 未在牌（本会话尚未发任何牌）。"
            "请由会话主管先 issue() 发牌后再调用。" % tool_name
        )

    def _record(self, decision: GateDecision) -> None:
        self._audit.append(
            {
                "seq": self._audit_seq,
                "tool_name": decision.tool_name,
                "verdict": decision.verdict.value,
                "reason": decision.reason,
            }
        )
