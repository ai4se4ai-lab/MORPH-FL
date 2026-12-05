"""T1–T7: explicit transformations between the four model layers."""

from .pipeline import (
    build_view,
    compact_observations,
    complaint_to_contract,
    compose_slice,
    evidence_update,
    fresh_context,
    hypothesis_to_probe,
    synthesize,
)

__all__ = [
    "build_view",
    "compact_observations",
    "complaint_to_contract",
    "compose_slice",
    "synthesize",
    "hypothesis_to_probe",
    "evidence_update",
    "fresh_context",
]
