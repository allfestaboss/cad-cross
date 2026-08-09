# cad-cross — 土木・機械・建築の CAD 形式を、1つのパーサで読む

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21862369.svg)](https://doi.org/10.5281/zenodo.21862369)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

CAD横断シリーズは「業界ごとに納品形式が違う」という前提で始めた。**それは誤りだった。**

3つとも同じ **ISO 10303-21（STEP Part21）** の器に入っている。
これを主張ではなく実証にするため、**建築 IFC のために書いたパーサを1文字も変えずに**
他2業界へ当てる。読めれば、器が同じであることの証明になる。

```
$ ./run.sh

=== 同梱のパーサは、各ベンチのものと同じか ===
  同梱 step.py                     0c9c9162ab819ac8
  bim-bench/bench/step.py          0c9c9162ab819ac8  一致
  kikai-bench/bench/step.py        0c9c9162ab819ac8  一致

=== そのパーサで3業界を読む ===
  土木 SXF-P21     ファイル 20本 / 実体 538,130件 / 型  70種   ASSOCIATIVE_DRAUGHTING
  機械 STEP AP242  ファイル 17本 / 実体 214,358件 / 型 198種   AP242_MANAGED_MODEL_BASED_3D_ENGINEERING_MIM_LF
  建築 IFC         ファイル 17本 / 実体   9,942件 / 型 105種   IFC4, IFC4X3_ADD2

  1つのパーサが、3業界・実体 762,430件を読んだ。
```

「同じパーサ」の**同じ**は目視ではなく SHA-256 で示す。説明文だけは各リポの文脈に
合わせて違うので、コード部分だけを比べている。

## 器は同じ。では語彙は

器が共通でも語彙が重ならなければ、業界の壁は形式ではなく別のところにある。数えた。

| 組み合わせ | 型名で共通 | 概念で共通 |
|---|---|---|
| 土木 ∩ 機械 | 28種 | 28種 |
| 土木 ∩ 建築 | **0種** | 7種 |
| 機械 ∩ 建築 | **0種** | 9種 |
| **3業界すべて** | **0種** | **6種** |

「概念で共通」は、IFC が全ての型名に付ける `IFC` と、AP202/AP242 が使う下線を
落として照合したもの。

**型名では1つも重ならないのに、概念では重なる。**

```
土木 CARTESIAN_POINT                  機械 CARTESIAN_POINT                  建築 IFCCARTESIANPOINT
土木 DIRECTION                        機械 DIRECTION                        建築 IFCDIRECTION
土木 POLYLINE                         機械 POLYLINE                         建築 IFCPOLYLINE
土木 COLOUR_RGB                       機械 COLOUR_RGB                       建築 IFCCOLOURRGB
土木 STYLED_ITEM                      機械 STYLED_ITEM                      建築 IFCSTYLEDITEM
土木 GEOMETRIC_REPRESENTATION_CONTEXT 機械 GEOMETRIC_REPRESENTATION_CONTEXT 建築 IFCGEOMETRICREPRESENTATIONCONTEXT
```

IFC は全ての型に `IFC` を付け、下線を捨てた。それだけで機械的な照合では共通点がゼロになる。
土木と機械の間は28種が素通しで重なっている——両者とも下線を残したままだからである。

> **器は共通、概念も共通。分けていたのは名前空間だった。**

## 語彙は飽和している

土木は当初サンプル2本で測っていた。「本数が足りないから型が少ないだけではないか」を
潰すため、国交省が公開している図面作成例の P21 を**全20本・7工種**そろえて測り直した。

| 工種 | 本数 | 実体 | 型 |
|---|---|---|---|
| 道路 | 4 | 77,748 | 66種 |
| 橋梁 | 4 | 134,293 | 66種 |
| トンネル | 2 | 29,603 | 67種 |
| 樋門・樋管 | 2 | 81,277 | 65種 |
| 地下駐車場 | 2 | 40,844 | 66種 |
| 海岸構造物 | 2 | 21,346 | 62種 |
| 河川構造物 | 4 | 153,019 | 66種 |
| **和集合** | **20** | **538,130** | **70種** |

どの工種を取っても62〜67種で、20本の和集合が70種にしかならない。
2本のとき64種だったので、**データを10倍にして増えたのは6種**である。
SXF-P21 の語彙は工種によらず飽和しており、少数サンプルの偏りではない。

## 実務で何を意味するか

- **横展開のコストが想定より低い。** Part21 のパーサを1本持てば3業界の入口は同じになる。
  業界ごとに要るのは語彙の対応表であって、読み取り基盤ではない。
- **ただし語彙は本当に別物である。** 共通概念は6種——点・方向・折れ線・色・座標系・スタイル。
  **形状の最下層しか一致していない。** その上に載る意味（公差・空間階層・図面要素）は
  完全に別で、そこは業界知識が要る。
- **「形式が違うから参入障壁が高い」は正確ではない。** 障壁は形式ではなく語彙と実務慣行にある。
  障壁の位置を取り違えると、投資先を間違える。

## この実験で言えないこと

- **「読めた」は構文の話である。** パーサが実体を分解できたことを示しただけで、
  意味を理解したことは示していない。意味の読解は各業界のベンチで別に測っている。
- **3業界とも公開サンプルである。** 実務で流通する図面そのものではない。
  ただし土木は7工種20本で語彙が飽和しており、少なくとも土木側は代表性がある。
- **SXF の SFC 形式は対象外。** 実務で流通する SXF の多くは SFC で、そちらは Part21 ではない。
  「土木も Part21」は P21 形式に限った話である。
- **概念の照合は名前の正規化による近似である。** `IFCCARTESIANPOINT` と `CARTESIAN_POINT` が
  同じ意味であることは規格上も正しいが、6種すべてを規格文面で突き合わせたわけではない。

## 走らせ方

データは同梱していない（[NOTICE](NOTICE) 参照）。3業界とも配布条件が違い、
うち土木は**再配布が明示的に禁止**されている。いずれも無償で取得できる。

隣に各ベンチリポを置けば、既定パスで走る。

```
big-business/
  cad-cross/      <- ここ
  doboku-bench/   samples/*.P21
  kikai-bench/    corpus/**/*.stp
  bim-bench/      corpus/buildingsmart/**/*.ifc
```

置き場所が違うときは渡す。

```
python3 cross.py --doboku DIR --kikai DIR --bim DIR
```

### 土木 P21 の取得

```
mkdir -p ../doboku-bench/samples && cd ../doboku-bench/samples
for f in D0PL001Z D0PF002Z D0SS003Z D0LS004Z D1GV001Z D1SW002Z D1GA003Z D1RA004Z \
         D2VP001Z D2PV002Z D3PL001Z D3GV002Z D4GV001Z D4RB002Z \
         D5PL001Z D5SS002Z D6PL001Z D6AS002Z D7PL001Z D7VS002Z; do
  curl -sS --fail -o "$f.zip" "https://www.cals-ed.go.jp/mg/wp-content/uploads/${f}P21.zip" \
    && unzip -oq "$f.zip" && rm "$f.zip"
done
```

### 機械 AP242 / 建築 IFC の取得

それぞれ [kikai-bench](https://github.com/allfestaboss/kikai-bench) と
[bim-bench](https://github.com/allfestaboss/bim-bench) に同梱されている。
クローンして隣に置けばよい。

## シリーズ

AI実務到達度インデックス — 専門職ごとに AI の到達点を同じ物差しで実測して公開する企画。

| | 何を測るか |
|---|---|
| [cad-bench](https://github.com/allfestaboss/cad-bench) | 建築2D図面を**書けるか**（DXF） |
| [doboku-bench](https://github.com/allfestaboss/doboku-bench) | 土木図面を**書けるか**（SXF） |
| [kikai-bench](https://github.com/allfestaboss/kikai-bench) | 機械図面の幾何公差を**読めるか**（STEP AP242） |
| [bim-bench](https://github.com/allfestaboss/bim-bench) | BIM の空間構造を**読めるか**（IFC） |
| **cad-cross** | **その3形式が同じ器だったこと** |

## 引用

```bibtex
@software{ohkubo_cad_cross_2026,
  author    = {Ohkubo, Boss},
  title     = {cad-cross: 土木・機械・建築の CAD 形式は同じ ISO 10303-21 だった},
  year      = {2026},
  version   = {1.0.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.21862368},
  url       = {https://github.com/allfestaboss/cad-cross}
}
```

版を問わず引用する場合は Concept DOI `10.5281/zenodo.21862368`、
再現性を担保する場合は Version DOI `10.5281/zenodo.21862369` を使う。

## ライセンス

コードと文章は MIT。データは同梱していない（[NOTICE](NOTICE)）。
