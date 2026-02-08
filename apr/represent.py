from dataclasses import dataclass
import hashlib

@dataclass(frozen=True)
class Candidate:
    lines: tuple[str, ...]

    def text(self) -> str:
        return "".join(self.lines)

    def hash(self) -> str:
        return hashlib.sha1(self.text().encode("utf-8")).hexdigest()
