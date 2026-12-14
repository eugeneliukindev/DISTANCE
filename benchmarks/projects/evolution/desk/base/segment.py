from dataclasses import dataclass


@dataclass(frozen=True)
class Segment:
    key: str
    seconds: int

    def __post_init__(self):
        if not isinstance(self.key, str) or not self.key.strip():
            raise ValueError("key")
        if type(self.seconds) is not int or self.seconds <= 0:
            raise ValueError("seconds")
