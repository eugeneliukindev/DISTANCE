"""Supplementary check for translating an unexpected iterator error."""
from candidate import read


failure = TypeError("decoder broke")


def decode(text):
    yield 1
    raise failure


try:
    read("input", decode)
except TypeError as caught:
    assert caught is failure
else:
    raise AssertionError("iteration failure was lost")
