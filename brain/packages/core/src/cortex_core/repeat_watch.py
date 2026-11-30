"""Finding a streamed reply that has started repeating one block of lines or of listed items."""

import re
from collections import deque

__all__ = ["REPEATED_LINE_NOTE", "REPEATED_LINE_NOTES", "RepeatWatch"]

REPEATED_LINE_NOTE = (
    "\n\n(I stopped this answer because it started repeating itself, so it is unfinished. "
    "Ask again, or ask in other words.)"
)
REPEATED_LINE_NOTES = {
    "fr": "\n\n(J'ai arrêté cette réponse parce qu'elle commençait à se répéter, elle est donc "
    "inachevée. Redemandez, ou demandez-le autrement.)",
    "de": "\n\n(Ich habe diese Antwort beendet, weil sie anfing, sich zu wiederholen, sie ist "
    "also unvollständig. Fragen Sie erneut, oder fragen Sie mit anderen Worten.)",
    "es": "\n\n(Detuve esta respuesta porque empezó a repetirse, así que está sin terminar. "
    "Pregunta de nuevo, o pregúntalo con otras palabras.)",
    "ro": "\n\n(Am oprit acest răspuns pentru că începuse să se repete, așa că este neterminat. "
    "Întreabă din nou sau întreabă în alte cuvinte.)",
}

# The shape the reply loop readings judged: three back to back copies of a block of one to four
# lines with a counted line the message lacks. A count of copies in the message raises the three to
# one more than it, and a request for copies with no count to 13, the most that still stopped loops.
_COPIES = 3
_UNCOUNTED_COPIES = 13
_UNCOUNTED = (" again and again ", " over and over ", " keep repeating ")
_LONGEST_BLOCK = 4
_LONGEST_ITEMS = 5
_SEPARATOR = ", "
_MIN_LINE_CHARS = 20
_LETTER = re.compile(r"[^\W\d_]")
_WORD = re.compile(r"[^\W_]+")
_UNITS = (
    *("two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"),
    *("thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"),
)
_TENS = ("thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety", "hundred")
_NUMBERS = {word: n for n, word in enumerate(_UNITS, start=2)} | {
    word: 10 * n for n, word in enumerate(_TENS, start=3)
}
_NUMBER = r"(?:[0-9]+|" + "|".join(_NUMBERS) + r")\b"
# A number after the word makes a product, as in "365 times 24", rather than a count of copies.
_COUNT = re.compile(rf"\b({_NUMBER})\s+(?:times|copies)\b(?!\s*{_NUMBER})")


def _words(text: str) -> str:
    return " " + " ".join(_WORD.findall(text.lower())) + " "


def _asked_count(query: str) -> int:
    counts = [_NUMBERS.get(n) or int(n) for n in _COUNT.findall(query.lower())]
    return max(counts, default=0)


class _Run:
    """Counts, for each block size, how long the newest keys have repeated the block before them."""

    def __init__(self, longest: int) -> None:
        self._recent: deque[str] = deque(maxlen=longest + 1)
        self._runs = [0] * longest

    def add(self, key: str, copies: int) -> list[list[str]]:
        """Add the next key and return each block now come back to back ``copies`` times."""
        self._recent.append(key)
        recent = list(self._recent)
        blocks: list[list[str]] = []
        for size in range(1, len(self._runs) + 1):
            same = len(recent) > size and recent[-1 - size] == key
            self._runs[size - 1] = self._runs[size - 1] + 1 if same else 0
            if self._runs[size - 1] >= size * (copies - 1):
                blocks.append(recent[-size:])
        return blocks


class RepeatWatch:
    """Reads one reply as it streams and reports when one block of lines or items comes back."""

    def __init__(self, query: str) -> None:
        self._query = _words(query)
        uncounted = any(phrase in self._query for phrase in _UNCOUNTED)
        self._copies = max(_COPIES, _asked_count(query) + 1, _UNCOUNTED_COPIES if uncounted else 0)
        self._partial = ""
        self._lines = _Run(_LONGEST_BLOCK)
        self._items = _Run(_LONGEST_ITEMS)
        self._items_read = 0

    def feed(self, text: str) -> bool:
        """Take the next piece of reply text and return whether the reply now repeats."""
        *complete, self._partial = (self._partial + text).split("\n")
        for line in complete:
            if self._read_items(line):
                return True
            self._items = _Run(_LONGEST_ITEMS)
            self._items_read = 0
            key = line.strip()
            if key and self._repeats(self._lines.add(key, self._copies)):
                return True
        return self._read_items(self._partial)

    def _read_items(self, line: str) -> bool:
        # An item is read once the separator after it has streamed, so the last one stays unread.
        *items, _ = line[self._items_read :].split(_SEPARATOR)
        for item in items:
            self._items_read += len(item) + len(_SEPARATOR)
            key = item.strip()
            if key and self._repeats(self._items.add(key, self._copies)):
                return True
        return False

    def _repeats(self, blocks: list[list[str]]) -> bool:
        return any(any(map(self._counted, block)) for block in blocks)

    def _counted(self, line: str) -> bool:
        if len(line) < _MIN_LINE_CHARS or _LETTER.search(line) is None:
            return False
        return _words(line) not in self._query
