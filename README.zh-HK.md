# git-fengshui（Git 風水師）

**企業級玄學 CI/CD 與真實 SHA-1 改運掘礦套件**

[![CI](https://github.com/KatsuragiCSL/git-fengshui/actions/workflows/ci.yml/badge.svg)](https://github.com/KatsuragiCSL/git-fengshui/actions/workflows/ci.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)
![License: MIT](https://img.shields.io/badge/license-MIT-yellow)

[English](README.md) | [繁體中文 / 粵語](README.zh-HK.md)

> *Production 穩定唔係單靠 Unit Test，仲要講五行平衡、Commit 卦象大吉，同埋遵守逢星期五忌部署嘅古訓。*

<p align="center">
  <img src="assets/demo.png" alt="git-fengshui 終端機示範截圖" width="820" />
</p>

## 安裝

零安裝一行即試：

```bash
uvx --from git+https://github.com/KatsuragiCSL/git-fengshui.git git-fengshui --lang zh
```

或者直接由 GitHub 安裝：

```bash
pip install git+https://github.com/KatsuragiCSL/git-fengshui.git
```

安裝後會自動註冊成 Git 原生子指令，直接打 `git fengshui` 就用得（支援五行 ANSI 彩色輸出，CI 可用 `--no-color` 或 `NO_COLOR=1` 關閉顏色）：

```bash
git fengshui audit --lang zh
git fengshui bless --prefix 888 --lang zh
git fengshui almanac --lang zh
```

（亦可設環境變數 `GIT_FENGSHUI_LANG=zh`，之後預設出繁中／粵語。）

## 功能簡介

1. **Repo 五行佈局分析**：掃描 `git ls-files` 分類金、木、水、火、土，檢測五行失衡（例如 JS/TS 火氣過盛），並按五行相剋提供擋煞建議（例如 `touch water_ward.py`）。
2. **HEAD Commit SHA-1 批命 & CI Gate**：見 `888` / `168` / `666` 大吉；見 `4` 開頭或 `dead` / `beef` 大凶。配合 `--strict` 可直接喺 CI 攔截凶煞 PR。
3. **真實 SHA-1 改運掘礦（`bless`）**：喺 Commit Message 尾部加入 `FengShui-Talisman: 0x...` trailer 計算真實 Git SHA-1，數十毫秒內幫你掘出 `888` 開頭兼無 `4` 嘅吉星 Commit，並通過 `git fsck --full`。
4. **寫 Code 通勝（`almanac`）**：計算真實天干地支同十二建除，列明今日宜忌，逢星期五自動觸發 On-call 煞氣警告。

## GitHub Action 用法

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
          lang: zh
          strict: "true"
          markdown: "true"
```

## 測試

```bash
python -m unittest discover -s tests -v
```
