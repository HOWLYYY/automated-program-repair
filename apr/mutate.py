from __future__ import annotations

import re
from apr.represent import Candidate

FORBIDDEN_PREFIXES = ("def ", "class ", "import ", "from ")


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _collect_int_constants(lines: list[str]) -> list[int]:
    consts = []
    for ln in lines:
        for m in re.finditer(r"(?<!\w)(-?\d+)(?!\w)", ln):
            try:
                consts.append(int(m.group(1)))
            except ValueError:
                pass
    uniq = []
    seen = set()
    for c in consts:
        if c not in seen:
            uniq.append(c)
            seen.add(c)
    return uniq


def _collect_identifier_names(lines: list[str]) -> list[str]:
    names: set[str] = set()

    # parameters from def lines
    for ln in lines:
        s = ln.lstrip()
        if s.startswith("def "):
            m = re.search(r"def\s+\w+\s*\((.*?)\)\s*:", s)
            if not m:
                continue
            params = m.group(1)
            # split by commas, strip annotations/defaults
            for part in params.split(","):
                part = part.strip()
                if not part:
                    continue
                # remove type annotations and defaults
                part = part.split(":")[0].split("=")[0].strip()
                if re.fullmatch(r"[A-Za-z_]\w*", part):
                    names.add(part)

    # local assignments like "x = ..."
    for ln in lines:
        m = re.match(r"\s*([A-Za-z_]\w*)\s*=", ln)
        if m:
            names.add(m.group(1))

    # filter out obvious keywords/builtins-ish noise (keep minimal)
    blocked = {"True", "False", "None"}
    return [n for n in sorted(names) if n not in blocked]


def _mutate_comparison_ops(line: str, rng) -> str:
    # Targeted: flip the last " < " to " <= " (preserve spacing)
    if "<" in line and "<=" not in line:
        # If there's a chained compare, last '<' is usually the upper bound check
        # Replace last occurrence only
        idx = line.rfind("<")
        # avoid messing with "<="; we already checked "<=" not in line
        if idx != -1:
            return line[:idx] + "<=" + line[idx + 1 :]

    # Generic fallback
    replacements = [
        ("<=", "<"),
        ("<", "<="),
        (">=", ">"),
        (">", ">="),
        ("==", "!="),
        ("!=", "=="),
    ]
    rng.shuffle(replacements)
    for a, b in replacements:
        if a in line:
            return line.replace(a, b, 1)
    return line


def _replace_int_literal_with_ingredient(line: str, rng, ingredient_consts: list[int]) -> str:
    if not ingredient_consts:
        return line

    m = re.search(r"(?<!\w)(-?\d+)(?!\w)", line)
    if not m:
        return line

    old_val = int(m.group(1))
    choices = [c for c in ingredient_consts if c != old_val]
    if not choices:
        return line

    new_val = rng.choice(choices)
    return line[: m.start(1)] + str(new_val) + line[m.end(1) :]


def _mutate_range_bound(line: str, rng) -> str:
    m = re.search(r"\brange\s*\(\s*([A-Za-z_]\w*|-?\d+)\s*\)", line)
    if not m:
        return line

    expr = m.group(1)
    delta = "+ 1" if rng.random() < 0.5 else "- 1"
    replacement = f"range({expr} {delta})"
    return line[: m.start()] + replacement + line[m.end() :]


def _mutate_identifier(line: str, rng, names: list[str]) -> str:
    if len(names) < 2:
        return line

    # Find identifiers in the line
    ids = re.findall(r"\b[A-Za-z_]\w*\b", line)
    # Filter out keywords-ish tokens and names not in our pool
    candidates = [tok for tok in ids if tok in names]
    if not candidates:
        return line

    old = rng.choice(candidates)
    choices = [n for n in names if n != old]
    if not choices:
        return line
    new = rng.choice(choices)

    # Replace one occurrence only
    return re.sub(rf"\b{re.escape(old)}\b", new, line, count=1)


def mutate(rng, cand: Candidate, suspicious_ln_1based: int | None) -> Candidate:
    lines = list(cand.lines)
    n = len(lines)
    if n == 0:
        return cand

    # choose index (0-based). If suspicious provided, map it; else random.
    if suspicious_ln_1based is not None and 1 <= suspicious_ln_1based <= n:
        i = suspicious_ln_1based - 1
    else:
        i = rng.randrange(n)
    op = rng.choice(["replace", "delete", "insert", "cmp_op", "const_replace", "range_bound", "name_replace"])

    if op == "replace":
        j = rng.randrange(n)
        if _indent(lines[j]) != _indent(lines[i]):
            for _ in range(5):
                j2 = rng.randrange(n)
                if _indent(lines[j2]) == _indent(lines[i]):
                    j = j2
                    break
        lines[i] = lines[j]

    elif op == "delete":
        if not lines[i].lstrip().startswith(FORBIDDEN_PREFIXES):
            lines.pop(i)

    elif op == "insert":
        j = rng.randrange(n)
        lines.insert(i, lines[j])

    elif op == "cmp_op":
        lines[i] = _mutate_comparison_ops(lines[i], rng)

    elif op == "const_replace":
        consts = _collect_int_constants(lines)
        lines[i] = _replace_int_literal_with_ingredient(lines[i], rng, consts)

    elif op == "range_bound":
        lines[i] = _mutate_range_bound(lines[i], rng)

    elif op == "name_replace":
        names = _collect_identifier_names(lines)
        lines[i] = _mutate_identifier(lines[i], rng, names)

    return Candidate(tuple(lines))
