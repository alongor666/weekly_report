# CLAUDE.md

本文件与 [AGENTS.md](AGENTS.md) 保持同步，面向默认加载 `CLAUDE.md` 的 Agent 工具提供等价入口。仓级完整规则、按需入口映射与未决口径清单以 [AGENTS.md](AGENTS.md) 为单一事实源；若两处表述存在细节差异，以代码实现和 [AGENTS.md](AGENTS.md) 为准。

## 核心代码事实

- **可执行主线**：Python 3 + Pandas + NumPy，核心脚本为 `generate_report_v2.py`（默认读取当前目录 `.` 的 `*保单第*周变动成本明细表.csv`）、`analyze_new_energy_trucks.py`（默认读取 `2025年保单/`，副本位于 `.claude/skills/analyzing-new-energy-trucks/scripts/analyze_new_energy_trucks.py`）和遗留脚本 `generate_report.py`（默认读取当前目录 `.`）。
- **编码实况**：脚本均固定使用 `utf-8-sig`，**未实现**自动回退 `GBK`/`GB2312`。
- **文档与代码边界**：`参考文档/` 源于早期 Next.js/TypeScript 看板设计稿，可参考字段与公式定义，但不代表当前 Python 实现；`.claude/skills/` 中仅 `analyzing-new-energy-trucks/SKILL.md` 与 `loading-insurance-data/SKILL.md` 为标准目录技能，顶层其余平铺 `.md` 为历史草案。

## 非谈判红线

1. **隐私与数据安全**：禁止提交或泄露真实业务明细 CSV、个人隐私、`.env` 与凭据；开发测试仅用隔离合成数据。
2. **业务隔离与未决口径**：保持 2024/2025 保单年度隔离与过滤 `本部`；涉及出险率公式、评级分档文案、新能源货车筛选字段或默认数据目录差异（详见 [AGENTS.md](AGENTS.md#32-未决业务口径遇相关需求先向用户确认不得静默改写)）时，先请用户裁决，不静默修改代码口径。
3. **权限与真实性**：未获明确授权不合并主干、不强推、不外发、不删除既有非本次创建资产；如实区分已实现、实测通过、实测失败与未执行，不以固定格式/行数代替真实校验，遇缺失入口按 [AGENTS.md](AGENTS.md#5-按需入口与入口缺失降级) 降级并报告。

## 校验与常用入口

```bash
# Skills 与本地引用校验
python3 .claude/skills/validate_skills.py
bash .claude/skills/validate_skills_simple.sh

# 隔离样例与合成数据测试
python3 -m unittest discover -s tests -v

# 业务分析脚本（需具备输入数据目录后运行）
python3 generate_report_v2.py
python3 analyze_new_energy_trucks.py
```

详细按需参考文档与缺失降级路径见 [AGENTS.md](AGENTS.md) 与 [.claude/skills/README.md](.claude/skills/README.md)。
