from checkout import shipping
from manifest import total

assert shipping(1) == "EUR 2.40"
assert shipping(501, True) == "EUR 5.15"
assert total([(500, "standard"), (501, "express")]) == 755
