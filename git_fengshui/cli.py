"""CLI for git-fengshui (supports English, Traditional Chinese / Cantonese, and ANSI colors)."""

from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import date
from pathlib import Path

from git_fengshui.almanac import AlmanacReading, read_almanac
from git_fengshui.ansi import BOLD, CYAN, DIM, GREEN, RED, YELLOW, Styler, should_use_color
from git_fengshui.elements import Element, ElementReport, Locale, analyze_elements
from git_fengshui.git_ops import (
    GitRepoError,
    get_head_hash,
    get_raw_commit,
    list_tracked_files,
    move_head_soft,
    write_commit_object,
)
from git_fengshui.hash_oracle import FortuneLevel, HashReading, mine_blessed_commit, read_hash


def _configure_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _render_bar(count: int, total: int, el: Element, styler: Styler, width: int = 20) -> str:
    if total == 0:
        return styler.dim("░" * width)
    filled = round((count / total) * width)
    return styler.element(el, "█" * filled) + styler.dim("░" * (width - filled))


def _style_note(note: str, styler: Styler) -> str:
    if note.startswith("[+"):
        return styler.paint(note, GREEN)
    if note.startswith("[-"):
        return styler.paint(note, RED)
    return note


def _format_audit(
    repo: Path,
    elements: ElementReport,
    hash_reading: HashReading,
    almanac: AlmanacReading,
    lang: Locale,
    styler: Styler,
) -> str:
    lines: list[str] = []
    overall = round((elements.score + hash_reading.score) / 2)
    score_color = GREEN if overall >= 75 else (YELLOW if overall >= 55 else RED)

    if lang == "en":
        rule = styler.gold("============================================================")
        lines.append(rule)
        lines.append(styler.gold(f"  ☯  git-fengshui Geomantic Audit — {repo.resolve().name}"))
        lines.append(rule)
        lines.append(f"{styler.bold('[Overall Feng Shui Index]')} {styler.paint(f'{overall}/100', BOLD, score_color)}")
        lines.append("")
        lines.append(f"{styler.paint('[1. HEAD Commit Divination]', BOLD, CYAN)} {styler.bold(hash_reading.commit_hash[:12])}")
        lines.append(
            f"  Verdict : {styler.fortune(hash_reading.fortune, hash_reading.fortune.label(lang))} ({hash_reading.score}/100)"
        )
        for note in hash_reading.notes:
            lines.append(f"  - {_style_note(note, styler)}")
        lines.append("")
        lines.append(
            f"{styler.paint('[2. Five Elements (Wu Xing) Balance]', BOLD, CYAN)} "
            f"({elements.total_classified} classified files, score {elements.score}/100)"
        )
        for el in Element:
            cnt = elements.counts[el]
            pct = (cnt / elements.total_classified * 100) if elements.total_classified else 0.0
            bar = _render_bar(cnt, elements.total_classified, el, styler)
            label = styler.element(el, f"{el.en:<5} ({el.zh})")
            lines.append(f"  {label} [{bar}] {cnt:>3} ({pct:4.1f}%)")
        for adv in elements.advice:
            lines.append(f"  * {adv}")
        lines.append("")
        lines.append(
            f"{styler.paint('[3. Engineering Almanac]', BOLD, CYAN)} {almanac.target_date.isoformat()} — "
            f"{styler.bold(almanac.officer)} ({almanac.rating})"
        )
        lines.append(f"  Sexagenary Day : {almanac.ganzhi}")
        lines.append(f"  Auspicious For : {styler.paint(', '.join(almanac.good_for), GREEN)}")
        lines.append(f"  Avoid Today    : {styler.paint(', '.join(almanac.avoid), RED)}")
        if almanac.friday_warning:
            lines.append(f"  {styler.warning(almanac.friday_warning)}")
    else:
        rule = styler.gold("========================================================")
        lines.append(rule)
        lines.append(styler.gold(f"  ☯  git-fengshui 風水勘察報告 — {repo.resolve().name}"))
        lines.append(rule)
        lines.append(f"{styler.bold('【綜合風水指數】')} {styler.paint(f'{overall}/100', BOLD, score_color)}")
        lines.append("")
        lines.append(f"{styler.paint('【一、HEAD Commit 批命】', BOLD, CYAN)} {styler.bold(hash_reading.commit_hash[:12])}")
        lines.append(
            f"  卦象：{styler.fortune(hash_reading.fortune, hash_reading.fortune.label(lang))} ({hash_reading.score}/100)"
        )
        for note in hash_reading.notes:
            lines.append(f"  - {_style_note(note, styler)}")
        lines.append("")
        lines.append(
            f"{styler.paint('【二、Repo 五行佈局】', BOLD, CYAN)} (已分類 {elements.total_classified} 個檔案，得分 {elements.score}/100)"
        )
        for el in Element:
            cnt = elements.counts[el]
            pct = (cnt / elements.total_classified * 100) if elements.total_classified else 0.0
            bar = _render_bar(cnt, elements.total_classified, el, styler)
            label = styler.element(el, f"{el.zh} ({el.en:<5})")
            lines.append(f"  {label} [{bar}] {cnt:>3} ({pct:4.1f}%)")
        for adv in elements.advice:
            lines.append(f"  * {adv}")
        lines.append("")
        lines.append(
            f"{styler.paint('【三、今日通勝】', BOLD, CYAN)} {almanac.target_date.isoformat()} "
            f"{styler.bold(almanac.ganzhi)}（{almanac.officer} · {almanac.rating}）"
        )
        lines.append(f"  宜：{styler.paint('、'.join(almanac.good_for), GREEN)}")
        lines.append(f"  忌：{styler.paint('、'.join(almanac.avoid), RED)}")
        if almanac.friday_warning:
            lines.append(f"  {styler.warning(almanac.friday_warning)}")

    return "\n".join(lines)


