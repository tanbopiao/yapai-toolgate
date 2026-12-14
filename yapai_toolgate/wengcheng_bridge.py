# -*- coding: utf-8 -*-
"""牙牌×瓮城 桥接 —— 瓮城代码执行的工具准入门。

道统出处：入瓮先验牌。模型生成的代码要进瓮城执行，先过牙牌验牌：
无牌者不入瓮（deny 附 reason 与 redirect，代码不执行）；
在牌者放行入瓮，执行产物照瓮城规矩只出结构化结果。

依赖边界（诚实的边界）：
- 牙牌与瓮城核心均保持零依赖；本桥接只在显式调用时懒加载 wengcheng_sandbox，
  未安装时抛 ImportError 并附安装指引，不影响牙牌其余功能。
- 验牌发生在入瓮之前：deny 的代码不会进入沙箱子进程，也不产生执行产物。
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from .gate import ToolGate

DEFAULT_TOOL_NAME = "wengcheng.run_snippet"

_INSTALL_HINT = (
    "wengcheng_sandbox 未安装：请从 https://github.com/tanbopiao/wengcheng-sandbox "
    "获取（纯标准库实现，克隆或下载后置于 sys.path 即可）"
)


def gated_run_snippet(
    code: str,
    policy: Any = None,
    gate: Optional[ToolGate] = None,
    tool_name: str = DEFAULT_TOOL_NAME,
) -> Dict[str, Any]:
    """验牌通过才入瓮：牙牌前置层 + 瓮城 run_snippet。

    参数：
    - code：待执行的模型生成代码（原样交瓮城，本函数不预读不改动）。
    - policy：瓮城 SandboxPolicy，验牌通过后原样透传。
    - gate：牙牌验牌门；缺省新建空清册的 ToolGate——零在牌 fail-closed，
      即默认全拒，须由调用方先 issue 发牌。
    - tool_name：本次执行在牙牌清册中登记的工具名，默认 "wengcheng.run_snippet"。

    返回（可序列化 dict）：
    - deny：{"verdict": "deny", "tool_name", "reason", "redirect_hint", "run": None}
    - allow：{"verdict": "allow", "tool_name", "run": <瓮城 RunResult.to_dict()>}
    """
    g = gate if gate is not None else ToolGate()
    decision = g.check(tool_name)
    if not decision.allowed:
        return {
            "verdict": "deny",
            "tool_name": tool_name,
            "reason": decision.reason,
            "redirect_hint": decision.redirect_hint,
            "run": None,
        }
    try:
        from wengcheng_sandbox import run_snippet  # 懒加载：仅在放行后导入
    except ImportError as exc:  # pragma: no cover - 环境相关
        raise ImportError(_INSTALL_HINT) from exc
    result = run_snippet(code, policy)
    return {
        "verdict": "allow",
        "tool_name": tool_name,
        "run": result.to_dict(),
    }
