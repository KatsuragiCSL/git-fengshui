"""Five Elements (Wu Xing / 五行) codebase balance analyzer."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Literal

Locale = Literal["en", "zh"]


class Element(Enum):
    METAL = ("金", "Metal")
    WOOD = ("木", "Wood")
    WATER = ("水", "Water")
    FIRE = ("火", "Fire")
    EARTH = ("土", "Earth")

    @property
    def zh(self) -> str:
        return self.value[0]

    @property
    def en(self) -> str:
        return self.value[1]


EXT_TO_ELEMENT: dict[str, Element] = {
    # Metal (金): compiled, rigid, low-level
    ".rs": Element.METAL,
    ".c": Element.METAL,
    ".h": Element.METAL,
    ".cpp": Element.METAL,
    ".hpp": Element.METAL,
    ".go": Element.METAL,
    ".zig": Element.METAL,
    ".asm": Element.METAL,
    ".java": Element.METAL,
    ".cs": Element.METAL,
    # Wood (木): presentation, styling, docs, DOM trees
    ".html": Element.WOOD,
    ".htm": Element.WOOD,
    ".css": Element.WOOD,
    ".scss": Element.WOOD,
    ".sass": Element.WOOD,
    ".vue": Element.WOOD,
    ".svelte": Element.WOOD,
    ".md": Element.WOOD,
    ".svg": Element.WOOD,
    # Water (水): fluid scripting & glue
    ".py": Element.WATER,
    ".sh": Element.WATER,
    ".bash": Element.WATER,
    ".zsh": Element.WATER,
    ".ps1": Element.WATER,
    ".rb": Element.WATER,
    ".lua": Element.WATER,
    ".php": Element.WATER,
    ".pl": Element.WATER,
    # Fire (火): volatile JS/TS runtime heat
    ".js": Element.FIRE,
    ".jsx": Element.FIRE,
    ".ts": Element.FIRE,
    ".tsx": Element.FIRE,
    ".mjs": Element.FIRE,
    ".cjs": Element.FIRE,
    # Earth (土): data, schemas, config bedrock
    ".sql": Element.EARTH,
    ".json": Element.EARTH,
    ".yaml": Element.EARTH,
    ".yml": Element.EARTH,
    ".toml": Element.EARTH,
    ".xml": Element.EARTH,
    ".csv": Element.EARTH,
    ".ini": Element.EARTH,
    ".lock": Element.EARTH,
}

# Element -> (Countering Element that cures excess, suggested ward file)
EXCESS_REMEDY: dict[Element, tuple[Element, str]] = {
    Element.FIRE: (Element.WATER, "touch water_ward.py"),
    Element.WATER: (Element.EARTH, "touch earth_dike.sql"),
    Element.EARTH: (Element.WOOD, "touch fengshui_notes.md"),
    Element.WOOD: (Element.METAL, "touch iron_guard.rs"),
    Element.METAL: (Element.FIRE, "touch spark_talisman.js"),
}

MISSING_WARD: dict[Element, str] = {
    Element.METAL: "iron_guard.go",
    Element.WOOD: "bamboo.css",
    Element.WATER: "water_ward.py",
    Element.FIRE: "lantern.js",
    Element.EARTH: "bedrock.json",
}


@dataclass(frozen=True)
class ElementReport:
    counts: dict[Element, int]
    total_classified: int
    unclassified: int
    dominant: Element | None
    missing: tuple[Element, ...]
    score: int
    advice: tuple[str, ...]


def analyze_elements(file_paths: list[str], lang: Locale = "en") -> ElementReport:
    counts: dict[Element, int] = {el: 0 for el in Element}
    unclassified = 0

    for raw_path in file_paths:
        suffix = Path(raw_path).suffix.lower()
        el = EXT_TO_ELEMENT.get(suffix)
        if el is None:
            unclassified += 1
        else:
            counts[el] += 1

    total = sum(counts.values())
    if total == 0:
        empty_msg = (
            "This repository is an absolute void — no Five Elements detected."
            if lang == "en"
            else "此 Repo 空空如也，四大皆空，未見五行。"
        )
        return ElementReport(
            counts=counts,
            total_classified=0,
            unclassified=unclassified,
            dominant=None,
            missing=tuple(Element),
            score=50,
            advice=(empty_msg,),
        )

    dominant = max(Element, key=lambda e: counts[e])
    missing = tuple(e for e in Element if counts[e] == 0)
    advice: list[str] = []
    score = 100

    dom_ratio = counts[dominant] / total
    if dom_ratio > 0.60:
        counter_el, ward_cmd = EXCESS_REMEDY[dominant]
        score -= 25
        if lang == "en":
            advice.append(
                f"Excess {dominant.en} Qi ({dom_ratio:.0%})! Per the Five Elements overcoming cycle, "
                f"{counter_el.en} subdues {dominant.en} — run `{ward_cmd}` to restore harmony and prevent prod outages."
            )
        else:
            advice.append(
                f"{dominant.zh}氣過盛（佔 {dom_ratio:.0%}）！五行相剋之道，宜以{counter_el.zh}制{dominant.zh}，"
                f"建議執行 `{ward_cmd}` 擋煞。"
            )

    if len(missing) >= 3:
        score -= 10 * (len(missing) - 2)
        first_ward = MISSING_WARD[missing[0]]
        if lang == "en":
            missing_str = ", ".join(e.en for e in missing)
            advice.append(
                f"Severe elemental deficiency (missing {missing_str}). "
                f"Add at least an empty `{first_ward}` to stabilize repository Qi."
            )
        else:
            missing_str = "、".join(e.zh for e in missing)
            advice.append(
                f"五行缺{missing_str}，氣場偏枯。建議至少新增一個 `{first_ward}` 補氣。"
            )
    elif missing:
        if lang == "en":
            missing_str = ", ".join(e.en for e in missing)
            advice.append(f"Mildly lacking {missing_str}, yet overall Yin-Yang balance remains acceptable.")
        else:
            missing_str = "、".join(e.zh for e in missing)
            advice.append(f"略缺{missing_str}，但整體陰陽尚算調和。")
    else:
        if lang == "en":
            advice.append("All Five Elements present in perfect harmony. Blessed ground for 99.999% uptime.")
        else:
            advice.append("五行俱全，生生不息，乃上等風水寶地（Production 穩如泰山）。")

    return ElementReport(
        counts=counts,
        total_classified=total,
        unclassified=unclassified,
        dominant=dominant,
        missing=missing,
        score=max(0, min(100, score)),
        advice=tuple(advice),
    )
