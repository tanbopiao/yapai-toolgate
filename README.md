<!-- mcp-name: io.github.tanbopiao/yapai-toolgate -->
# 牙牌 · 工具准入门（yapai-toolgate）

[![治理工具链](https://img.shields.io/badge/%E6%B2%BB%E7%90%86%E5%B7%A5%E5%85%B7%E9%93%BE-%E5%8D%81%E4%BA%8C%E4%BB%93%E4%B8%BB%E9%93%BE-blue)](https://www.huodouai.com/whitepaper/governance-toolchain-20261230.html)

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
会话级工具 allow-list：智能体只见「在牌」的工具，无牌调用一律拒之门外，并引至正途。纯标准库，零第三方依赖，MIT 协议。

## 道统出处

明代朝参牙牌：官员无牌不得入禁门，牌面写明职衔，失牌者罚，牙牌导其应到处。映射到智能体工具治理：

| 牙牌 | 实现 |
| --- | --- |
| 发牌 | `issue()`：把工具列入本会话允许清单（allow-list 签发） |
| 验牌 | `check()`：每次调用前核验，在牌放行、无牌即拒 |
| 引至正途 | deny 附 `redirect_hint`，提示改用哪些在牌工具 |
| 无牌者不得入 | 零在牌时 fail-closed：门全关，任何调用都拒 |
| 巡牌清册 | `audit_log()`：每次验牌留痕，可回查 |
| 缴牌 | `revoke()`：缴回后该工具立即失格 |
| 在牌清册 | `visible_tools()`：智能体视角只看见在牌工具 |

## 快速上手

```python
from yapai_toolgate import ToolRoster, ToolGate

roster = ToolRoster()
gate = ToolGate(roster)

# 会话主管发牌
roster.issue("search_web", description="网页检索", redirect_hint="优先用 search_web")

# 智能体视角：只见在牌工具
gate.visible_tools()          # ['search_web']

# 调用前验牌
decision = gate.check("search_web")
if decision.allowed:
    ...  # 放行
else:
    print(decision.redirect_hint)  # 无牌：拒之门外并引至正途

# 巡牌
gate.audit_log()              # 每次验牌的留痕
```

## 与瓮城沙箱的分工

- **瓮城**（wengcheng-sandbox）管**执行**：不可信代码进沙箱跑，控的是运行时。
- **牙牌**管**可见性与准入**：会话级工具白名单，控的是智能体能看见、能请求什么。

两者是互补层：牙牌做工具面的前置收窄，瓮城做执行时的硬隔离。

## 诚实的边界

- **只鉴别牌，不鉴别人**：门不判断调用者身份，只判断工具是否在牌。
- **redirect 只是提示，不强制**：引路文案由发牌方提供，门不代执行、不重写调用。
- **单会话内存态**：清册与巡牌记录不落盘，进程结束即散；需要持久化请自行外接。
- **不是鉴权框架**：不替代身份认证、密钥管理与网络层隔离。

## 预期集成点

- **瓮城沙箱的工具面收窄前置层**：进沙箱前先用牙牌裁剪可用工具面。
- **ai-action-gate 的 L0 只读工具可见性裁剪**：牙牌提供会话内 allow-list 正本与验牌接口。

验活方式：调用方接入 `issue` / `check` / `visible_tools` 三接口并留存调用记录（`audit_log`），列入回访名单。

## 瓮城桥接（可选）

牙牌可作为瓮城沙箱（wengcheng-sandbox）工具面的前置验牌层：代码入瓮前先验牌，无牌一律不入瓮。桥接为可选能力，瓮城未安装时牙牌核心功能不受影响（懒加载，双方零依赖核心不变）。

```python
from yapai_toolgate import ToolGate, ToolRoster
from yapai_toolgate.wengcheng_bridge import gated_run_snippet

roster = ToolRoster()
gate = ToolGate(roster)
roster.issue("wengcheng.run_snippet")  # 发牌后该工具才可入瓮

result = gated_run_snippet(code, gate=gate, tool_name="wengcheng.run_snippet")
# verdict="deny"：代码不进沙箱，附 reason 与 redirect_hint
# verdict="allow"：已验牌放行，run 为瓮城执行结果
```

验牌记录照常写入牙牌 `audit_log`，瓮城侧无需感知牙牌存在。

## 归属声明

本仓收编 arXiv:2612.04470（TagOut）的机制级理念，检索日期 2026-12-09。实现为本仓独立编写，与原论文作者无隶属关系。

## 自检与测试

```bash
python selftest.py          # 10 项快检
python -m unittest discover tests -v   # 单元测试
```

## 许可

MIT


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is yapai-toolgate?**
牙牌 · 工具准入门（yapai-toolgate） (yapai-toolgate) — 会话级工具 allow-list：智能体只见「在牌」的工具，无牌调用一律拒之门外，并引至正途。纯标准库，零第三方依赖，MIT 协议。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

<!-- ECOSYSTEM:START -->
---
**生态导航**：本作品属于 [元枢工具货架](https://github.com/tanbopiao)（44 件 MCP，自动聚合）。
同门：[tanze](https://github.com/tanbopiao/tanze)（深研） · [pialuo](https://github.com/tanbopiao/pialuo)（网页提取） · [wengu](https://github.com/tanbopiao/wengu)（跨会话记忆） · [jiwei](https://github.com/tanbopiao/jiwei)（像素特效） · [constraint-runtime](https://github.com/tanbopiao/constraint-runtime)（约束治理） · [agent-eval-engine](https://github.com/tanbopiao/agent-eval-engine)（可验证评测） · [全部作品](https://github.com/tanbopiao)
<!-- ECOSYSTEM:END -->

## Agent 一键接入

```bash
# 安装与使用见 README 快速开始节
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
