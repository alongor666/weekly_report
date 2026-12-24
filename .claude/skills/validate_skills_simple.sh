#!/usr/bin/env bash
# Skills 简易校验脚本（真实返回退出码，消除假绿）

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_DIR="${1:-$SCRIPT_DIR}"

if [ ! -d "$SKILLS_DIR" ]; then
    echo "❌ Skills 目录不存在: $SKILLS_DIR"
    exit 1
fi

echo "🔍 验证 Skills 目录: $SKILLS_DIR"
echo "======================================"

all_passed=0

if [ -f "$SKILLS_DIR/README.md" ]; then
    echo "✅ 总索引: README.md 存在"
else
    echo "ℹ️  无 README.md 索引"
fi

skill_count=0
for dir in "$SKILLS_DIR"/*/; do
    [ ! -d "$dir" ] && continue
    if [ -f "${dir}SKILL.md" ]; then
        skill_count=$((skill_count + 1))
    fi
done

if [ "$skill_count" -eq 0 ]; then
    echo "❌ 未找到任何 <skill-dir>/SKILL.md"
    exit 1
fi

echo "✅ 标准目录 Skills 总数: $skill_count"
echo ""

for dir in "$SKILLS_DIR"/*/; do
    [ ! -d "$dir" ] && continue
    skill_name="$(basename "$dir")"
    [[ "$skill_name" == "archive" ]] && continue
    [ ! -f "${dir}SKILL.md" ] && continue

    skill_file="${dir}SKILL.md"
    skill_passed=0
    echo "📋 验证: $skill_name"

    line_count="$(wc -l < "$skill_file" | tr -d ' ')"
    echo "  ℹ️  主文件行数: ${line_count} 行"

    # 1. 检查 YAML frontmatter 起始与闭合
    first_line="$(head -n 1 "$skill_file" | tr -d '\r')"
    closing_line="$(tail -n +2 "$skill_file" | grep -nE '^---\r?$' | head -n 1 | cut -d: -f1)"
    if [ "$first_line" = "---" ] && [ -n "$closing_line" ]; then
        echo "  ✅ YAML frontmatter 闭合正常"
        frontmatter="$(sed -n "2,$((closing_line))p" "$skill_file")"

        name_val="$(printf '%s\n' "$frontmatter" | sed -n 's/^name:[[:space:]]*//p' | head -n 1 | tr -d '\r"' | tr -d "'")"
        if [ -z "$name_val" ]; then
            echo "  ❌ 缺少或为空的 name 字段"
            skill_passed=1
        elif ! printf '%s' "$name_val" | grep -Eq '^[a-z0-9-]+$'; then
            echo "  ❌ name 格式非法: $name_val"
            skill_passed=1
        elif [ "$name_val" != "$skill_name" ]; then
            echo "  ❌ name ($name_val) 与目录名 ($skill_name) 不一致"
            skill_passed=1
        else
            echo "  ✅ name: $name_val"
        fi

        desc_val="$(printf '%s\n' "$frontmatter" | sed -n 's/^description:[[:space:]]*//p' | head -n 1 | tr -d '\r' | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')"
        if [ -z "$desc_val" ] || [ "$desc_val" = '""' ] || [ "$desc_val" = "''" ]; then
            echo "  ❌ 缺少或为空的 description 字段"
            skill_passed=1
        else
            echo "  ✅ description 字段存在"
        fi
    else
        echo "  ❌ 缺少或未闭合 YAML frontmatter"
        skill_passed=1
    fi

    # 2. 检查非代码块中的 reference/ 与 scripts/ 本地引用是否真实存在
    refs="$(awk '
        /^```/ { in_code = !in_code; next }
        !in_code { print }
    ' "$skill_file" | grep -oE '(^|[^/A-Za-z0-9_.-])(reference|scripts)/[A-Za-z0-9_./-]+' | sed -E 's/^[^rs]*//' | sort -u || true)"

    if [ -n "$refs" ]; then
        while IFS= read -r ref_path; do
            [ -z "$ref_path" ] && continue
            if [ ! -e "${dir}${ref_path}" ]; then
                echo "  ❌ 缺失引用资源: ${ref_path}"
                skill_passed=1
            fi
        done <<< "$refs"
    fi

    # 3. 统计子目录
    if [ -d "${dir}reference" ]; then
        ref_count="$(find "${dir}reference" -maxdepth 1 -name '*.md' | wc -l | tr -d ' ')"
        echo "  ✅ reference/: ${ref_count} 个文档"
    else
        echo "  ℹ️  无 reference/ 目录"
    fi

    if [ -d "${dir}scripts" ]; then
        script_count="$(find "${dir}scripts" -maxdepth 1 -name '*.py' | wc -l | tr -d ' ')"
        echo "  ✅ scripts/: ${script_count} 个脚本"
    else
        echo "  ℹ️  无 scripts/ 目录"
    fi

    if [ "$skill_passed" -eq 0 ]; then
        echo "  ✅ 验证通过"
    else
        echo "  ❌ 验证失败"
        all_passed=1
    fi
    echo ""
done

echo "======================================"
if [ "$all_passed" -eq 0 ]; then
    echo "✅ 全部 Skills 验证通过"
else
    echo "❌ Skills 验证失败"
fi

exit "$all_passed"