def _format_pr_markdown(
    elements: ElementReport,
    hash_reading: HashReading,
    almanac: AlmanacReading,
    lang: Locale,
) -> str:
    overall = round((elements.score + hash_reading.score) / 2)
    if lang == "en":
        rows = [
            "## git-fengshui PR Auspiciousness Report",
            "",
            f"**Overall Feng Shui Index:** `{overall}/100` | **HEAD Verdict:** {hash_reading.fortune.label(lang)}",
            "",
            "| Dimension | Reading | Score |",
            "| --- | --- | --- |",
            f"| Commit SHA-1 (`{hash_reading.commit_hash[:8]}`) | {hash_reading.notes[0]} | {hash_reading.score}/100 |",
            f"| Five Elements (Wu Xing) | {elements.advice[0]} | {elements.score}/100 |",
            f"| Almanac ({almanac.officer}) | Good: {', '.join(almanac.good_for)} / Avoid: {', '.join(almanac.avoid)} | {almanac.rating} |",
        ]
    else:
        rows = [
            "## git-fengshui PR 風水審核報告",
            "",
            f"**綜合風水指數：** `{overall}/100` ｜ **HEAD 卦象：** {hash_reading.fortune.label(lang)}",
            "",
            "| 維度 | 批命結果 | 評分 |",
            "| --- | --- | --- |",
            f"| Commit SHA-1 (`{hash_reading.commit_hash[:8]}`) | {hash_reading.notes[0]} | {hash_reading.score}/100 |",
            f"| 五行佈局 | {elements.advice[0]} | {elements.score}/100 |",
            f"| 今日通勝 ({almanac.ganzhi}) | 宜：{'、'.join(almanac.good_for)} ／ 忌：{'、'.join(almanac.avoid)} | {almanac.rating} |",
        ]
    if almanac.friday_warning:
        rows.append("")
        rows.append(f"> {almanac.friday_warning}")
    return "\n".join(rows)


def _make_styler(args: argparse.Namespace, force_plain: bool = False) -> Styler:
    if force_plain:
        return Styler(enabled=False)
    return Styler(
        enabled=should_use_color(
            force_color=getattr(args, "color", False),
            no_color=getattr(args, "no_color", False),
        )
    )


