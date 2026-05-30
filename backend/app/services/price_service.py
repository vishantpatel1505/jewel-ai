"""
Luxury jewelry pricing engine.

total = metal_price + stone_price + making_charge + customization_fee + tax + shipping
"""

from __future__ import annotations
from typing import Any

METAL_COST_PER_GRAM: dict[str, float] = {
    "18k yellow gold": 62.0,
    "18k rose gold": 64.0,
    "18k white gold": 63.0,
    "platinum": 85.0,
    "sterling silver": 22.0,
}

STONE_COST_PER_CARAT: dict[str, float] = {
    "diamond": 12000.0,
    "emerald": 9500.0,
    "sapphire": 7800.0,
    "ruby": 8400.0,
    "moissanite": 4200.0,
    "opal": 3500.0,
    "pearl": 2800.0,
    "no stone": 0.0,
    "none": 0.0,
}

METAL_WEIGHT_BY_TYPE: dict[str, float] = {
    "ring": 6.0,
    "necklace": 14.0,
    "bracelet": 12.0,
    "earrings": 4.0,
    "pendant": 5.0,
}

STYLE_MULTIPLIER: dict[str, float] = {
    "minimal": 1.0,
    "classic": 1.1,
    "modern": 1.1,
    "vintage": 1.25,
    "art deco": 1.3,
    "luxury": 1.4,
    "royal": 1.5,
}

SETTING_FEE: dict[str, float] = {
    "solitaire": 0.0,
    "prong": 50.0,
    "bezel": 80.0,
    "halo": 180.0,
    "pavé": 220.0,
    "pave": 220.0,
    "three-stone": 150.0,
    "channel": 160.0,
}

TAX_RATE = 0.08
SHIPPING = 55.0
CERT_FEE = 120.0  # GIA cert for diamonds ≥ 0.5ct


def _safe_float(v: Any, default: float = 1.0) -> float:
    try:
        return float(v)
    except Exception:
        return default


def _match(key: str, table: dict[str, float], default: float) -> float:
    k = key.lower().strip()
    for name, val in table.items():
        if name in k or k in name:
            return val
    return default


def estimate_design_price(design_spec: Any) -> dict[str, Any]:
    def _get(attr: str, default: Any = None) -> Any:
        if hasattr(design_spec, attr):
            return getattr(design_spec, attr)
        if isinstance(design_spec, dict):
            return design_spec.get(attr, default)
        return default

    jewelry_type = str(_get("jewelry_type", "ring"))
    metal        = str(_get("metal", "18k yellow gold"))
    stone        = str(_get("stone", "diamond"))
    style        = str(_get("style", "luxury"))
    band_style   = str(_get("band_style", "prong"))
    carat        = _safe_float(_get("carat", 1.0))
    engraving    = bool(_get("engraving", ""))

    # Metal weight by type
    weight = 6.0
    for k, v in METAL_WEIGHT_BY_TYPE.items():
        if k in jewelry_type.lower():
            weight = v
            break

    metal_cost  = _match(metal, METAL_COST_PER_GRAM, 62.0)
    stone_cost  = _match(stone, STONE_COST_PER_CARAT, 7200.0)
    style_mult  = _match(style, STYLE_MULTIPLIER, 1.2)
    setting_fee = _match(band_style, SETTING_FEE, 50.0)

    gold_value    = weight * metal_cost
    stone_value   = carat * stone_cost
    making_charge = (max(200.0, weight * 15.0) + setting_fee) * style_mult
    custom_fee    = 75.0 if engraving else 0.0
    cert_fee      = CERT_FEE if ("diamond" in stone.lower() and carat >= 0.5) else 0.0

    subtotal = gold_value + stone_value + making_charge + custom_fee + cert_fee
    tax      = subtotal * TAX_RATE
    total    = subtotal + tax + SHIPPING

    return {
        "gold_price":        f"${gold_value:,.2f}",
        "diamond_price":     f"${stone_value:,.2f}",
        "making_charge":     f"${making_charge:,.2f}",
        "customization_fee": f"${custom_fee:,.2f}",
        "certification":     f"${cert_fee:,.2f}",
        "tax":               f"${tax:,.2f}",
        "delivery":          f"${SHIPPING:,.2f}",
        "total":             f"${total:,.2f}",
        "currency":          "USD",
        "_raw": {
            "gold_price":        round(gold_value, 2),
            "diamond_price":     round(stone_value, 2),
            "making_charge":     round(making_charge, 2),
            "customization_fee": round(custom_fee, 2),
            "certification":     round(cert_fee, 2),
            "tax":               round(tax, 2),
            "delivery":          round(SHIPPING, 2),
            "total":             round(total, 2),
        },
    }
