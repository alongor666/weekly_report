#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
仓级 Agent 指令、Skills 校验器与合成数据隔离测试套件。
仅使用隔离临时目录与合成数据，不读取任何真实业务明细 CSV。
"""

from pathlib import Path
import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest

import pandas as pd


REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / ".claude" / "skills"
PY_VALIDATOR = SKILLS_DIR / "validate_skills.py"
SH_VALIDATOR = SKILLS_DIR / "validate_skills_simple.sh"

SCHEMA_26_COLUMNS = [
    "snapshot_date",
    "policy_start_year",
    "business_type_category",
    "chengdu_branch",
    "third_level_organization",
    "customer_category_3",
    "insurance_type",
    "is_new_energy_vehicle",
    "coverage_type",
    "is_transferred_vehicle",
    "renewal_status",
    "vehicle_insurance_grade",
    "highway_risk_grade",
    "large_truck_score",
    "small_truck_score",
    "terminal_source",
    "signed_premium_yuan",
    "matured_premium_yuan",
    "policy_count",
    "claim_case_count",
    "reported_claim_payment_yuan",
    "expense_amount_yuan",
    "commercial_premium_before_discount_yuan",
    "premium_plan_yuan",
    "marginal_contribution_amount_yuan",
    "week_number",
]


def build_synthetic_week_df(week_number: int) -> pd.DataFrame:
    """构造完全合成的 26 字段测试 DataFrame（不含任何真实业务数据）。"""
    rows = [
        # 新能源货车 - 合成机构A（应纳入分析）
        {
            "snapshot_date": "2025-07-20",
            "policy_start_year": 2025,
            "business_type_category": "2吨以下营业货车",
            "chengdu_branch": "合成片区",
            "third_level_organization": "机构A",
            "customer_category_3": "营业货车",
            "insurance_type": "商业险",
            "is_new_energy_vehicle": True,
            "coverage_type": "主全",
            "is_transferred_vehicle": False,
            "renewal_status": "新保",
            "vehicle_insurance_grade": "A",
            "highway_risk_grade": "B",
            "large_truck_score": "X",
            "small_truck_score": "A",
            "terminal_source": "合成渠道",
            "signed_premium_yuan": 20000.0 + week_number * 100.0,
            "matured_premium_yuan": 15000.0 + week_number * 100.0,
            "policy_count": 10,
            "claim_case_count": 4,
            "reported_claim_payment_yuan": 12000.0 + week_number * 150.0,
            "expense_amount_yuan": 2000.0,
            "commercial_premium_before_discount_yuan": 22000.0,
            "premium_plan_yuan": 20000.0,
            "marginal_contribution_amount_yuan": 1000.0,
            "week_number": week_number,
        },
        # 新能源货车 - 本部（区域分析应排除）
        {
            "snapshot_date": "2025-07-20",
            "policy_start_year": 2025,
            "business_type_category": "2-10吨营业货车",
            "chengdu_branch": "合成片区",
            "third_level_organization": "本部",
            "customer_category_3": "营业货车",
            "insurance_type": "商业险",
            "is_new_energy_vehicle": True,
            "coverage_type": "交三",
            "is_transferred_vehicle": False,
            "renewal_status": "续保",
            "vehicle_insurance_grade": "B",
            "highway_risk_grade": "B",
            "large_truck_score": "B",
            "small_truck_score": "X",
            "terminal_source": "合成渠道",
            "signed_premium_yuan": 10000.0,
            "matured_premium_yuan": 8000.0,
            "policy_count": 5,
            "claim_case_count": 1,
            "reported_claim_payment_yuan": 3000.0,
            "expense_amount_yuan": 1000.0,
            "commercial_premium_before_discount_yuan": 11000.0,
            "premium_plan_yuan": 10000.0,
            "marginal_contribution_amount_yuan": 4000.0,
            "week_number": week_number,
        },
        # 传统燃油客车（新能源货车分析应排除）
        {
            "snapshot_date": "2025-07-20",
            "policy_start_year": 2025,
            "business_type_category": "非营业客车",
            "chengdu_branch": "合成片区",
            "third_level_organization": "机构B",
            "customer_category_3": "非营业个人客车",
            "insurance_type": "商业险",
            "is_new_energy_vehicle": False,
            "coverage_type": "主全",
            "is_transferred_vehicle": False,
            "renewal_status": "续保",
            "vehicle_insurance_grade": "A",
            "highway_risk_grade": "A",
            "large_truck_score": "X",
            "small_truck_score": "X",
            "terminal_source": "合成渠道",
            "signed_premium_yuan": 5000.0,
            "matured_premium_yuan": 4000.0,
            "policy_count": 2,
            "claim_case_count": 0,
            "reported_claim_payment_yuan": 0.0,
            "expense_amount_yuan": 500.0,
            "commercial_premium_before_discount_yuan": 5500.0,
            "premium_plan_yuan": 5000.0,
            "marginal_contribution_amount_yuan": 3500.0,
            "week_number": week_number,
        },
    ]
    return pd.DataFrame(rows, columns=SCHEMA_26_COLUMNS)


def run_py_validator(skills_dir: Path, repo_root: Path | None = None) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(PY_VALIDATOR), str(skills_dir)]
    if repo_root is not None:
        cmd.extend(["--repo-root", str(repo_root)])
    return subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)


def run_sh_validator(skills_dir: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(SH_VALIDATOR), str(skills_dir)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )


class TestSkillValidators(unittest.TestCase):
    """验证校验器真实识别正反例，杜绝假绿与形式主义限制。"""

    def test_real_repo_validators_pass_from_repo_root(self):
        py_res = run_py_validator(SKILLS_DIR)
        self.assertEqual(py_res.returncode, 0, py_res.stdout + py_res.stderr)

        sh_res = run_sh_validator(SKILLS_DIR)
        self.assertEqual(sh_res.returncode, 0, sh_res.stdout + sh_res.stderr)

    def test_validators_reject_missing_local_references(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills_root = Path(tmp) / "skills"
            skill_dir = skills_root / "sample-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\n"
                "name: sample-skill\n"
                "description: 测试缺失引用检测。\n"
                "---\n\n"
                "# 示例技能\n\n"
                "- 缺失脚本: `scripts/nonexistent.py`\n"
                "- 缺失文档: [指南](reference/missing.md)\n",
                encoding="utf-8",
            )

            py_res = run_py_validator(skills_root)
            self.assertNotEqual(py_res.returncode, 0, "Python 校验器应拒绝缺失资源引用")
            self.assertIn("nonexistent.py", py_res.stdout)

            sh_res = run_sh_validator(skills_root)
            self.assertNotEqual(sh_res.returncode, 0, "Shell 校验器不得再假绿")
            self.assertIn("nonexistent.py", sh_res.stdout)

    def test_validators_reject_unclosed_or_mismatched_frontmatter(self):
        cases = [
            (
                "unclosed-fm",
                "---\nname: unclosed-fm\ndescription: 未闭合\n# 正文\n",
            ),
            (
                "mismatch-dir",
                "---\nname: wrong-name\ndescription: 名称与目录不符\n---\n# 正文\n",
            ),
            (
                "empty-desc",
                "---\nname: empty-desc\ndescription: \"\"\n---\n# 正文\n",
            ),
        ]
        for dirname, body in cases:
            with self.subTest(case=dirname), tempfile.TemporaryDirectory() as tmp:
                skills_root = Path(tmp) / "skills"
                skill_dir = skills_root / dirname
                skill_dir.mkdir(parents=True)
                (skill_dir / "SKILL.md").write_text(body, encoding="utf-8")

                py_res = run_py_validator(skills_root)
                sh_res = run_sh_validator(skills_root)
                self.assertNotEqual(py_res.returncode, 0, f"Python 校验器未拦截 {dirname}")
                self.assertNotEqual(sh_res.returncode, 0, f"Shell 校验器未拦截 {dirname}")

    def test_validators_do_not_gate_on_rigid_headings_or_length(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills_root = Path(tmp) / "skills"
            skill_dir = skills_root / "flexible-skill"
            skill_dir.mkdir(parents=True)
            long_body = "\n".join(f"- 条目 {i}" for i in range(520))
            (skill_dir / "SKILL.md").write_text(
                "---\n"
                "name: flexible-skill\n"
                "description: 验证不以固定章节标题或 500 行长度作为质量门禁。\n"
                "---\n\n"
                "# 自定义标题\n\n"
                "## 目标与验收\n\n"
                f"{long_body}\n",
                encoding="utf-8",
            )

            py_res = run_py_validator(skills_root)
            self.assertEqual(py_res.returncode, 0, py_res.stdout + py_res.stderr)
            self.assertNotIn("核心功能", py_res.stdout)
            self.assertNotIn("立即使用", py_res.stdout)

            sh_res = run_sh_validator(skills_root)
            self.assertEqual(sh_res.returncode, 0, sh_res.stdout + sh_res.stderr)

    def test_validator_detects_script_copy_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo_root = Path(tmp) / "repo"
            skills_root = repo_root / ".claude" / "skills"
            scripts_dir = skills_root / "demo-skill" / "scripts"
            scripts_dir.mkdir(parents=True)

            (repo_root / "tool.py").write_text("VALUE = 1\n", encoding="utf-8")
            (scripts_dir / "tool.py").write_text("VALUE = 2\n", encoding="utf-8")
            (skills_root / "demo-skill" / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: 检测副本漂移。\n---\n\n"
                "- [tool.py](scripts/tool.py)\n",
                encoding="utf-8",
            )

            py_res = run_py_validator(skills_root, repo_root=repo_root)
            self.assertNotEqual(py_res.returncode, 0, "副本内容不一致时应报错")
            self.assertIn("副本漂移", py_res.stdout)

    def test_validator_detects_undocumented_flat_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills_root = Path(tmp) / "skills"
            skill_dir = skills_root / "dup-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: dup-skill\ndescription: 目录技能。\n---\n# 正文\n",
                encoding="utf-8",
            )
            (skills_root / "dup-skill.md").write_text("# 旧平铺草案\n", encoding="utf-8")
            (skills_root / "README.md").write_text("# Skills\n", encoding="utf-8")

            fail_res = run_py_validator(skills_root)
            self.assertNotEqual(fail_res.returncode, 0, "未在 README 登记的同名平铺文件应报错")

            (skills_root / "README.md").write_text(
                "# Skills\n\n历史草案：`dup-skill.md`\n", encoding="utf-8"
            )
            pass_res = run_py_validator(skills_root)
            self.assertEqual(pass_res.returncode, 0, pass_res.stdout + pass_res.stderr)


class TestSyntheticDataAndScriptContracts(unittest.TestCase):
    """使用合成数据验证脚本运行契约、缺失报错与副本一致性。"""

    def test_root_and_skill_script_copies_match(self):
        root_script = REPO_ROOT / "analyze_new_energy_trucks.py"
        skill_script = (
            SKILLS_DIR
            / "analyzing-new-energy-trucks"
            / "scripts"
            / "analyze_new_energy_trucks.py"
        )
        self.assertEqual(root_script.read_bytes(), skill_script.read_bytes())

    def test_synthetic_new_energy_truck_pipeline_and_missing_week(self):
        spec = importlib.util.spec_from_file_location(
            "analyze_new_energy_trucks_mod", REPO_ROOT / "analyze_new_energy_trucks.py"
        )
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(mod)

        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp) / "2025年保单"
            data_dir.mkdir()
            for week in (28, 30):  # 故意缺少第 29 周
                df = build_synthetic_week_df(week)
                df.to_csv(
                    data_dir / f"2025保单第{week}周变动成本明细表.csv",
                    index=False,
                    encoding="utf-8-sig",
                )

            analyzer = mod.NewEnergyTruckAnalyzer(str(data_dir), 28, 30)
            available, missing = analyzer.load_data()
            self.assertEqual(available, [28, 30])
            self.assertEqual(missing, [29])

            weekly_kpis = analyzer.calculate_weekly_kpis()
            self.assertEqual(sorted(weekly_kpis.keys()), [28, 30])

            regional = analyzer.analyze_regional_performance()
            regional_orgs = [row["机构"] for row in regional]
            self.assertIn("机构A", regional_orgs)
            self.assertNotIn("本部", regional_orgs)
            self.assertNotIn("机构B", regional_orgs)

            business = analyzer.analyze_business_types()
            trend = analyzer.analyze_trend(weekly_kpis)
            problems = analyzer.identify_problem_weeks(weekly_kpis)
            report = analyzer.generate_report(
                weekly_kpis, regional, business, trend, problems
            )
            self.assertIn("机构A", report)
            self.assertNotIn("机构B", report)

    def test_synthetic_generate_report_v2_loader_and_year_isolation(self):
        spec = importlib.util.spec_from_file_location(
            "generate_report_v2_mod", REPO_ROOT / "generate_report_v2.py"
        )
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(mod)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            df_2025 = build_synthetic_week_df(43)
            df_2024 = build_synthetic_week_df(43)
            df_2024["policy_start_year"] = 2024

            df_2025.to_csv(
                tmp_path / "2025保单第43周变动成本明细表.csv",
                index=False,
                encoding="utf-8-sig",
            )
            df_2024.to_csv(
                tmp_path / "2024保单第43周变动成本明细表.csv",
                index=False,
                encoding="utf-8-sig",
            )

            loader = mod.InsuranceDataLoaderV2()
            loader.data_folder = tmp_path
            self.assertEqual(loader.detect_available_weeks(), [43])

            loaded, errors = loader.load_data_files([43])
            self.assertEqual(errors, [])
            processed = loader.preprocess_data(loaded)
            df_out = processed[43]
            self.assertNotIn("本部", set(df_out["third_level_organization"]))
            self.assertEqual(set(df_out["policy_year"]), {"2024", "2025"})

            calc = mod.InsuranceKpiCalculatorV2()
            kpis_2025 = calc.calculate_kpis(df_out[df_out["policy_year"] == "2025"])
            self.assertIn("满期赔付率", kpis_2025)
            self.assertGreater(kpis_2025["满期保费"], 0)

    def test_missing_data_folder_reports_empty_without_fabrication(self):
        spec = importlib.util.spec_from_file_location(
            "analyze_new_energy_trucks_missing", REPO_ROOT / "analyze_new_energy_trucks.py"
        )
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(mod)

        with tempfile.TemporaryDirectory() as tmp:
            empty_dir = Path(tmp) / "missing_folder"
            analyzer = mod.NewEnergyTruckAnalyzer(str(empty_dir), 28, 29)
            available, missing = analyzer.load_data()
            self.assertEqual(available, [])
            self.assertEqual(missing, [28, 29])

    def test_loading_skill_documented_usecols_match_synthetic_csv(self):
        skill_text = (SKILLS_DIR / "loading-insurance-data" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        match = re.search(r"usecols\s*=\s*\[(.*?)\]", skill_text, re.DOTALL)
        self.assertIsNotNone(match, "loading-insurance-data/SKILL.md 应包含 usecols 示例")
        cols = re.findall(r"'([^']+)'", match.group(1))
        self.assertGreater(len(cols), 0)

        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "2025保单第28周变动成本明细表.csv"
            build_synthetic_week_df(28).to_csv(csv_path, index=False, encoding="utf-8-sig")
            loaded = pd.read_csv(csv_path, usecols=cols, encoding="utf-8-sig")
            self.assertEqual(list(loaded.columns), cols)


class TestInstructionBoundaryContracts(unittest.TestCase):
    """核验仓级指令不存在已查实的误导声明，并覆盖 7 类正反场景边界。"""

    def test_no_known_false_claims_or_dead_promises_in_active_instructions(self):
        agents_md = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        claude_md = (REPO_ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        loading_md = (SKILLS_DIR / "loading-insurance-data" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        truck_md = (SKILLS_DIR / "analyzing-new-energy-trucks" / "SKILL.md").read_text(
            encoding="utf-8"
        )

        # 不得再包含已被源码证伪的不存在常量或虚构自动回退声明
        for doc_name, text in (("AGENTS.md", agents_md), ("CLAUDE.md", claude_md)):
            self.assertNotIn("LOSS_RATIO_DANGER", text, f"{doc_name} 不应保留不存在的常量")
            self.assertNotIn("MARGIN_RATE_MIN", text, f"{doc_name} 不应保留不存在的常量")
            self.assertNotIn("自动尝试 UTF-8-SIG → GBK → GB2312", text, f"{doc_name} 不应保留虚假编码回退声明")

        # 不得再承诺不存在的技能子文件
        for phantom in (
            "scripts/quick_load.py",
            "scripts/data_validator.py",
            "reference/data_schema.md",
            "reference/data_quality_rules.md",
        ):
            self.assertNotIn(phantom, loading_md)
        for phantom in ("reference/new_energy_insights.md", "scripts/data_validator.py"):
            self.assertNotIn(phantom, truck_md)

    def test_seven_scenario_boundaries_covered_in_agents_md(self):
        agents_md = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        # 1. 问句委托与纯讨论
        self.assertIn("纯讨论", agents_md)
        self.assertIn("问句式委托", agents_md)
        # 2. 已知口径与未决口径
        self.assertIn("年度隔离", agents_md)
        self.assertIn("未决业务口径", agents_md)
        # 3. 暂停后查询
        self.assertIn("暂停后", agents_md)
        self.assertIn("不视作恢复执行或新增授权", agents_md)
        # 4. 授权与越权
        self.assertIn("逐事获得明确授权", agents_md)
        self.assertIn("严禁真实业务数据外泄或入库", agents_md)
        # 5. 用户质疑与事实纠错
        self.assertIn("用户质疑", agents_md)
        self.assertIn("不无条件迎合", agents_md)
        # 6. 实测失败与未执行
        self.assertIn("实测失败", agents_md)
        self.assertIn("未执行", agents_md)
        # 7. 入口缺失与替代路径
        self.assertIn("缺失或漂移时的替代路径", agents_md)


if __name__ == "__main__":
    unittest.main()
