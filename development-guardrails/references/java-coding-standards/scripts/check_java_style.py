#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P3C 轻量静态检查：只覆盖可用文本规则可靠判定的高频条款。

用法：
    python check_java_style.py <文件或目录> [--strict]

说明：
    - 仅依赖 Python 3 标准库，不解析 AST，因此存在误报/漏报。
    - 输出为 Markdown，供 AI 或人工复核；通过检查 != 完全符合手册。
    - --strict 在发现【强制】级问题时返回退出码 1。
"""
import argparse
import bisect
import re
import sys
from pathlib import Path

BAR = "——"

CHECKS = [
    ("JAVA-001", "强制", "编程规约/代码格式", "使用 Tab 缩进，应使用 4 个空格"),
    ("JAVA-002", "强制", "编程规约/代码格式", "单行超过 120 个字符"),
    ("JAVA-003", "强制", "编程规约/命名风格", "public 类名与文件名不一致"),
    ("JAVA-004", "强制", "编程规约/命名风格", "包名含大写字母或下划线，应全小写"),
    ("JAVA-005", "强制", "编程规约/命名风格", "类名不符合 UpperCamelCase"),
    ("JAVA-006", "强制", "编程规约/命名风格", "抽象类应以 Abstract 或 Base 开头"),
    ("JAVA-007", "强制", "编程规约/命名风格", "异常类应以 Exception 结尾"),
    ("JAVA-008", "强制", "编程规约/常量定义", "常量名应全大写并用下划线分隔"),
    ("JAVA-009", "强制", "编程规约/命名风格", "数组声明应为 String[] args 形式"),
    ("JAVA-010", "强制", "编程规约/并发处理", "线程池应使用 ThreadPoolExecutor 显式创建，而非 Executors"),
    ("JAVA-011", "强制", "编程规约/并发处理", "线程资源应由线程池提供，避免直接 new Thread / new Timer"),
    ("JAVA-012", "强制", "异常日志/日志规约", "生产代码禁止 System.out / System.err / printStackTrace"),
    ("JAVA-013", "强制", "异常日志/异常处理", "finally 块中不应使用 return"),
    ("JAVA-014", "强制", "编程规约/OOP规约", "禁止使用 new BigDecimal(double) 构造"),
    ("JAVA-015", "强制", "MySQL数据库/SQL语句", "查询字段列表不应使用 *"),
    ("P3C-016", "严重", "P3C 规则 TransactionMustHaveRollbackRule", "@Transactional 建议显式声明 rollbackFor"),
    ("JAVA-017", "推荐", "编程规约/代码格式", "方法总行数超过 80 行，建议拆分"),
]

RULE_MAP = {c[0]: c for c in CHECKS}


def mask_code(src: str) -> str:
    """把字符串、字符与注释替换为空格，保留换行和列位置，降低误报。"""
    out = []
    i, n = 0, len(src)
    state = "code"
    while i < n:
        ch = src[i]
        if state == "code":
            if ch == '"':
                state, out = "str", out + [" "]
            elif ch == "'":
                state, out = "char", out + [" "]
            elif ch == "/" and i + 1 < n and src[i + 1] == "/":
                state, out = "line", out + ["  "]
                i += 1
            elif ch == "/" and i + 1 < n and src[i + 1] == "*":
                state, out = "block", out + ["  "]
                i += 1
            else:
                out.append(ch)
        elif state in ("str", "char"):
            if ch == "\\" and i + 1 < n:
                out.extend("  ")
                i += 1
            elif (state == "str" and ch == '"') or (state == "char" and ch == "'"):
                out.append(" ")
                state = "code"
            else:
                out.append("\n" if ch == "\n" else " ")
        elif state == "line":
            if ch == "\n":
                out.append("\n")
                state = "code"
            else:
                out.append(" ")
        else:  # block comment
            if ch == "*" and i + 1 < n and src[i + 1] == "/":
                out.extend("  ")
                i += 1
                state = "code"
            else:
                out.append("\n" if ch == "\n" else " ")
        i += 1
    return "".join(out)


def line_of(offsets, index):
    return bisect.bisect_right(offsets, index)


def iter_offsets(text):
    offsets = [0]
    for m in re.finditer(r"\n", text):
        offsets.append(m.end())
    return offsets


def check_java(path: Path):
    findings = []
    src = path.read_text(encoding="utf-8", errors="replace")
    masked = mask_code(src)
    lines = src.splitlines()
    offsets = iter_offsets(src)

    def add(rule_id, index, snippet=""):
        level, section, msg = RULE_MAP[rule_id][1:]
        text = snippet or (lines[line_of(offsets, index) - 1].strip() if lines else "")
        findings.append({
            "rule": rule_id, "level": level, "section": section, "msg": msg,
            "line": line_of(offsets, index), "code": text[:120],
        })

    # 文本格式类（使用原始行）
    for idx, line in enumerate(lines, 1):
        if re.match(r"^\s*\t", line):
            findings.append({"rule": "JAVA-001", "level": "强制", "section": RULE_MAP["JAVA-001"][2],
                             "msg": RULE_MAP["JAVA-001"][3], "line": idx, "code": line.strip()[:120]})
        if len(line) > 120:
            findings.append({"rule": "JAVA-002", "level": "强制", "section": RULE_MAP["JAVA-002"][2],
                             "msg": RULE_MAP["JAVA-002"][3], "line": idx, "code": line.strip()[:120]})

    # 命名与结构
    m = re.search(r"\bpublic\s+(?:final\s+|abstract\s+)?(?:class|interface|enum|record)\s+(\w+)", masked)
    if m and m.group(1) != path.stem:
        add("JAVA-003", m.start())

    for m in re.finditer(r"^\s*package\s+([\w.]+)\s*;", masked, re.M):
        if re.search(r"[A-Z_]", m.group(1)):
            add("JAVA-004", m.start(), m.group(0).strip())

    for m in re.finditer(r"\b(?:public\s+|final\s+|abstract\s+)?class\s+(\w+)", masked):
        name = m.group(1)
        if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", name):
            add("JAVA-005", m.start(), "class " + name)
    for m in re.finditer(r"\babstract\s+class\s+(\w+)", masked):
        if not re.match(r"^(Abstract|Base)", m.group(1)):
            add("JAVA-006", m.start(), "abstract class " + m.group(1))
    for m in re.finditer(r"\bclass\s+(\w+)\s+extends\s+\w*(?:Runtime)?Exception\b", masked):
        if not m.group(1).endswith("Exception"):
            add("JAVA-007", m.start(), "class " + m.group(1))

    for m in re.finditer(r"\bstatic\s+final\s+[\w<>\[\],.?\s]+\s+(\w+)\s*=\s*[^;]+;", masked):
        name = m.group(1)
        if name == "serialVersionUID":
            continue
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", name):
            add("JAVA-008", m.start(), m.group(0).strip()[:100])

    for m in re.finditer(r"\b\w+\s+\w+\s*\[\s*\]\s*[=;,)]", masked):
        add("JAVA-009", m.start())

    # 并发与日志
    for m in re.finditer(r"\bExecutors\.\w+\s*\(", masked):
        add("JAVA-010", m.start())
    for m in re.finditer(r"\bnew\s+(Thread|Timer)\s*\(", masked):
        add("JAVA-011", m.start())
    for m in re.finditer(r"\bSystem\.(out|err)\.|\.printStackTrace\s*\(", masked):
        add("JAVA-012", m.start())
    for m in re.finditer(r"\bfinally\s*\{([^{}]*)\breturn\b", masked, re.S):
        add("JAVA-013", m.start())
    for m in re.finditer(r"\bnew\s+BigDecimal\s*\(\s*-?\d+\.\d+", masked):
        add("JAVA-014", m.start())

    # @Transactional：同一注解块内没有 rollbackFor
    for m in re.finditer(r"@Transactional\s*(\([^)]*\))?", masked, re.S):
        if not m.group(1) or "rollbackFor" not in m.group(1):
            add("P3C-016", m.start())

    # 方法长度（推荐）：粗略用大括号配平统计
    for m in re.finditer(r"^\s*(?:public|protected|private)?\s*[\w<>\[\],.?\s]+\s+\w+\s*\([^;{]*\)\s*(?:throws\s+[\w,\s]+)?\{\s*$", masked, re.M):
        start = m.end() - 1
        depth, end = 0, start
        for j in range(start, len(masked)):
            if masked[j] == "{":
                depth += 1
            elif masked[j] == "}":
                depth -= 1
                if depth == 0:
                    end = j
                    break
        if line_of(offsets, end) - line_of(offsets, start) > 80:
            add("JAVA-017", start)

    return findings


def check_sqlish(path: Path):
    findings = []
    text = path.read_text(encoding="utf-8", errors="replace")
    offsets = iter_offsets(text)
    for m in re.finditer(r"\bselect\s+\*\s+from\b", text, re.I):
        idx, line = line_of(offsets, m.start()), ""
        parts = text.splitlines()
        if 0 < idx <= len(parts):
            line = parts[idx - 1].strip()
        findings.append({"rule": "JAVA-015", "level": "强制", "section": RULE_MAP["JAVA-015"][2],
                         "msg": RULE_MAP["JAVA-015"][3], "line": idx, "code": line[:120]})
    return findings


def main():
    ap = argparse.ArgumentParser(description="P3C Java 规范轻量检查")
    ap.add_argument("path", help="Java 文件或目录（也扫描目录下的 .xml / .sql）")
    ap.add_argument("--strict", action="store_true", help="发现强制级问题时退出码为 1")
    args = ap.parse_args()

    root = Path(args.path).resolve()
    files = []
    if root.is_file():
        files = [root]
    elif root.is_dir():
        for p in root.rglob("*"):
            if p.is_file() and p.suffix.lower() in (".java", ".xml", ".sql"):
                files.append(p)
    else:
        print(f"路径不存在：{root}")
        return 2

    all_findings = []
    for f in sorted(files):
        src = f.read_text(encoding="utf-8", errors="replace")
        if f.suffix.lower() == ".java":
            all_findings.extend({"file": f, **x} for x in check_java(f))
        if f.suffix.lower() in (".java", ".xml", ".sql") and re.search(r"select\s+\*", src, re.I):
            all_findings.extend({"file": f, **x} for x in check_sqlish(f))

    all_findings.sort(key=lambda x: (str(x["file"]), x["line"], x["rule"]))
    mandatory = sum(1 for x in all_findings if x["level"] in ("强制", "严重"))
    print(f"# P3C 轻量检查报告 {BAR} {root}")
    print()
    print(f"- 扫描文件：{len(files)}")
    print(f"- 命中：{len(all_findings)}（强制/严重 {mandatory}，推荐 {len(all_findings) - mandatory}）")
    print("- 结果需人工复核；工具通过不代表符合手册全部条款。")
    print()
    print("| 级别 | 规则 | 章节 | 文件:行 | 问题 | 代码片段 |")
    print("| --- | --- | --- | --- | --- | --- |")
    for x in all_findings:
        code = x["code"].replace("|", "\\|").replace("\n", " ")
        print(f"| {x['level']} | {x['rule']} | {x['section']} | {x['file']}:{x['line']} | {x['msg']} | `{code}` |")
    if not all_findings:
        print("| — | — | — | — | 未发现可判定的问题 | — |")

    if args.strict and mandatory:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
