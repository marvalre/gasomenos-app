"""Slugs and station display names. Ports Tanqueo/Logic/StationName.swift and Brand.detect."""
import re
import unicodedata

SUFFIXES = [s.split() for s in ["SAPI DE CV", "SAB DE CV", "S DE RL DE CV", "S DE RL", "SA DE CV", "SC", "SA"]]
GENERIC_PHRASES = [["ESTACION", "DE", "SERVICIO"]]
GENERIC_WORDS = {"CORPORACION", "COMBUSTIBLES", "SERVICIO", "SERVICIOS", "GASOLINERA", "GRUPO"}
CONNECTORS = {"de", "del", "la", "las", "los", "y", "e", "el"}
KEEP_UPPER = {"BP", "G500"}
GENERIC_STREET = {"avenida", "calle", "carretera", "boulevard", "blvd", "av", "calzada", "periferico"}

# (brand display name, regex, ambiguous)
_BRANDS = [
    ("Pemex", r"\bPEMEX\b", False), ("Shell", r"\bSHELL\b", False), ("BP", r"\bBP\b", False),
    ("Mobil", r"\bMOBIL\b", False), ("G500", r"\bG500\b", False), ("OXXO Gas", r"\bOXXO ?GAS\b", False),
    ("Repsol", r"\bREPSOL\b", False), ("Total", r"\bTOTAL\b", True), ("ARCO", r"\bARCO\b", True),
    ("Chevron", r"\bCHEVRON\b", False), ("Gulf", r"\bGULF\b", True), ("Valero", r"\bVALERO\b", False),
    ("Redco", r"\bREDCO\b", True), ("Petro 7", r"\bPETRO ?(SEVEN|7)\b", False),
    ("Hidrosina", r"\bHIDROSINA\b", False), ("Orsan", r"\bORSAN\b", False),
    ("Full Gas", r"\bFULL ?GAS\b", False), ("Rendichicas", r"\bRENDICHICAS\b", False),
    ("Akron", r"\bAKRON\b", True),
]
_BRANDS = [(n, re.compile(p), amb) for n, p, amb in _BRANDS]
_STATION_WORDS = {"GAS", "GASOLINERA", "ESTACION"}


def strip_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def slugify(text):
    """Lowercase, accents removed, n-tilde -> n, spaces -> hyphens."""
    s = strip_accents(text.lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def detect_brand(raw):
    name = strip_accents(raw.upper())
    name = "".join(c if c.isalnum() else " " for c in name)
    tokens = name.split()
    best = None  # (location, brand)
    for brand, rx, ambiguous in _BRANDS:
        m = rx.search(name)
        if not m:
            continue
        if ambiguous:
            index = len(name[: m.start()].split())
            adjacent = (index > 0 and tokens[index - 1] in _STATION_WORDS) or \
                       (index + 1 < len(tokens) and tokens[index + 1] in _STATION_WORDS)
            if not adjacent:
                continue
        if best is None or m.start() < best[0]:
            best = (m.start(), brand)
    return best[1] if best else None


def _title_case(word, is_first):
    if word in KEEP_UPPER:
        return word
    low = word.lower()
    if not is_first and low in CONNECTORS:
        return low
    return low[:1].upper() + low[1:]


def clean_name(raw):
    words = raw.upper().replace(".", "").replace(",", " ").split()
    # strip legal suffixes
    changed = True
    while changed:
        changed = False
        for parts in SUFFIXES:
            if len(words) >= len(parts) and words[-len(parts):] == parts:
                del words[-len(parts):]
                changed = True
                break
    # strip leading generic phrases / words
    changed = True
    while changed:
        changed = False
        for parts in GENERIC_PHRASES:
            if len(words) > len(parts) and words[: len(parts)] == parts:
                del words[: len(parts)]
                changed = True
        if len(words) > 1 and words[0] in GENERIC_WORDS:
            words.pop(0)
            changed = True
    if len(words) > 1 and words[0] in ("DE", "DEL"):
        words.pop(0)
    if not words:
        return "Gasolinera"
    if len(words) == 1 and strip_accents(words[0]).lower() in GENERIC_STREET:
        b = detect_brand(raw)
        return f"Gasolinera {b}" if b else "Gasolinera"
    return " ".join(_title_case(w, i == 0) for i, w in enumerate(words))
