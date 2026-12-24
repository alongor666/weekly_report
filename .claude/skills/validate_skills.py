#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skills 与仓级指令校验工具
验证目标（可观察契约，而非固定标题或字数形式）：
1. 标准目录技能 (<dir>/SKILL.md) 的 YAML frontmatter 合法性与目录名一致性
2. SKILL.md、README.md 及仓级指令（AGENTS.md / CLAUDE.md）中本地相对路径与资源引用的实存性
3. 技能 scripts/*.py 与仓库根目录同名脚本副本的一致性
4. 平铺历史草案与标准目录技能重名时的索引登记情况
"""

from pathlib import Path
from urllib.parse import unquote
import re
import sys
import yaml


FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)")
INLINE_RESOURCE_RE = re.compile(r"`((?:reference|scripts)/[^`\s*{}<>]+)`")


def strip_fenced_code(text: str) -> str:
    """移除围栏代码块，避免把示例命令里的占位路径误判为真实文件引用。"""
    return FENCED_CODE_RE.sub("", text)


def find_broken_local_links(md_file: Path, check_inline_resources: bool = False) -> list[str]:
    """检查 Markdown 文件中所有本地相对路径链接（以及可选的内联 resource 路径）是否真实存在。"""
    content = strip_fenced_code(md_file.read_text(encoding="utf-8"))
    broken: list[str] = []

    for raw_target in MD_LINK_RE.findall(content):
        if raw_target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        path_part = unquote(raw_target.split("#", 1)[0].split("?", 1)[0])
        if not path_part:
            continue
        resolved = (md_file.parent / path_part).resolve()
        if not resolved.exists():
            broken.append(f"断链: {raw_target} -> {resolved}")

    if check_inline_resources:
        for rel_path in INLINE_RESOURCE_RE.findall(content):
            # 跳过明显带变量或目录通配的占位说明
            if any(token in rel_path for token in ("$", "<", ">", "{", "}", "...")):
                continue
            resolved = (md_file.parent / rel_path).resolve()
            if not resolved.exists():
                broken.append(f"缺失引用资源: {rel_path} -> {resolved}")

    return broken


class SkillValidator:
    """Skills 与指令契约验证器"""

    def __init__(self, skills_dir=".", repo_root=None):
        self.skills_dir = Path(skills_dir).resolve()
        if repo_root is not None:
            self.repo_root = Path(repo_root).resolve()
        elif (
            self.skills_dir.name == "skills"
            and self.skills_dir.parent.name == ".claude"
        ):
            self.repo_root = self.skills_dir.parent.parent.resolve()
        else:
            self.repo_root = None

    def validate_all(self) -> bool:
        """执行全部校验并返回真实成败状态。"""
        print("🔍 开始验证 Skills 与本地引用...")
        print("=" * 60)

        skill_files = sorted(
            d / "SKILL.md"
            for d in self.skills_dir.iterdir()
            if d.is_dir() and (d / "SKILL.md").exists()
        )

        if not skill_files:
            print("❌ 未找到任何 <skill-dir>/SKILL.md 文件")
            return False

        print(f"✅ 发现 {len(skill_files)} 个标准目录 skill\n")

        all_passed = True
        for skill_file in skill_files:
            if not self.validate_skill(skill_file):
                all_passed = False

        if not self.validate_index_and_collisions(skill_files):
            all_passed = False

        if self.repo_root is not None:
            if not self.validate_repo_instructions():
                all_passed = False

        print("\n" + "=" * 60)
        if all_passed:
            print("✅ 全部校验通过")
        else:
            print("❌ 校验失败，请修复上方列出的问题")

        return all_passed

    def validate_skill(self, skill_file: Path) -> bool:
        """验证单个标准目录 skill。"""
        skill_dir = skill_file.parent
        skill_name = skill_dir.name
        print(f"📋 验证: {skill_name}")

        passed = True
        issues: list[str] = []

        content = skill_file.read_text(encoding="utf-8")

        # 1. 严格校验 YAML frontmatter（必须闭合且为字典）
        yaml_match = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", content, re.DOTALL)
        if not yaml_match:
            issues.append("❌ 缺少或未闭合 YAML frontmatter")
            passed = False
        else:
            try:
                frontmatter = yaml.safe_load(yaml_match.group(1))
            except yaml.YAMLError as e:
                frontmatter = None
                issues.append(f"❌ YAML 格式错误: {e}")
                passed = False

            if passed and not isinstance(frontmatter, dict):
                issues.append("❌ YAML frontmatter 解析结果不是键值映射")
                passed = False

            if isinstance(frontmatter, dict):
                name = frontmatter.get("name")
                if not isinstance(name, str) or not name.strip():
                    issues.append("❌ 缺少或为空的 name 字段")
                    passed = False
                else:
                    if len(name) > 64:
                        issues.append(f"❌ name 长度 {len(name)} 超过 64 字符")
                        passed = False
                    if not re.match(r"^[a-z0-9-]+$", name):
                        issues.append("❌ name 格式不正确（仅允许小写字母、数字和连字符）")
                        passed = False
                    if name != skill_name:
                        issues.append(
                            f"❌ frontmatter name ({name}) 与目录名 ({skill_name}) 不一致"
                        )
                        passed = False

                desc = frontmatter.get("description")
                if not isinstance(desc, str) or not desc.strip():
                    issues.append("❌ 缺少或为空的 description 字段")
                    passed = False
                elif len(desc) > 1024:
                    issues.append(f"❌ description 长度 {len(desc)} 超过 1024 字符")
                    passed = False

        # 2. 本地相对链接与资源引用实存性校验
        for broken in find_broken_local_links(skill_file, check_inline_resources=True):
            issues.append(f"❌ {broken}")
            passed = False

        # 3. 检查子目录统计（仅作信息展示）
        line_count = len(content.splitlines())
        print(f"  ℹ️  主文件行数: {line_count}")

        reference_dir = skill_dir / "reference"
        if reference_dir.exists():
            ref_files = sorted(reference_dir.glob("*.md"))
            print(f"  ✅ reference/: {len(ref_files)} 个文档")
            for ref_file in ref_files:
                for broken in find_broken_local_links(ref_file):
                    issues.append(f"❌ {ref_file.name} {broken}")
                    passed = False
        else:
            print("  ℹ️  无 reference/ 目录")

        scripts_dir = skill_dir / "scripts"
        if scripts_dir.exists():
            script_files = sorted(scripts_dir.glob("*.py"))
            print(f"  ✅ scripts/: {len(script_files)} 个脚本")
            # 4. 校验与仓库根目录同名脚本副本的一致性
            if self.repo_root is not None:
                for script_file in script_files:
                    root_copy = self.repo_root / script_file.name
                    if root_copy.exists():
                        if script_file.read_bytes() != root_copy.read_bytes():
                            issues.append(
                                f"❌ 脚本副本漂移: {script_file.relative_to(self.repo_root)} "
                                f"与根目录 {root_copy.name} 内容不一致"
                            )
                            passed = False
                        else:
                            print(f"  ✅ 副本同步: {script_file.name} 与根目录一致")
        else:
            print("  ℹ️  无 scripts/ 目录")

        for issue in issues:
            print(f"  {issue}")

        print("  ✅ 验证通过\n" if passed else "  ❌ 验证失败\n")
        return passed

    def validate_index_and_collisions(self, skill_files: list[Path]) -> bool:
        """检查 README.md 本地链接和平铺同名文件冲突登记。"""
        print("📁 检查索引与平铺文件冲突...")
        print("=" * 60)

        passed = True
        readme = self.skills_dir / "README.md"
        readme_text = ""
        if readme.exists():
            print("✅ 总索引: README.md 存在")
            readme_text = readme.read_text(encoding="utf-8")
            for broken in find_broken_local_links(readme):
                print(f"  ❌ README.md {broken}")
                passed = False
        else:
            print("ℹ️  未找到 README.md 索引文件")

        dir_names = {sf.parent.name for sf in skill_files}
        flat_mds = sorted(
            p for p in self.skills_dir.glob("*.md") if p.name != "README.md"
        )
        if flat_mds:
            print(f"ℹ️  发现 {len(flat_mds)} 个顶层平铺 .md 文件（非标准目录 skill）")
            for flat in flat_mds:
                if flat.stem in dir_names:
                    if readme.exists() and flat.name not in readme_text:
                        print(
                            f"  ❌ 同名冲突未在 README.md 登记: {flat.name} 与目录技能 {flat.stem}/ 重名"
                        )
                        passed = False
                    else:
                        print(
                            f"  ⚠️  存在历史同名平铺文件（已在 README.md 标注）: {flat.name}"
                        )

        return passed

    def validate_repo_instructions(self) -> bool:
        """校验仓库根目录 AGENTS.md 与 CLAUDE.md 的存在性与本地相对链接。"""
        print("\n📄 检查仓级指令文件...")
        print("=" * 60)

        passed = True
        for name in ("AGENTS.md", "CLAUDE.md"):
            doc = self.repo_root / name
            if not doc.exists():
                print(f"  ℹ️  未发现仓级指令文件: {name}")
                continue
            broken_links = find_broken_local_links(doc)
            if broken_links:
                for broken in broken_links:
                    print(f"  ❌ {name} {broken}")
                passed = False
            else:
                print(f"  ✅ {name} 本地链接检查通过")

        return passed


def main():
    """CLI 入口。"""
    import argparse

    parser = argparse.ArgumentParser(description="校验 Skills 与仓级指令本地引用契约")
    parser.add_argument(
        "skills_dir",
        nargs="?",
        default=str(Path(__file__).parent),
        help="Skills 目录路径（默认本脚本所在目录）",
    )
    parser.add_argument(
        "--repo-root",
        default=None,
        help="可选仓库根目录（用于检查根脚本副本同步与 AGENTS.md/CLAUDE.md 链接）",
    )
    args = parser.parse_args()

    validator = SkillValidator(args.skills_dir, repo_root=args.repo_root)
    all_passed = validator.validate_all()
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
