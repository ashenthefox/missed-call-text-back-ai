"""Portable post-speech caption hold correction. Does not retime any actual word."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Card:
    start: float
    end: float
    last_word_end: float

def cut_safe(card: Card, cuts: list[float]) -> Card:
    if not card.start <= card.last_word_end <= card.end:
        raise ValueError("Invalid measured card/word interval")
    end = card.end
    for c in sorted(set(cuts)):
        if card.start < c < end and card.last_word_end <= c:
            end = c
    return Card(card.start, end, card.last_word_end)

if __name__ == "__main__":
    tests=[
        (Card(1.66,2.51,2.08),[2.3],Card(1.66,2.3,2.08)),
        (Card(4.16,4.97,4.54),[4.9],Card(4.16,4.9,4.54)),
        (Card(6.95,7.45,7.2),[7.3],Card(6.95,7.3,7.2)),
        (Card(10.2,11.09,10.66),[10.9],Card(10.2,10.9,10.66)),
        (Card(2.1,2.8,2.6),[2.3],Card(2.1,2.8,2.6)),
        (Card(1.0,2.0,1.8),[0,2,3],Card(1.0,2.0,1.8)),
        (Card(1,4,2),[3.5,3,1.5],Card(1,3,2)),
    ]
    for card,cuts,expected in tests:
        assert cut_safe(card,cuts)==expected
    try: cut_safe(Card(1,2,3),[1.5])
    except ValueError: pass
    else: raise AssertionError("Malformed card accepted")
    print("8/8 cut-safe contract tests pass")
