"""Generate a simple PDF design brief."""

from __future__ import annotations

import base64
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from fpdf import FPDF


def build_pdf_brief(
    design_spec: dict[str, Any],
    selected_concept: dict[str, Any] | None = None,
) -> tuple[str, bytes]:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=16)
    pdf.cell(0, 10, "AI Jewelry Design Brief", ln=True)

    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 8, f"Created: {datetime.now(timezone.utc).isoformat()}", ln=True)
    pdf.ln(4)

    if selected_concept and selected_concept.get("title"):
        pdf.set_font("Helvetica", size=12)
        pdf.cell(0, 8, f"Selected concept: {selected_concept['title']}", ln=True)
        pdf.ln(4)

    pdf.set_font("Helvetica", size=12)
    pdf.cell(0, 8, "Design Spec (structured):", ln=True)
    pdf.set_font("Courier", size=8)

    spec_text = json.dumps(design_spec, indent=2)
    for line in spec_text.splitlines()[:60]:
        pdf.multi_cell(0, 4, line)
        if pdf.get_y() > 250:
            break

    pdf.ln(6)
    pdf.set_font("Helvetica", size=10)
    pdf.multi_cell(
        0,
        6,
        "Notes:\n- This is a concept preview only.\n- Final CAD/manufacturing requires jeweller confirmation.",
    )

    brief_id = uuid.uuid4().hex
    return brief_id, pdf.output()
