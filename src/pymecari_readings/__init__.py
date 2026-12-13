"""Mecari による日本語の読み仮名推定。"""

from . import _mecari

__all__ = ["Mecari"]


class Mecari:
    """同梱の読み仮名モデルで日本語の文章を解析する。"""

    def __init__(self) -> None:
        self._handle = _mecari.load()

    def read(self, text: str) -> str:
        """無音と読み不明の部分を省き、ひらがなで読みを返す。"""
        return self.read_with_unknowns(text)[0].replace(" ", "")

    def read_with_unknowns(self, text: str) -> tuple[str, list[str]]:
        """無音と読み不明の部分を空白にした読みと、読み不明の語の一覧を返す。"""
        return _mecari.read(self._handle, text)
