# git-fengshui

**Enterprise Metaphysical CI/CD & Auspicious SHA-1 Alignment**

[![CI](https://github.com/KatsuragiCSL/git-fengshui/actions/workflows/ci.yml/badge.svg)](https://github.com/KatsuragiCSL/git-fengshui/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Dependencies: Zero](https://img.shields.io/badge/dependencies-zero-brightgreen)
![License: MIT](https://img.shields.io/badge/license-MIT-yellow)

[English](README.md) | [繁體中文 / 粵語](README.zh-HK.md)

> *99.999% uptime does not come from unit tests alone. It comes from harmonious Five Elements, an auspicious commit hash, and respecting ancient Friday deployment bans.*

<p align="center">
  <img src="assets/demo.png" alt="git-fengshui terminal demo showing Five Elements balance, Friday Almanac warning, and real 888 SHA-1 commit mining" width="820" />
</p>

`git-fengshui` is a zero-dependency Python CLI & GitHub Action that audits the geomantic health of any Git repository and **actually mines valid, `git fsck`-clean SHA-1 commit hashes** starting with lucky prefixes (`888`, `168`, `666`) free of ominous `4`s.

*(Check the commit history of this very repository — even our commits are blessed with `888...`.)*

---

## Install

Try instantly with zero install:

```bash
uvx --from git+https://github.com/KatsuragiCSL/git-fengshui.git git-fengshui
```

Or install permanently directly from GitHub:

```bash
pip install git+https://github.com/KatsuragiCSL/git-fengshui.git
```

Because Git automatically discovers any `git-*` executable on your `PATH`, installing `git-fengshui` unlocks `git fengshui` as a **native Git subcommand**:

```bash
git fengshui audit
git fengshui bless --prefix 888
git fengshui almanac
```

Pass `--lang zh` (or set `GIT_FENGSHUI_LANG=zh`) for Traditional Chinese / Cantonese output, and `--no-color` (or `NO_COLOR=1`) to disable ANSI Five Elements colors in plain logs.

---

## Sample Output

```text
============================================================
  git-fengshui Geomantic Audit — my-nextjs-app
============================================================
[Overall Feng Shui Index] 60/100

[1. HEAD Commit Divination] 09aac4a37a91
  Verdict : Neutral (Acceptable) (55/100)
  - [-10] Short hash `09aac4a3` contains a '4' — minor turbulence ahead.

[2. Five Elements (Wu Xing) Balance] (4 classified files, score 65/100)
  Metal (金) [....................]   0 ( 0.0%)
  Wood  (木) [#####...............]   1 (25.0%)
  Water (水) [....................]   0 ( 0.0%)
  Fire  (火) [###############.....]   3 (75.0%)
  Earth (土) [....................]   0 ( 0.0%)
  * Excess Fire Qi (75%)! Per the Five Elements overcoming cycle, Water subdues Fire —
    run `touch water_ward.py` to restore harmony and prevent prod outages.

[3. Engineering Almanac] 2026-12-04 — Full Day (Neutral (Dampened by Friday Sha Qi))
  Sexagenary Day : Ren (Yang Water) / Zi (Rat)
  Auspicious For : Merge giant PRs, Claim credit in standup, Leave on time
  Avoid Today    : DROP TABLE, Skip backups
  WARNING: It is Friday! Ancient Almanac Law forbids Friday deploys —
           violation summons weekend PagerDuty demons.
```

### Realigning a Cursed Commit (`git fengshui bless`)

```text
$ git fengshui bless --prefix 888
Original Hash  : 09aac4a37a91ba69bbbb6919d00de840b6a16dbe
Blessed Hash   : 88831cecbd6b2a2eed9cb8441e34d8aa43daa45b
Talisman       : FengShui-Talisman: 0x728
Attempts / Time: 1,832 hashes (0.002s)
New Verdict    : Supreme Fortune (Ship Immediately) (100/100)

Ritual complete! HEAD realigned to auspicious commit `88831cecbd6b`.
```

Use `--dry-run` to preview the mined hash without touching `HEAD`.

---

## GitHub Action

Drop `git-fengshui` straight into any workflow to post a Feng Shui summary in your Job Summary and optionally block merges when `HEAD` is Ominous/Cursed:

```yaml
name: Metaphysical CI Gate
on: [pull_request]
jobs:
  fengshui:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: KatsuragiCSL/git-fengshui@main
        with:
          lang: en       # 'en' or 'zh'
          strict: "true" # fail CI if HEAD hash is Ominous or Cursed
          markdown: "true"
```

---

## Five Elements (Wu Xing) Mapping

| Element | File Extensions | Remedy When Excessive |
| --- | --- | --- |
| **Metal (金)** | `.rs`, `.c`, `.cpp`, `.go`, `.java`, `.cs`, `.zig` | `touch spark_talisman.js` (Fire melts Metal) |
| **Wood (木)** | `.html`, `.css`, `.scss`, `.vue`, `.svelte`, `.md`, `.svg` | `touch iron_guard.rs` (Metal chops Wood) |
| **Water (水)** | `.py`, `.sh`, `.ps1`, `.rb`, `.lua`, `.php` | `touch earth_dike.sql` (Earth dams Water) |
| **Fire (火)** | `.js`, `.jsx`, `.ts`, `.tsx`, `.mjs` | `touch water_ward.py` (Water quenches Fire) |
| **Earth (土)** | `.sql`, `.json`, `.yaml`, `.toml`, `.xml`, `.csv`, `.lock` | `touch fengshui_notes.md` (Wood breaks Earth) |

---

## FAQ

**Does `bless` break my Git history or `git fsck`?**
No. It constructs a standard Git commit object with a valid Git trailer (`FengShui-Talisman: 0x...`), writes it via `git hash-object -t commit -w`, and soft-resets `HEAD`. Only run it on unpushed local commits (just like `git commit --amend`).

**Is this scientifically proven to prevent outages?**
No, but neither was rewriting your monolith in 14 microservices.

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT
