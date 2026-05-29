import re


LATEX_COMMANDS = [
    r"\\documentclass(?:\[[^\]]*\])?\{[^}]*\}",
    r"\\usepackage(?:\[[^\]]*\])?\{[^}]*\}",
    r"\\begin\{[^}]*\}",
    r"\\end\{[^}]*\}",
    r"\\geometry\{[^}]*\}",
    r"\\pagenumbering\{[^}]*\}",
    r"\\setlist(?:\[[^\]]*\])?\{[^}]*\}",
]


def extract_relevant_evidence(sections: list[str], limit: int = 6) -> list[str]:
    candidates: list[str] = []
    for section in sections:
        candidates.extend(extract_bullets_from_section(section))

    cleaned = unique_preserve_order(
        bullet
        for bullet in candidates
        if is_user_facing_evidence(bullet)
    )
    return cleaned[:limit]


def extract_bullets_from_section(section: str) -> list[str]:
    readable = latex_to_plain_text(section)
    lines = [line.strip(" -•*\t") for line in readable.splitlines() if line.strip()]
    bullets: list[str] = []

    for line in lines:
        if is_heading_only(line):
            continue
        if len(line) > 220:
            bullets.extend(split_sentences(line))
        else:
            bullets.append(normalize_sentence(line))

    return [bullet for bullet in bullets if bullet]


def latex_to_plain_text(text: str) -> str:
    cleaned = text
    for pattern in LATEX_COMMANDS:
        cleaned = re.sub(pattern, " ", cleaned, flags=re.IGNORECASE)

    cleaned = re.sub(r"\\section\*?\{([^}]*)\}", r"\n\1\n", cleaned)
    cleaned = re.sub(r"\\subsection\*?\{([^}]*)\}", r"\n\1\n", cleaned)
    cleaned = re.sub(r"\\item\s+", "\n", cleaned)
    cleaned = re.sub(r"\\href\{[^}]*\}\{([^}]*)\}", r"\1", cleaned)
    cleaned = re.sub(r"\{\\[A-Za-z]+\s+([^}]*)\}", r"\1", cleaned)
    cleaned = re.sub(r"\\[A-Za-z]+\*?(?:\[[^\]]*\])?(?:\{([^}]*)\})?", r"\1", cleaned)
    cleaned = cleaned.replace(r"\&", "&").replace(r"\%", "%").replace(r"\_", "_")
    cleaned = cleaned.replace("$|$", "|")
    cleaned = re.sub(r"[{}]", " ", cleaned)
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def is_user_facing_evidence(text: str) -> bool:
    if len(text) < 20:
        return False
    lowered = text.lower()
    blocked = [
        "\\documentclass",
        "\\usepackage",
        "\\begin",
        "\\end",
        "documentclass",
        "usepackage",
        "begin document",
        "end document",
        "geometry",
        "your name",
        "your.email@example.com",
    ]
    return not any(term in lowered for term in blocked)


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [normalize_sentence(part) for part in parts if part.strip()]


def normalize_sentence(text: str) -> str:
    text = " ".join(text.split())
    if not text:
        return ""
    if text[-1] not in ".!?":
        text += "."
    return text


def is_heading_only(text: str) -> bool:
    return len(text.split()) <= 3 and text.replace("/", "").replace("&", "").istitle()


def unique_preserve_order(items) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        text = str(item).strip()
        key = text.lower()
        if text and key not in seen:
            seen.add(key)
            result.append(text)
    return result
