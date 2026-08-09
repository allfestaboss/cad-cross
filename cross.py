#!/usr/bin/env python3
"""同じパーサで、土木・機械・建築の CAD 形式を読む。

    python3 cross.py                     # 既定のパスを見る
    python3 cross.py --doboku DIR --kikai DIR --bim DIR

CAD横断シリーズは「業界ごとに形式が違う」という前提で始めた。**それは誤りだった。**

    土木  SXF (P21形式)  = ISO 10303-21 / AP202 ASSOCIATIVE_DRAUGHTING
    機械  STEP AP242     = ISO 10303-21 / AP242
    建築  IFC            = ISO 10303-21 / IFC4, IFC4X3

3つとも同じ器に入っている。主張ではなく実証にするため、**建築 IFC のために
書いたパーサ（step.py）を1文字も変えずに**他2業界へ当てる。読めれば証明になる。

同時に語彙の重なりを数える。器が同じでも語彙が重ならないなら、業界の壁は
形式ではなく別のところにある——それが何かも、数えれば出る。

データは同梱していない。3業界とも配布条件が違い、うち1つは再配布が明示的に
禁止されている。取得手順は README.md にある。
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

from step import load

HERE = Path(__file__).resolve().parent
SIBLINGS = HERE.parent

DEFAULTS = [
    ("土木 SXF-P21", SIBLINGS / "doboku-bench" / "samples", ("*.P21", "*.p21")),
    ("機械 STEP AP242", SIBLINGS / "kikai-bench" / "corpus", ("*.stp", "*.step")),
    # 原本だけを見る。bim-bench/corpus/ には欠陥を注入した派生版も置いてあり、
    # そちらを混ぜると実体数も語彙も水増しになる。
    ("建築 IFC", SIBLINGS / "bim-bench" / "corpus" / "buildingsmart", ("*.ifc",)),
]


def concept(t: str) -> str:
    """型名から業界ごとの飾りを落として、概念名だけにする。

    IFC は全ての型に IFC を付け、下線を使わない。AP202/AP242 は付けず下線を使う。
    `IFCCARTESIANPOINT` と `CARTESIAN_POINT` は**同じ概念の別名**である。
    """
    x = t[3:] if t.startswith("IFC") else t
    return x.replace("_", "")


def _code_only(src: str) -> str:
    """説明文とコメントを落として、実行される部分だけ取り出す。"""
    src = re.sub(r'"""(?:.|\n)*?"""', "", src)
    return "\n".join(l for l in src.splitlines()
                     if l.strip() and not l.strip().startswith("#"))


def same_parser() -> list[str]:
    """同梱のパーサが、各ベンチのものと同一かを確かめる。

    「同じパーサで読めた」の**同じ**を、目視でなく hash で示す。
    冒頭の説明文だけは各リポの文脈に合わせて違うので、コードだけを比べる。
    """
    mine = hashlib.sha256(_code_only((HERE / "step.py").read_text(encoding="utf-8")).encode()).hexdigest()
    out = [f"  同梱 step.py                     {mine[:16]}"]
    for name in ("bim-bench", "kikai-bench"):
        p = SIBLINGS / name / "bench" / "step.py"
        if not p.exists():
            out.append(f"  {name+'/bench/step.py':<32} 見つからない（隣に置けば比較する）")
            continue
        h = hashlib.sha256(_code_only(p.read_text(encoding="utf-8")).encode()).hexdigest()
        out.append(f"  {name+'/bench/step.py':<32} {h[:16]}  {'一致' if h == mine else '**不一致**'}")
    return out


def scan(path: Path, globs) -> tuple[int, set[str], int, set[str]]:
    files: list[Path] = []
    for g in globs:
        files.extend(path.rglob(g))
    files = sorted(set(files))
    kinds: set[str] = set()
    schemas: set[str] = set()
    n = 0
    for f in files:
        m = load(f)
        kinds |= {e.type for e in m.entities.values()}
        schemas.add((m.schema or "").split("{")[0].strip())
        n += len(m.entities)
    return len(files), kinds, n, schemas


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--doboku", type=Path)
    ap.add_argument("--kikai", type=Path)
    ap.add_argument("--bim", type=Path)
    a = ap.parse_args()

    spec = list(DEFAULTS)
    for i, override in enumerate((a.doboku, a.kikai, a.bim)):
        if override:
            spec[i] = (spec[i][0], override, spec[i][2])

    print("=== 同梱のパーサは、各ベンチのものと同じか ===")
    for line in same_parser():
        print(line)
    print()

    print("=== そのパーサで3業界を読む ===")
    vocab: dict[str, set[str]] = {}
    total = 0
    for name, path, globs in spec:
        if not path.exists():
            print(f"  [飛ばした] {name}: {path} が無い")
            continue
        nf, kinds, n, schemas = scan(path, globs)
        if not nf:
            print(f"  [飛ばした] {name}: {path} に対象ファイルが無い")
            continue
        vocab[name] = kinds
        total += n
        print(f"  {name}")
        print(f"      ファイル {nf:>2}本 / 実体 {n:>7,}件 / 型 {len(kinds):>3}種")
        print(f"      schema  {', '.join(sorted(s for s in schemas if s))[:70]}")

    if len(vocab) < 2:
        print("\n2業界そろわないので比較できない。README.md の取得手順を見ること。")
        return 2

    print()
    print(f"  1つのパーサが、{len(vocab)}業界・実体 {total:,}件を読んだ。")
    print()
    print("=== 語彙は重なるか ===")
    names = list(vocab)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a_, b_ = vocab[names[i]], vocab[names[j]]
            print(f"  {names[i]:<16} ∩ {names[j]:<16}"
                  f"  型名で {len(a_ & b_):>3}種 / 概念で "
                  f"{len({concept(x) for x in a_} & {concept(x) for x in b_}):>3}種")

    named = set.intersection(*vocab.values())
    conc = set.intersection(*({concept(x) for x in v} for v in vocab.values()))
    print()
    print(f"  全業界に共通する型名 : {len(named)}種 {sorted(named)[:6]}")
    print(f"  全業界に共通する概念 : {len(conc)}種 {sorted(conc)}")
    if conc and not named:
        print()
        print("  型名では1つも重ならないのに、概念では重なる。**違うのは名前だけ。**")
        print()
        for c in sorted(conc):
            row = [f"{n.split()[0]}={next((t for t in vocab[n] if concept(t) == c), '—')}"
                   for n in names]
            print("      " + "  ".join(row))
    return 0


if __name__ == "__main__":
    sys.exit(main())
