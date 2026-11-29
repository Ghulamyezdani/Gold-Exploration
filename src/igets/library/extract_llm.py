"""LLM extraction of deposit fingerprints from NI 43-101 technical reports (the Library).

NI 43-101 reports follow Form 43-101F1, so the useful facts sit in predictable sections:
  Item 7  Geological Setting and Mineralization
  Item 8  Deposit Types
  Item 14 Mineral Resource Estimates
Strategy: cut those sections out with pypdf/pdfplumber, send them to Claude as a PDF document
block, and force the answer into a strict schema (structured outputs). Every fact carries the page
it came from, and the model is told to answer 'unknown' rather than guess (hallucination control).
Quality control: a geologist checks ~10 % of extractions by hand and we track per-field precision.

Requires: pip install anthropic pydantic pypdf ; and ANTHROPIC_API_KEY set in the environment
(never hard-code or paste keys).  Not executed in the demo pipeline (no API credits).
"""
from __future__ import annotations

import base64
from pathlib import Path
from typing import Literal, Optional

from pydantic import BaseModel, Field

DepositType = Literal["LS_epithermal", "IS_epithermal", "HS_epithermal", "porphyry_Cu_Au", "orogenic",
                      "carlin", "IRGS", "VMS", "skarn", "other", "unknown"]


class Fact(BaseModel):
    value: str = Field(description="The fact as stated in the report, or 'unknown'")
    page: Optional[int] = Field(description="PDF page number where the fact is stated")


class DepositFingerprint(BaseModel):
    deposit_name: str
    country: str
    latitude: Optional[float]
    longitude: Optional[float]
    deposit_type: DepositType
    host_rocks: list[str]
    host_age: Fact
    alteration: list[str] = Field(description="e.g. adularia, sericite, silicification, argillic, propylitic")
    structural_control: Fact
    vein_strike_deg: Optional[float]
    vein_dip_deg: Optional[float]
    pathfinder_elements: list[str] = Field(description="e.g. As, Sb, Hg, Ag, Se, Te")
    depth_of_mineralisation_m: Fact = Field(description="vertical extent / depth below surface of ore")
    resource_tonnes_mt: Optional[float]
    resource_grade_au_gpt: Optional[float]
    deleterious_elements: list[str]
    evidence_pages: list[int]


SYSTEM = ("You are an exploration geologist extracting facts from an NI 43-101 technical report. "
          "Use only the attached document. If a value is not stated, answer 'unknown' or null. "
          "Never estimate or infer numbers that are not written in the report. Cite page numbers.")


def extract(pdf_path: str | Path, model: str = "claude-opus-5-5") -> DepositFingerprint:
    import anthropic

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    data = base64.standard_b64encode(Path(pdf_path).read_bytes()).decode()
    response = client.messages.parse(
        model=model,
        max_tokens=16000,
        system=SYSTEM,
        messages=[{"role": "user", "content": [
            {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": data}},
            {"type": "text", "text": "Extract the deposit fingerprint."},
        ]}],
        output_format=DepositFingerprint,
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Model declined the request")
    return response.parsed_output
