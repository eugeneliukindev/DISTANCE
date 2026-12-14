from fare import fare_cents
from tickets import quote, total_cents

assert fare_cents(6) == 510
assert quote(6) == "EUR 5.10"
assert total_cents([6, 1, 9]) == 1145
