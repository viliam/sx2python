from __future__ import annotations

from sx2python.words.statements.statements import StatementABC
from sx2python.words.symbol import OpAssignment
from sx2python.words.word import Word
from src.sx2python.words.expresions import Expression


# Statement
# ├── AssignStatement         a = foo()
# ├── AugAssignStatement      x += 1
# ├── AnnAssignStatement      x: int = 10
# └── WalrusExpression        if (x := foo()) > 0:



class Assign(StatementABC):

    def __init__(self, target: NameTarget, op_assign: OpAssignment, value: Expression):
        super().__init__(target.position)
        self._target = target
        self._op_assign = op_assign
        self._value = value

    @property
    def content(self) -> str:
        return f"{self._target.content} = {self._value.content}"

# Target
# ├── NameTarget               x = 10
# ├── AttributeTarget          obj.x = 10
# ├── SubscriptTarget          arr[0] = 5
# ├── TODO: Assignable_exp      la().arr[0] = 5
# ├── TupleTarget              a, b = values
# ├── ListTarget               [a, b] = values
# └── StarTarget               a, *rest = values

class Target:
    pass


class NameTarget(Word, Target):

    def __init__(self, word: Word):
        super().__init__(word.position, word.content)

        

# class AssignableExpressionTarget(Target):
#
# # x        -- variable
# # obj.x    -- compositAssignbleExpression =  variable.variable
# # arr[i]   -- variable[array]
# # foo().x  -- compositAssignbleExpression = functionCall.variable
# # aa.bb[3].cc
#
#     def __init__(self, words: list[Word]):
