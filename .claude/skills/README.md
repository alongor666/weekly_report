# 保险业务分析 Skills 目录

> **项目**: 车险周报生成系统（`alongor666/weekly_report`）
> **仓级主指令**: [AGENTS.md](../../AGENTS.md)（[CLAUDE.md](../../CLAUDE.md) 同步）
> **最后更新**: 2026-12-24

## Skills 概览（标准目录技能）

仅以下采用 `<skill-name>/SKILL.md` 目录结构的技能可被标准 Skills 发现与校验器纳管：

| Skill | 功能 | 状态 | 实际包含资源 |
|---|---|---|---|
| [analyzing-new-energy-trucks](analyzing-new-energy-trucks/SKILL.md) | 新能源货车专项分析 | ✅ 可用 | `SKILL.md`、`reference/kpi_definitions.md`、`reference/risk_thresholds.md`、`scripts/analyze_new_energy_trucks.py` |
| [loading-insurance-data](loading-insurance-data/SKILL.md) | 保险数据加载与预处理指南 | ✅ 可用（纯指南） | 仅 `SKILL.md`（实际加载逻辑见 [generate_report_v2.py](../../generate_report_v2.py)） |

> 说明：原计划的 `calculating-insurance-kpis` 尚未拆分为独立目录技能，当前 KPI 计算由根目录 [generate_report_v2.py](../../generate_report_v2.py) 中的 `InsuranceKpiCalculatorV2` 实现；口径差异与未决项见 [AGENTS.md](../../AGENTS.md)。

---

## 标准目录技能说明

### 1. `analyzing-new-energy-trucks`

- **主文件**: [analyzing-new-energy-trucks/SKILL.md](analyzing-new-energy-trucks/SKILL.md)
- **参考文档**:
  - [analyzing-new-energy-trucks/reference/kpi_definitions.md](analyzing-new-energy-trucks/reference/kpi_definitions.md)
  - [analyzing-new-energy-trucks/reference/risk_thresholds.md](analyzing-new-energy-trucks/reference/risk_thresholds.md)
- **配套脚本**: [analyzing-new-energy-trucks/scripts/analyze_new_energy_trucks.py](analyzing-new-energy-trucks/scripts/analyze_new_energy_trucks.py)（与根目录 [analyze_new_energy_trucks.py](../../analyze_new_energy_trucks.py) 保持内容同步，由 `validate_skills.py` 校验）
- **默认数据目录**: `2025年保单/`（UTF-8-SIG）

### 2. `loading-insurance-data`

- **主文件**: [loading-insurance-data/SKILL.md](loading-insurance-data/SKILL.md)
- **子目录状态**: 当前无 `scripts/` 与 `reference/` 子目录。
- **替代与实际入口**:
  - 字段架构（26 字段）：[参考文档/03_technical_design/data_architecture.md](../../参考文档/03_technical_design/data_architecture.md)
  - 实际加载器实现：[generate_report_v2.py](../../generate_report_v2.py)（`InsuranceDataLoaderV2`，默认读取当前目录 `.`）

---

## 历史平铺草案文件（非生效入口）

以下 9 个位于 `.claude/skills/` 顶层的平铺 `.md` 文件为早期迭代遗留草案，**不符合 `*/SKILL.md` 标准目录结构，不参与运行时技能发现，也不作默认执行依据**（其中部分草案含与本仓 26 字段不兼容的占位字段或不存在的脚本路径；在获得仓库维护者明确授权前保留原样，待后续统一归档或清理）：

- `loading-insurance-data.md`（已被目录技能 `loading-insurance-data/SKILL.md` 取代）
- `insurance-new-energy-truck-analyzer.md`（已被目录技能 `analyzing-new-energy-trucks/SKILL.md` 取代，且筛选字段口径与现行脚本不一致）
- `insurance-data-loader.md`、`insurance-data-loader-v2.md`、`insurance-kpi-calculator.md`（使用 `claim_id`/`paid_amount`/`exposure` 等非本仓 26 字段占位结构）
- `generating-weekly-reports.md`、`insurance-weekly-report-assembler.md`、`mckinsey-business-analysis-framework.md`（轻量代码模板草案）
- `insurance-requirements-designer.md`（需求设计 HTML 草案，含未创建的 `scripts/collect_requirements.py` 等占位命令）

---

## 校验与测试命令

可从仓库根目录直接执行（无需切换目录）：

```bash
python3 .claude/skills/validate_skills.py
bash .claude/skills/validate_skills_simple.sh
python3 -m unittest discover -s tests -v
```

---

## 核心参考文档

- [AGENTS.md](../../AGENTS.md) - 仓级 Agent 指令唯一事实源
- [data_architecture.md](../../参考文档/03_technical_design/data_architecture.md) - 26 字段定义
- [core_calculations.md](../../core_calculations.md) - KPI 计算公式说明
- [Claude skills最佳结构.md](../../开发文档/Claude%20skills最佳结构.md) - Skills 结构参考
- [skills最佳实例.md](../../开发文档/skills最佳实例.md) - Skills 示例参考
- [V2.0_项目完成总结.md](../../V2.0_项目完成总结.md) - V2.0 总结

---

## 核心必需字段速查

原始 CSV 关键字段（完整 26 字段见 [data_architecture.md](../../参考文档/03_technical_design/data_architecture.md)）：

| 字段 | 类型 | 说明 |
|---|---|---|
| `policy_start_year` | int | 保单年度（2024/2025） |
| `third_level_organization` | str | 三级机构名称（分析时默认排除 `本部`） |
| `business_type_category` | str | 业务类型 |
| `is_new_energy_vehicle` | bool | 是否新能源（`True`/`False`） |
| `signed_premium_yuan` | float | 签单保费 |
| `matured_premium_yuan` | float | 满期保费 |
| `reported_claim_payment_yuan` | float | 已报告赔款 |
| `expense_amount_yuan` | float | 费用金额 |
| `policy_count` | int | 保单件数 |
| `claim_case_count` | int | 赔案件数 |
