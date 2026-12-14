class Board:
    def __init__(self):
        self._cards = []

    def add(self, card):
        if not isinstance(card, str) or not card or card in self._cards:
            raise ValueError("card")
        self._cards.append(card)

    def cards(self):
        return list(self._cards)
