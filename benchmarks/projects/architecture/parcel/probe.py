from checkout import shipping
from manifest import total

assert shipping(500) == "EUR 2.55"
assert shipping(501, True) == "EUR 5.10"
assert total([(500, "standard"), (501, "express")]) == 765
