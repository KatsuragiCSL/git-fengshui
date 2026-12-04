"""Deterministic Chinese Almanac (Tung Shing / 通勝) for software engineering rituals."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from git_fengshui.elements import Locale

HEAVENLY_STEMS = (
    ("甲", "Jia (Yang Wood)"),
    ("乙", "Yi (Yin Wood)"),
    ("丙", "Bing (Yang Fire)"),
    ("丁", "Ding (Yin Fire)"),
    ("戊", "Wu (Yang Earth)"),
    ("己", "Ji (Yin Earth)"),
    ("庚", "Geng (Yang Metal)"),
    ("辛", "Xin (Yin Metal)"),
    ("壬", "Ren (Yang Water)"),
    ("癸", "Gui (Yin Water)"),
)

EARTHLY_BRANCHES = (
    ("子", "Zi (Rat)"),
    ("丑", "Chou (Ox)"),
    ("寅", "Yin (Tiger)"),
    ("卯", "Mao (Rabbit)"),
    ("辰", "Chen (Dragon)"),
    ("巳", "Si (Snake)"),
    ("午", "Wu (Horse)"),
    ("未", "Wei (Goat)"),
    ("申", "Shen (Monkey)"),
    ("酉", "You (Rooster)"),
    ("戌", "Xu (Dog)"),
    ("亥", "Hai (Pig)"),
)

# (officer_zh, officer_en, rating_zh, rating_en, good_zh, avoid_zh, good_en, avoid_en)
DAY_OFFICERS = (
    (
        "建日", "Establish Day", "中吉", "Favorable",
        ("git init 開新坑", "寫 RFC 畫大餅"),
        ("改 legacy code", "星期五部署"),
        ("git init a new side project", "Draft ambitious RFCs"),
        ("Touch legacy PHP", "Deploy on Friday"),
    ),
    (
        "除日", "Remove Day", "吉", "Auspicious",
        ("刪舊 branch", "清除技術債", "重構"),
        ("加新 dependency", "寫全局變數"),
        ("Prune stale branches", "Delete dead code", "Refactor"),
        ("Add another npm dependency", "Introduce global state"),
    ),
    (
        "滿日", "Full Day", "大吉", "Supreme",
        ("收工食大餐", "Merge 大 PR", "開會攞 credit"),
        ("Drop Table", "減薪"),
        ("Merge giant PRs", "Claim credit in standup", "Leave on time"),
        ("DROP TABLE", "Skip backups"),
    ),
    (
        "平日", "Balance Day", "平", "Neutral",
        ("寫 Unit Test", "補 README 文件"),
        ("立 Flag 話五分鐘搞掂",),
        ("Write unit tests", "Update README docs"),
        ("Say 'this will only take 5 minutes'",),
    ),
    (
        "定日", "Stable Day", "吉", "Auspicious",
        ("Lock version", "定 Architecture", "Tag release"),
        ("臨時改需求", "Hotfix"),
        ("Pin dependency versions", "Tag a release", "Freeze schemas"),
        ("Scope creep", "YOLO hotfixes"),
    ),
    (
        "執日", "Initiate Day", "平", "Neutral",
        ("捉 Bug", "開 Profiler 查 Memory Leak"),
        ("無視 Linter 警告",),
        ("Hunt race conditions", "Profile memory leaks"),
        ("Silence linter warnings with @ts-ignore",),
    ),
    (
        "破日", "Destruction Day", "凶", "Ominous",
        ("rm -rf node_modules", "推倒重寫"),
        ("Deploy Production", "改 DB Schema"),
        ("rm -rf node_modules", "Burn it down and rewrite"),
        ("Deploy to production", "Run DB migrations"),
    ),
    (
        "危日", "Danger Day", "凶", "Ominous",
        ("買保險", "做 Backup", "提早放工"),
        ("force push main", "唔測直接上線"),
        ("Verify backups", "Renew on-call sanity", "Log off early"),
        ("git push --force main", "Ship without tests"),
    ),
    (
        "成日", "Success Day", "大吉", "Supreme",
        ("上線 Launch", "出 Release", "問老細加人工"),
        ("亂改 Regex",),
        ("Launch to production", "Cut v1.0", "Ask for a raise"),
        ("Edit production regexes",),
    ),
    (
        "收日", "Receive Day", "吉", "Auspicious",
        ("Close Issue", "收尾交貨", "Merge PR"),
        ("開新微服務",),
        ("Close stale issues", "Ship sprint deliverables", "Merge PRs"),
        ("Spin up a new microservice",),
    ),
    (
        "開日", "Open Day", "吉", "Auspicious",
        ("開新 Repo", "Open Source 發佈"),
        ("關機唔 Save",),
        ("Open-source a repo", "Kick off greenfield work"),
        ("Close terminal without committing",),
    ),
    (
        "閉日", "Close Day", "凶", "Ominous",
        ("Silent Mode 潛水", "拒絕開會", "放 AL"),
        ("Production Migration", "答應幫人睇電腦"),
        ("Enable Do Not Disturb", "Decline meetings", "Take PTO"),
        ("Production migrations", "Fix your coworker's printer"),
    ),
)

_EPOCH = date(1900, 1, 1)


@dataclass(frozen=True)
class AlmanacReading:
    target_date: date
    ganzhi: str
    officer: str
    rating: str
    good_for: tuple[str, ...]
    avoid: tuple[str, ...]
    friday_warning: str | None


def read_almanac(target_date: date | None = None, lang: Locale = "en") -> AlmanacReading:
    d = target_date or date.today()
    days_since_epoch = (d - _EPOCH).days
    stem_zh, stem_en = HEAVENLY_STEMS[days_since_epoch % 10]
    branch_zh, branch_en = EARTHLY_BRANCHES[(10 + days_since_epoch) % 12]
    off_zh, off_en, rat_zh, rat_en, good_zh, avoid_zh, good_en, avoid_en = DAY_OFFICERS[
        days_since_epoch % 12
    ]

    ganzhi = f"{stem_en} / {branch_en}" if lang == "en" else f"{stem_zh}{branch_zh}日"
    officer = off_en if lang == "en" else off_zh
    rating = rat_en if lang == "en" else rat_zh
    good_for = good_en if lang == "en" else good_zh
    avoid = avoid_en if lang == "en" else avoid_zh

    friday_warning = None
    if d.weekday() == 4:
        if lang == "en":
            friday_warning = (
                "WARNING: It is Friday! Ancient Almanac Law forbids Friday deploys — "
                "violation summons weekend PagerDuty demons."
            )
            if rating in {"Supreme", "Auspicious", "Favorable"}:
                rating = "Neutral (Dampened by Friday Sha Qi)"
        else:
            friday_warning = "⚠️ 今日係星期五！通勝鐵律：逢五忌部署，否則週末必定 On-call。"
            if rating in {"大吉", "吉", "中吉"}:
                rating = "平（星期五煞氣沖減）"

    return AlmanacReading(
        target_date=d,
        ganzhi=ganzhi,
        officer=officer,
        rating=rating,
        good_for=good_for,
        avoid=avoid,
        friday_warning=friday_warning,
    )
