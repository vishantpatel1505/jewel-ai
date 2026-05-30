"""PDF export — luxury design brief using fpdf2 v2."""

from __future__ import annotations

from fpdf import FPDF
from typing import Any


def export_design_pdf(
    title: str,
    design_spec: Any,
    images: list[dict[str, Any]],
    price: dict[str, Any],
) -> bytes:
    def _get(attr: str, default: str = "—") -> str:
        if hasattr(design_spec, attr):
            return str(getattr(design_spec, attr) or default)
        if isinstance(design_spec, dict):
            return str(design_spec.get(attr) or default)
        return default

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(True, margin=15)
    pdf.add_page()

    # Header
    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(45, 21, 83)
    pdf.cell(0, 16, title, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=12)
    pdf.set_text_color(70, 70, 70)
    pdf.multi_cell(0, 8, f"Luxury AI jewelry design brief for {_get('jewelry_type', 'jewelry')}.")
    pdf.ln(4)

    # Design summary
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(45, 21, 83)
    pdf.cell(0, 8, "Design Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=11)
    pdf.set_text_color(50, 50, 50)
    for label, attr in [("Metal", "metal"), ("Stone", "stone"), ("Style", "style"),
                        ("Setting", "band_style"), ("Carat", "carat"), ("Ring size", "ring_size")]:
        pdf.multi_cell(0, 7, f"{label}: {_get(attr)}")
    engraving = _get("engraving", "")
    if engraving and engraving != "—":
        pdf.multi_cell(0, 7, f"Engraving: {engraving}")
    pdf.ln(6)

    # Pricing
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(45, 21, 83)
    pdf.cell(0, 8, "Pricing Estimate", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=11)
    pdf.set_text_color(50, 50, 50)
    for label, key in [("Metal / Gold", "gold_price"), ("Gemstone", "diamond_price"),
                       ("Making charges", "making_charge"), ("Tax (8%)", "tax"), ("Delivery", "delivery")]:
        pdf.multi_cell(0, 7, f"{label}: {price.get(key, '—')}")
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(45, 21, 83)
    pdf.multi_cell(0, 8, f"Total estimate: {price.get('total', '—')}")
    pdf.ln(10)

    # Image links
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(45, 21, 83)
    pdf.cell(0, 8, "Design Preview Links", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    pdf.set_text_color(50, 50, 50)
    for img in images[:5]:
        url = img.get("url", "")
        if url:
            pdf.multi_cell(0, 7, f"{img.get('title', 'Concept')}: {url[:100]}")

    # fpdf2 v2: output() returns bytes directly
    return bytes(pdf.output())
