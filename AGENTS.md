# AGENTS.md

本文件是 `alongor666/weekly_report` 的仓级 Agent 指令唯一事实源（`CLAUDE.md` 同步承接本文件）。本仓遵循全局行为规约；本文件仅补充本仓真实代码事实、业务边界、按需入口与可观察验收条件，不复制其他项目的业务规则或授权。

## 1. 仓库定位与代码事实（代码优先）

本仓可执行主线为 **Python 3 + Pandas + NumPy** 车险周报与新能源货车分析脚本，所有运行行为以源码为准：

| 脚本 | 实际默认数据目录 | 实际读取编码 | 定位 |
|---|---|---|---|
| `generate_report_v2.py` | 当前工作目录 `.`（`InsuranceDataLoaderV2.__init__` 忽略参数默认值 `"处理后/"`） | `utf-8-sig` | V2.0 主报告脚本（含周期检测、当周值差值、趋势、新能源货车、报告输出） |
| `analyze_new_energy_trucks.py` | `2025年保单/` | `utf-8-sig` | 新能源货车专项分析脚本（`.claude/skills/analyzing-new-energy-trucks/scripts/analyze_new_energy_trucks.py` 为同步副本） |
| `generate_report.py` | 当前工作目录 `.`（固定 `TARGET_WEEK = 44`） | `utf-8-sig` | V1.0 遗留报告脚本 |
| `new_energy_truck_analysis.py` | 硬编码本机桌面绝对路径 | `utf-8-sig` | 历史遗留脚本，不作默认入口 |

关键事实边界：
- **非自动编码回退**：上述脚本均固定使用 `encoding='utf-8-sig'`，未实现 `GBK`/`GB2312` 自动回退；遇编码错误须核查源文件编码或显式处理。
- **脚本与 Skills 关系**：`generate_report_v2.py` 为单体脚本，运行时不动态加载 `.claude/skills/`；`.claude/skills/` 仅作 Agent 按需操作指南与配套工具。
- **参考文档边界**：`参考文档/` 主要来源于早期 Next.js/TypeScript 看板设计稿（提及 `src/`、`LocalStorage`、`node analyze-codebase.js`），字段字典与公式可作业务参考，但不是本仓 Python 脚本的实际运行实现。
- **Skills 生效范围**：仅 `.claude/skills/analyzing-new-energy-trucks/SKILL.md` 与 `.claude/skills/loading-insurance-data/SKILL.md` 为标准目录技能；`.claude/skills/` 顶层其余平铺 `.md` 为历史草案（部分含不兼容字段或失效脚本路径），不作为默认执行依据。

## 2. 安全、隐私与权限红线

- **严禁真实业务数据外泄或入库**：禁止读取/打印非任务必需的真实业务明细 CSV、个人隐私、`.env`、凭据或密钥；`.gitignore` 已忽略 `*.csv` 与 `*.zip`，不得强制提交真实数据。开发与自动化测试统一使用隔离合成数据。
- **变更授权边界**：分支开发、合成数据测试、指令与文档修复可在授权任务内推进；主干合并、强推、外部通知、发布、删除非本次创建的既有资产（含历史周报、参考归档、历史平铺草案）或覆写既有业务报告，均须逐事获得明确授权。

## 3. 已确认业务规则与未决口径

### 3.1 已确认并直接遵循的规则
- **年度隔离**：2024 保单与 2025 保单分别独立分析，不混合统计。
- **机构过滤**：统计与报告默认排除 `third_level_organization == "本部"`。
- **数据命名与输出**：常见明细文件命名 `{年份}保单第{周次}周变动成本明细表.csv`，输出报告默认写入 `周报/` 目录。

### 3.2 未决业务口径（遇相关需求先向用户确认，不得静默改写）
以下差异在源码与文档间客观存在；在用户明确裁决前，不得擅自修改计算公式或评级阈值，涉及报告时须标注所用口径：
1. **出险率公式**：`core_calculations.md` 写满期出险率 `(赔案件数/保单件数)/(满期保费/签单保费)`，`参考文档/03_technical_design/core_calculations.md` 写 `赔案件数/满期保单数`，而 `generate_report_v2.py` 实算 `claim_case_count / (policy_count + 1) * 100`。
2. **风险评级分档与文案**：`率值指标区间状态值配置.md` 用 5 档（卓越/健康/预警/危险/高危），`generate_report_v2.py` 用 5 档（优秀/良好/中等/预警/危险），`analyzing-new-energy-trucks/SKILL.md` 速查表为 4 档，`reference/risk_thresholds.md` 为 6 档。
3. **新能源货车筛选口径**：`analyze_new_energy_trucks.py` 筛选 `is_new_energy_vehicle == True` 且 `business_type_category` 包含 `"货车"`；历史草案 `insurance-new-energy-truck-analyzer.md` 写 `customer_category_3 == "营业货车"`。
4. **默认数据目录不统一**：`generate_report_v2.py` / `generate_report.py` 读当前目录 `.`，而 `analyze_new_energy_trucks.py` 读 `2025年保单/`。