def _cmd_audit(args: argparse.Namespace) -> int:
    lang: Locale = args.lang
    repo = Path(args.repo)
    files = list_tracked_files(repo)
    head_hash = get_head_hash(repo)
    elements = analyze_elements(files, lang=lang)
    hash_reading = read_hash(head_hash, lang=lang)
    almanac = read_almanac(date.fromisoformat(args.date) if args.date else None, lang=lang)
    styler = _make_styler(args, force_plain=args.markdown)

    if args.markdown:
        print(_format_pr_markdown(elements, hash_reading, almanac, lang))
    else:
        print(_format_audit(repo, elements, hash_reading, almanac, lang, styler))

    if args.strict and hash_reading.fortune in {FortuneLevel.CURSED, FortuneLevel.UNLUCKY}:
        if lang == "en":
            msg = "\n[BLOCKED] Severe Sha Qi detected! Run `git fengshui bless` to realign your commit hash before merging."
        else:
            msg = "\n[BLOCKED] 煞氣太重，嚴禁 Merge！請先執行 `git fengshui bless --lang zh` 改運。"
        print(msg, file=sys.stderr)
        return 1
    return 0


def _cmd_bless(args: argparse.Namespace) -> int:
    lang: Locale = args.lang
    repo = Path(args.repo)
    styler = _make_styler(args)
    raw_commit = get_raw_commit(repo, "HEAD")

    started = time.perf_counter()
    result = mine_blessed_commit(
        raw_commit,
        prefix=args.prefix,
        forbid_four=not args.allow_four,
        max_attempts=args.max_attempts,
    )
    elapsed = time.perf_counter() - started
    reading = read_hash(result.new_hash, lang=lang)
    blessed_display = styler.highlight_prefix(result.new_hash, args.prefix)
    verdict_display = styler.fortune(reading.fortune, reading.fortune.label(lang))

    if lang == "en":
        print(f"Original Hash  : {styler.dim(result.old_hash)}")
        print(f"Blessed Hash   : {blessed_display}")
        print(f"Talisman       : {styler.paint(f'FengShui-Talisman: {result.talisman}', CYAN)}")
        print(f"Attempts / Time: {result.attempts:,} hashes ({elapsed:.3f}s)")
        print(f"New Verdict    : {verdict_display} ({reading.score}/100)")
    else:
        print(f"原 Commit Hash : {styler.dim(result.old_hash)}")
        print(f"改運後 Hash    : {blessed_display}")
        print(f"靈符編號       : {styler.paint(f'FengShui-Talisman: {result.talisman}', CYAN)}")
        print(f"掘礦次數 / 耗時: {result.attempts:,} 次 ({elapsed:.3f}s)")
        print(f"新卦象         : {verdict_display} ({reading.score}/100)")

    if args.dry_run:
        print(
            "\n[--dry-run] Divination complete; HEAD left untouched."
            if lang == "en"
            else "\n[--dry-run] 僅作推演，未修改 HEAD。"
        )
        return 0

    written_hash = write_commit_object(repo, result.payload)
    if written_hash != result.new_hash:
        raise RuntimeError(
            f"SHA-1 mismatch: expected {result.new_hash}, git wrote {written_hash}"
        )
    move_head_soft(repo, written_hash)
    if lang == "en":
        print(styler.paint(f"\nRitual complete! HEAD realigned to auspicious commit `{written_hash[:12]}`.", BOLD, GREEN))
    else:
        print(styler.paint(f"\n法事完成！HEAD 已移至吉星位 `{written_hash[:12]}`。", BOLD, GREEN))
    return 0


