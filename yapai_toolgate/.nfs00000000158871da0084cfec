# -*- coding: utf-8 -*-
"""牙牌·工具准入门 —— 发牌清册（ToolRoster）。

道统出处：明代朝参牙牌。官员无牌不得入禁门，牌面写明职衔，
失牌者罚，牙牌导其应到处。此处对应：智能体会话内工具的白名单签发
与缴回——只有「在牌」的工具才对智能体可见、才允许被调用。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class ToolPass:
    """一枚牙牌：某工具的准入凭证。"""

    tool_name: str
    description: str = ""
    redirect_hint: str = ""
    issued_at_seq: int = 0

    def to_dict(self) -> Dict[str, object]:
        return {
            "tool_name": self.tool_name,
            "description": self.description,
            "redirect_hint": self.redirect_hint,
            "issued_at_seq": self.issued_at_seq,
        }


class ToolRoster:
    """发牌清册：登记本会话允许智能体使用的工具（allow-list 正本）。

    - issue()：发牌。重复发同一工具不重复入册（幂等）。
    - revoke()：缴牌。缴回后该工具立即失格。
    - issued_tools()：在牌清册。
    """

    def __init__(self) -> None:
        self._passes: Dict[str, ToolPass] = {}
        self._seq: int = 0

    def issue(
        self,
        tool_name: str,
        description: str = "",
        redirect_hint: str = "",
    ) -> ToolPass:
        """发牌：把工具列入允许清单。重复发牌去重，返回当前生效的牌。"""
        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError("tool_name 必须是非空字符串")
        if tool_name in self._passes:
            # 幂等：重复发牌不产生第二枚
            return self._passes[tool_name]
        self._seq += 1
        card = ToolPass(
            tool_name=tool_name,
            description=description or "",
            redirect_hint=redirect_hint or "",
            issued_at_seq=self._seq,
        )
        self._passes[tool_name] = card
        return card

    def revoke(self, tool_name: str) -> bool:
        """缴牌：缴回后该工具立即失格。返回是否确实缴回了一枚。"""
        return self._passes.pop(tool_name, None) is not None

    def has_pass(self, tool_name: str) -> bool:
        """该工具当前是否在牌。"""
        return tool_name in self._passes

    def get_pass(self, tool_name: str) -> Optional[ToolPass]:
        """取一枚在牌的牙牌；不在牌返回 None。"""
        return self._passes.get(tool_name)

    def issued_tools(self) -> List[str]:
        """在牌清册：按发牌顺序返回工具名列表。"""
        return sorted(self._passes.keys(), key=lambda n: self._passes[n].issued_at_seq)

    def all_passes(self) -> List[ToolPass]:
        """在牌清册（完整牌面），按发牌顺序。"""
        return sorted(self._passes.values(), key=lambda c: c.issued_at_seq)

    def __len__(self) -> int:
        return len(self._passes)