## 4. 判断、执行与纠错原则

- **意图辨识**：结合语境区分纯讨论/咨询、明确委托（含礼貌问句式委托）与暂停状态；不机械按标点或固定话术判意图。暂停后收到“进度如何”等状态查询仅汇报现状，不视作恢复执行或新增授权。
- **事实核查与纠错**：用户质疑或文档与源码冲突时，以源码和实测输出为准，如实说明依据并坚持事实或修正错误，不无条件迎合。
- **诚实汇报状态**：严格区分**已实现、实测通过、实测失败、未执行**。缺少数据文件、依赖或权限时如实报阻断原因，禁止降标求过、跳过失败断言或将未执行项记为通过。
- **避免僵化模板**：报告或技能结构服务于当前业务目标（如结论清晰、口径可追溯、建议可落地），不把固定标题名、字数、行数或 emoji 当成硬门禁。

## 5. 按需入口与入口缺失降级

按任务需要加载对应文档；**若目标入口不存在或与代码漂移，立即按“缺失替代路径”核对源码并如实说明，禁止假定缺失脚本存在**：

| 触发场景 | 按需入口 | 缺失或漂移时的替代路径 |
|---|---|---|
| 核对 26 个 CSV 字段定义与约束 | [data_architecture.md](参考文档/03_technical_design/data_architecture.md) | 从 `generate_report_v2.py` 与 `analyze_new_energy_trucks.py` 实际读取列反推并向用户提示 |
| 查询 16 项 KPI 公式与 50 周制说明 | [core_calculations.md](core_calculations.md)、[03_technical_design/core_calculations.md](参考文档/03_technical_design/core_calculations.md) | 以 `generate_report_v2.py` 的 `InsuranceKpiCalculatorV2` 实算为准，口径差异交用户裁决 |
| 查询率值状态区间配置 | [率值指标区间状态值配置.md](率值指标区间状态值配置.md) | 核对 `generate_report_v2.py` 与 `generate_report.py` 实际阈值函数 |
| 参考分析表达与建议结构 | [麦肯锡级业务分析方法论.md](docs/methodology/麦肯锡级业务分析方法论.md) | 仅作表达与分析参考，不作强制模板 |
| 查看或维护仓内 Skills | [.claude/skills/README.md](.claude/skills/README.md) | 直接检查 `.claude/skills/*/SKILL.md` 与对应根目录脚本 |
| 执行数据加载指南 | [loading-insurance-data/SKILL.md](.claude/skills/loading-insurance-data/SKILL.md) | 回退至 `generate_report_v2.py` 的 `InsuranceDataLoaderV2` |
| 执行新能源货车分析指南 | [analyzing-new-energy-trucks/SKILL.md](.claude/skills/analyzing-new-energy-trucks/SKILL.md) | 直接使用根目录 `analyze_new_energy_trucks.py` 及其 `reference/` 文档 |

## 6. 常用命令与可观察验收条件

```bash
# 1. 校验 Skills 结构、frontmatter、本地引用实存性与副本同步
python3 .claude/skills/validate_skills.py
bash .claude/skills/validate_skills_simple.sh

# 2. 运行仓内隔离样例与合成数据测试（不依赖真实业务 CSV）
python3 -m unittest discover -s tests -v

# 3. 业务报告脚本（仅在具备对应输入数据时按需运行）
python3 generate_report_v2.py
python3 analyze_new_energy_trucks.py
```

验收条件：
- 修改指令、Skill 或校验器后，两条 Skills 校验命令与 `unittest` 须全部实跑通过（退出码为 0），且 `AGENTS.md` / `CLAUDE.md` / Skills 内本地相对路径无断链。
- 若同步修改 `analyze_new_energy_trucks.py`，须同步更新 `.claude/skills/analyzing-new-energy-trucks/scripts/analyze_new_energy_trucks.py`（或经授权改为单一入口）。
- 未做独立对照实验时，不得宣称模型行为或效果已提升，只陈述已验证的工程与契约事实。
