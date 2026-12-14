from labels import Labels
from menu import caption
from preview import render
labels = Labels()
labels.put(1, "abcdefgh")
assert caption(labels, 1) == render(labels, 1) == "abcd~"
assert render(labels, 1, 7) == "abcdef~"
assert labels.title(1) == "abcdefgh"
