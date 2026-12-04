"""Commit SHA-1 numerology oracle and real Git lucky-hash miner."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from enum import Enum

from git_fengshui.elements import Locale


class FortuneLevel(Enum):
    GREAT_FORTUNE = ("大吉 (上上籤 — 立即上線)", "Supreme Fortune (Ship Immediately)")
    GOOD_FORTUNE = ("中吉 (吉星高照)", "Favorable (Good Qi)")
    NEUTRAL = ("平 (尚算穩妥)", "Neutral (Acceptable)")
    UNLUCKY = ("凶 (諸事不宜)", "Ominous (Proceed With Caution)")
    CURSED = ("大凶 (煞氣沖天 — 禁止 Merge)", "Cursed (Severe Bad Omen — Merge Blocked)")

    def label(self, lang: Locale) -> str:
        return self.value[1] if lang == "en" else self.value[0]


@dataclass(frozen=True)
class HashReading:
    commit_hash: str
    score: int
    fortune: FortuneLevel
    notes: tuple[str, ...]


@dataclass(frozen=True)
class MiningResult:
    old_hash: str
    new_hash: str
    attempts: int
    talisman: str
    payload: bytes


CURSED_WORDS = ("dead", "beef", "fade", "bad", "444")
LUCKY_PREFIXES: tuple[tuple[str, int, str, str], ...] = (
    (
        "8888",
        45,
        "開頭四連 8888，紫微星降臨，升職加薪在望！",
        "Quadruple-8 prefix (8888): Imperial Prosperity! Promotion and zero pager alerts ahead.",
    ),
    (
        "888",
        35,
        "開頭 888（發發發），上上籤！",
        "Triple-8 prefix (888): Supreme wealth and rock-solid CI builds.",
    ),
    (
        "168",
        30,
        "開頭 168（一路發），部署順風順水！",
        "168 prefix ('prosper all the way'): Smooth deployments guaranteed.",
    ),
    (
        "666",
        25,
        "開頭 666（六六大順），零 Bug 護體！",
        "666 prefix (Chinese lucky 'everything flows smoothly'): Frictionless merges.",
    ),
    (
        "88",
        18,
        "開頭 88，雙喜臨門。",
        "Double-8 prefix (88): Double fortune.",
    ),
    (
        "8",
        8,
        "開頭見 8，財運不錯。",
        "Opens with 8: Mild prosperity Qi.",
    ),
)


def read_hash(commit_hash: str, lang: Locale = "en") -> HashReading:
    h = commit_hash.strip().lower()
    short = h[:8]
    score = 65
    notes: list[str] = []

    for prefix, bonus, msg_zh, msg_en in LUCKY_PREFIXES:
        if h.startswith(prefix):
            score += bonus
            notes.append(f"[+{bonus}] {msg_en if lang == 'en' else msg_zh}")
            break

    if h.startswith("4"):
        score -= 40
        if lang == "en":
            notes.append("[-40] Hash opens with '4' (sounds like 'death'): Severe Sha Qi — forbidden omen!")
        else:
            notes.append("[-40] Hash 以「4」開頭，煞氣直沖命門，大忌！")

    four_count = short.count("4")
    if four_count >= 2:
        penalty = four_count * 15
        score -= penalty
        if lang == "en":
            notes.append(f"[-{penalty}] Short hash `{short}` traps {four_count} occurrences of '4' — heavy Yin energy.")
        else:
            notes.append(f"[-{penalty}] 短 Hash `{short}` 內含 {four_count} 個「4」，陰氣極重。")
    elif four_count == 1 and not h.startswith("4"):
        score -= 10
        if lang == "en":
            notes.append(f"[-10] Short hash `{short}` contains a '4' — minor turbulence ahead.")
        else:
            notes.append(f"[-10] 短 Hash `{short}` 帶「4」，小有波折。")

    eight_count = short.count("8")
    if eight_count >= 2:
        bonus = eight_count * 6
        score += bonus
        if lang == "en":
            notes.append(f"[+{bonus}] Short hash `{short}` gathers {eight_count} auspicious '8's.")
        else:
            notes.append(f"[+{bonus}] 短 Hash `{short}` 聚 {eight_count} 個「8」，吉星高照。")

    for word in CURSED_WORDS:
        if word in h[:12]:
            score -= 30
            if lang == "en":
                notes.append(f"[-30] Ominous hex word `{word}` lurks in prefix — high risk of prod incident.")
            else:
                notes.append(f"[-30] Hash 暗藏凶字 `{word}`，恐有 Production 血光之災。")

    if not notes:
        notes.append(
            "Calm hexagram — neither cursed nor particularly blessed."
            if lang == "en"
            else "卦象平和，無大喜亦無大凶。"
        )

    score = max(0, min(100, score))
    if score >= 90:
        fortune = FortuneLevel.GREAT_FORTUNE
    elif score >= 75:
        fortune = FortuneLevel.GOOD_FORTUNE
    elif score >= 55:
        fortune = FortuneLevel.NEUTRAL
    elif score >= 35:
        fortune = FortuneLevel.UNLUCKY
    else:
        fortune = FortuneLevel.CURSED

    return HashReading(
        commit_hash=h,
        score=score,
        fortune=fortune,
        notes=tuple(notes),
    )


def git_commit_sha1(payload: bytes) -> str:
    header = f"commit {len(payload)}\0".encode("ascii")
    return hashlib.sha1(header + payload).hexdigest()


_EXISTING_TALISMAN_RE = re.compile(rb"\nFengShui-Talisman: [^\n]+\n?$")


def _strip_existing_talisman(payload: bytes) -> bytes:
    cleaned = _EXISTING_TALISMAN_RE.sub(b"\n", payload)
    if not cleaned.endswith(b"\n"):
        cleaned += b"\n"
    return cleaned


def mine_blessed_commit(
    raw_commit_payload: bytes,
    prefix: str = "888",
    forbid_four: bool = True,
    max_attempts: int = 500_000,
) -> MiningResult:
    """Mine a real Git commit payload whose SHA-1 starts with `prefix`."""
    target = prefix.lower()
    if not re.fullmatch(r"[0-9a-f]{1,6}", target):
        raise ValueError(f"Invalid hex prefix {prefix!r}: must be 1-6 hex characters.")
    if forbid_four and "4" in target:
        raise ValueError("Cannot demand a '4' in prefix while forbidding '4'!")

    old_hash = git_commit_sha1(raw_commit_payload)
    base = _strip_existing_talisman(raw_commit_payload)
    if not base.endswith(b"\n\n"):
        base += b"\n"

    for attempt in range(1, max_attempts + 1):
        talisman = f"0x{attempt:x}"
        candidate = base + f"FengShui-Talisman: {talisman}\n".encode("ascii")
        digest = git_commit_sha1(candidate)
        if digest.startswith(target) and (not forbid_four or "4" not in digest[:8]):
            return MiningResult(
                old_hash=old_hash,
                new_hash=digest,
                attempts=attempt,
                talisman=talisman,
                payload=candidate,
            )

    raise RuntimeError(
        f"Failed to mine auspicious prefix {target!r} within {max_attempts} attempts. "
        "Try a shorter prefix (e.g. '888' or '88')."
    )
