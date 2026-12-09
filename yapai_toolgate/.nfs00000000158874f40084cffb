# -*- coding: utf-8 -*-
"""牙牌·工具准入门（yapai-toolgate）。

会话级工具 allow-list：发牌（issue）、缴牌（revoke）、在牌清册
（visible_tools）、调用前验牌（check，deny 附引路提示）、巡牌清册
（audit_log）。纯标准库，零第三方依赖。

道统出处：明代朝参牙牌——无牌不得入禁门，牙牌导其应到处。
"""

from .roster import ToolPass, ToolRoster
from .gate import GateDecision, GateVerdict, ToolGate

__all__ = [
    "ToolRoster",
    "ToolPass",
    "ToolGate",
    "GateDecision",
    "GateVerdict",
]

__version__ = "0.1.0"
