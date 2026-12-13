# pymecari-readings

[Mecari](https://github.com/google/mecari) で日本語の読み仮名を推定する非公式の Python バインディングです。
文全体の読み仮名の推定に機能を絞っており、Mecari 本体で利用できるアクセント推定や単語ごとの表記・読みの取得には対応していません。

## インストール

Linux x86-64 (glibc 2.38 以上) と CPython 3.12 以降に対応した wheel を [GitHub Releases](https://github.com/prj-beatrice/pymecari-readings/releases) で配布しています。

```sh
pip install https://github.com/prj-beatrice/pymecari-readings/releases/download/v0.1.1/pymecari_readings-0.1.1-cp312-abi3-manylinux_2_38_x86_64.whl
```

## 使い方

```python
from pymecari_readings import Mecari

reader = Mecari()
reader.read("今日は学校へ行こう。")  # 'きょうはがっこうへいこう'
reader.read("10～15％")  # 'じゅうからじゅうごぱーせんと'
```

`read()` は無音の部分や読みを推定できなかった語を省きます。
`read_with_unknowns()` はその位置を空白で示し、読みを推定できなかった語も出現順に返します。

```python
reader.read_with_unknowns("あ、い")  # ('あ い', [])
reader.read_with_unknowns("あ𠀋い")  # ('あ い', ['𠀋'])
```

## ソースからのビルド

Bazel 9.1.0、Clang / libc++ / libc++abi / LLD 22、Git、binutils、Python 開発用ヘッダーを用意してください。
ビルドには glibc 2.39 以上と Linux 6.6 以上のヘッダーが必要です。初回はソースとモデル、依存ライブラリをダウンロードします。

```sh
uv build --python 3.12 --wheel --out-dir build/wheels
uv pip install build/wheels/pymecari_readings-*.whl
python -m unittest discover -s tests
```

## ライセンス

本パッケージと Mecari 本体、読み仮名モデルのライセンスは [Apache-2.0](LICENSE) です。
同梱ライブラリのライセンスは [NOTICE](NOTICE) と wheel 内の各ライセンスファイルを参照してください。
