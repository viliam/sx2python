from __future__ import annotations

from sx2python.words.expressions import ExpressionABC
from sx2python.words.statements.statements import StatementABC
from sx2python.words.symbol import OpAssignment
from sx2python.words.word import Word


class Assign(StatementABC):
    def __init__(self, target: NameTarget, op_assign: OpAssignment, value: ExpressionABC):
        super().__init__(target.position)
        self._target = target
        self._op_assign = op_assign
        self._value = value

    @property
    def content(self) -> str:
        return f"{self._target.content} = {self._value.content}"


class Target:
    pass


class NameTarget(Word, Target):
    def __init__(self, word: Word):
        super().__init__(word.position, word.content)