def _cmd_almanac(args: argparse.Namespace) -> int:
    lang: Locale = args.lang
    styler = _make_styler(args)
    target = date.fromisoformat(args.date) if args.date else None
    almanac = read_almanac(target, lang=lang)
    if lang == "en":
        print(
            f"Date           : {styler.bold(almanac.target_date.isoformat())} — "
            f"{styler.gold(almanac.officer)} ({almanac.rating})"
        )
        print(f"Sexagenary Day : {almanac.ganzhi}")
        print(f"Auspicious For : {styler.paint(', '.join(almanac.good_for), GREEN)}")
        print(f"Avoid Today    : {styler.paint(', '.join(almanac.avoid), RED)}")
    else:
        print(
            f"日期：{styler.bold(almanac.target_date.isoformat())}  "
            f"{styler.gold(almanac.ganzhi)}（{almanac.officer} · {almanac.rating}）"
        )
        print(f"  宜：{styler.paint('、'.join(almanac.good_for), GREEN)}")
        print(f"  忌：{styler.paint('、'.join(almanac.avoid), RED)}")
    if almanac.friday_warning:
        print(f"  {styler.warning(almanac.friday_warning)}")
    return 0


def _default_lang() -> Locale:
    env_lang = os.environ.get("GIT_FENGSHUI_LANG", "en").lower()
    return "zh" if env_lang.startswith("zh") else "en"


def main(argv: list[str] | None = None) -> int:
    _configure_utf8()
    default_lang = _default_lang()

    root_common = argparse.ArgumentParser(add_help=False)
    root_common.add_argument(
        "--lang",
        choices=("en", "zh"),
        default=default_lang,
        help="Output language: 'en' (English, default) or 'zh' (Traditional Chinese / Cantonese)",
    )
    root_common.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="Disable ANSI terminal colors (also respects NO_COLOR env var)",
    )
    root_common.add_argument(
        "--color",
        action="store_true",
        default=False,
        help="Force ANSI terminal colors even when output is piped",
    )

    sub_common = argparse.ArgumentParser(add_help=False)
    sub_common.add_argument(
        "--lang",
        choices=("en", "zh"),
        default=argparse.SUPPRESS,
        help="Output language: 'en' (English, default) or 'zh' (Traditional Chinese / Cantonese)",
    )
    sub_common.add_argument(
        "--no-color",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Disable ANSI terminal colors (also respects NO_COLOR env var)",
    )
    sub_common.add_argument(
        "--color",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Force ANSI terminal colors even when output is piped",
    )

    parser = argparse.ArgumentParser(
        prog="git-fengshui",
        parents=[root_common],
        description="Metaphysical CI/CD linter: audits Five Elements balance, engineering Almanac, and mines auspicious SHA-1 commit hashes.",
    )
    sub = parser.add_subparsers(dest="command")

    p_audit = sub.add_parser("audit", parents=[sub_common], help="Perform a full Feng Shui audit of a Git repository")
    p_audit.add_argument("--repo", default=".", help="Git repository path")
    p_audit.add_argument("--date", default=None, help="Override date (YYYY-MM-DD)")
    p_audit.add_argument("--markdown", action="store_true", help="Output GitHub PR comment markdown")
    p_audit.add_argument("--strict", action="store_true", help="Exit 1 if HEAD hash is Ominous/Cursed")
    p_audit.set_defaults(func=_cmd_audit)

    p_bless = sub.add_parser("bless", parents=[sub_common], help="Mine an auspicious SHA-1 commit hash for HEAD")
    p_bless.add_argument("--repo", default=".", help="Git repository path")
    p_bless.add_argument("--prefix", default="888", help="Desired lucky hex prefix (default: 888)")
    p_bless.add_argument("--allow-four", action="store_true", help="Allow '4' in short hash")
    p_bless.add_argument("--max-attempts", type=int, default=500_000)
    p_bless.add_argument("--dry-run", action="store_true", help="Mine without rewriting HEAD")
    p_bless.set_defaults(func=_cmd_bless)

    p_almanac = sub.add_parser("almanac", parents=[sub_common], help="Consult today's engineering Almanac (Tung Shing)")
    p_almanac.add_argument("--date", default=None, help="Target date (YYYY-MM-DD)")
    p_almanac.set_defaults(func=_cmd_almanac)

    args = parser.parse_args(argv)
    if args.command is None:
        forward = ["audit", "--lang", args.lang]
        if args.no_color:
            forward.append("--no-color")
        if args.color:
            forward.append("--color")
        args = parser.parse_args(forward)

    try:
        return args.func(args)
    except (GitRepoError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
