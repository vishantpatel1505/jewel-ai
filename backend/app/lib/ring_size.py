"""Ring size normalization with US / UK / EU / mm conversions (approximate)."""

from __future__ import annotations

from typing import Any

US_TO_MM = [
    {"us": 3, "mm": 44.2},
    {"us": 3.5, "mm": 45.5},
    {"us": 4, "mm": 46.8},
    {"us": 4.5, "mm": 48.0},
    {"us": 5, "mm": 49.3},
    {"us": 5.5, "mm": 50.6},
    {"us": 6, "mm": 51.9},
    {"us": 6.5, "mm": 53.1},
    {"us": 7, "mm": 54.4},
    {"us": 7.5, "mm": 55.7},
    {"us": 8, "mm": 57.0},
    {"us": 8.5, "mm": 58.3},
    {"us": 9, "mm": 59.5},
    {"us": 9.5, "mm": 60.8},
    {"us": 10, "mm": 62.1},
    {"us": 10.5, "mm": 63.4},
    {"us": 11, "mm": 64.6},
    {"us": 11.5, "mm": 65.9},
    {"us": 12, "mm": 67.2},
    {"us": 12.5, "mm": 68.5},
    {"us": 13, "mm": 69.7},
]

UK_TO_MM = [
    {"uk": "H", "mm": 46.1},
    {"uk": "I", "mm": 47.4},
    {"uk": "J", "mm": 48.7},
    {"uk": "K", "mm": 50.0},
    {"uk": "L", "mm": 51.2},
    {"uk": "M", "mm": 52.5},
    {"uk": "N", "mm": 53.8},
    {"uk": "O", "mm": 55.1},
    {"uk": "P", "mm": 56.3},
    {"uk": "Q", "mm": 57.6},
    {"uk": "R", "mm": 58.9},
    {"uk": "S", "mm": 60.2},
    {"uk": "T", "mm": 61.4},
    {"uk": "U", "mm": 62.7},
    {"uk": "V", "mm": 64.0},
    {"uk": "W", "mm": 65.3},
    {"uk": "X", "mm": 66.5},
    {"uk": "Y", "mm": 67.8},
    {"uk": "Z", "mm": 69.1},
]


def normalize_ring_size(ring_size_input: dict[str, Any] | None) -> dict[str, Any] | None:
    if not ring_size_input:
        return None
    system = str(ring_size_input.get("system", "")).upper()
    raw = str(ring_size_input.get("value", "")).strip()
    if not system or not raw:
        return None

    mm: float | None = None

    if system in ("MM", "EU"):
        n = _to_number(raw)
        if n and 30 < n < 90:
            mm = n
    elif system == "US":
        n = _to_number(raw)
        if n and 3 <= n <= 13:
            mm = _lookup_closest([{"key": x["us"], "mm": x["mm"]} for x in US_TO_MM], n)
    elif system == "UK":
        mm = _lookup_closest([{"key": x["uk"], "mm": x["mm"]} for x in UK_TO_MM], raw.upper())

    if mm is None:
        return None

    us = _lookup_closest_reverse(US_TO_MM, mm, "us")
    uk = _lookup_closest_reverse(UK_TO_MM, mm, "uk")
    eu = round(mm)

    return {
        "input": {"system": system, "value": raw},
        "mm": mm,
        "us": {"sizeLabel": str(us), "approx": True},
        "uk": {"sizeLabel": str(uk), "approx": True},
        "eu": {"sizeLabel": str(eu), "approx": True},
    }


def _to_number(s: str) -> float | None:
    try:
        n = float(s.replace(",", "."))
        return n if n == n else None  # NaN check
    except ValueError:
        return None


def _lookup_closest(items: list[dict], key: float | str) -> float | None:
    for item in items:
        if item["key"] == key:
            return item["mm"]
    if isinstance(key, str):
        for item in items:
            if str(item["key"]).upper() == key.upper():
                return item["mm"]
        return None
    best: tuple[float, float] | None = None
    for item in items:
        if not isinstance(item["key"], (int, float)):
            continue
        d = abs(float(item["key"]) - float(key))
        if best is None or d < best[0]:
            best = (d, item["mm"])
    return best[1] if best else None


def _lookup_closest_reverse(table: list[dict], mm: float, field: str) -> Any:
    best: tuple[float, Any] | None = None
    for item in table:
        d = abs(item["mm"] - mm)
        if best is None or d < best[0]:
            best = (d, item[field])
    return best[1] if best else None
