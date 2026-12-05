"""Experiment conditions are explicit, immutable policy configurations."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class SearchConfig:
    variant: str = "morph"
    rounds: int = 12
    tokens: int = 16000
    max_probes: int = 48
    wall_seconds: float = 3600
    portfolio_size: int = 3
    candidate_count: int = 20
    files_per_round: int = 4
    source_lines: int = 40
    forgetting: str = "adaptive"
    fixed_interval: int = 3
    reset_window: int = 3
    reset_min_rounds: int = 4
    reset_min_tokens: int = 256
    reset_min_fraction: float = 0.0
    reset_gain_rate: float = 0.0
    reset_repetition: float = 0.5
    reset_diversity: float = 0.5
    roles: tuple[str, ...] = ("behavioral", "skeptical", "structural", "dynamic")
    probes: bool = True
    model_memory: bool = True
    share_evidence: bool = True
    retain_all_models: bool = False
    independent: bool = False
    # --- JSS revision (jss-r1). Every default reproduces the pre-revision behavior. ---
    # False reproduces the frozen v12 behavior transformation (ambiguities appended, not
    # deduplicated); True is the corrected transformation.
    ambiguity_dedup: bool = True
    # Request-view factors (E3). None keeps the legacy view derived from model_memory and
    # forgetting; setting any of them routes the request through build_view().
    show_dialogue: bool | None = None
    show_hypotheses: bool | None = None
    show_interpretation: bool | None = None
    provenance: str | None = None  # "detailed" | "compact" | "none"
    # Retention arms (E4).
    reset_clears_hypotheses: bool = False  # A1 coupled lifecycle
    reset_hides_observations: bool = False  # A3 observation deletion
    observations_in_dialogue: bool = False  # A2 transcript-only: facts live in the dialogue
    dialogue_turns: int = 0  # >0 keeps only the last k exchanges per role (A2, A4)
    recall_chars: int = 0  # >0 recalls evicted responses by BM25 (A4, MemGPT-style)
    reset_summary: bool = False  # A5 replace the dialogue by an LLM summary at a reset
    pad_chars: int = 0  # E3b inert padding added to every request
    # Forked reset experiment (E5).
    shadow_reset: bool = False  # evaluate the monitor and log would-be resets, never reset
    forced_reset_steps: tuple[int, ...] = ()  # reset exactly after these attempts

    def __post_init__(self):
        if (
            min(
                self.rounds,
                self.tokens,
                self.max_probes,
                self.portfolio_size,
                self.candidate_count,
                self.files_per_round,
                self.source_lines,
            )
            < 1
            or self.wall_seconds <= 0
        ):
            raise ValueError("Search sizes and budgets must be positive")
        from .policies import PlateauMonitor

        PlateauMonitor(
            self.reset_window,
            self.reset_min_rounds,
            self.reset_min_tokens,
            total_budget=self.tokens,
            min_fraction=self.reset_min_fraction,
            gain_rate=self.reset_gain_rate,
            repetition=self.reset_repetition,
            diversity_threshold=self.reset_diversity,
        )
        if (
            self.forgetting not in {"adaptive", "fixed", "none", "stateless"}
            or self.fixed_interval < 1
            or not self.roles
        ):
            raise ValueError("Invalid search policy")
        if (
            self.provenance not in {None, "detailed", "compact", "none"}
            or self.dialogue_turns < 0
            or self.recall_chars < 0
            or self.pad_chars < 0
            or (self.recall_chars and not self.dialogue_turns)
        ):
            raise ValueError("Invalid revision factor setting")

    @property
    def factorial_view(self) -> bool:
        """True when the request is built from explicit view factors rather than legacy flags."""
        return any(
            value is not None
            for value in (
                self.show_dialogue,
                self.show_hypotheses,
                self.show_interpretation,
                self.provenance,
            )
        ) or bool(
            self.reset_hides_observations
            or self.observations_in_dialogue
            or self.recall_chars
            or self.reset_summary
            or self.pad_chars
        )

    def view(self) -> dict:
        """Resolved view factors, falling back to what the legacy flags imply."""
        return dict(
            dialogue=self.forgetting != "stateless"
            if self.show_dialogue is None
            else self.show_dialogue,
            hypotheses=self.model_memory if self.show_hypotheses is None else self.show_hypotheses,
            interpretation=self.model_memory
            if self.show_interpretation is None
            else self.show_interpretation,
            provenance=("detailed" if self.model_memory else "compact")
            if self.provenance is None
            else self.provenance,
        )


VARIANTS = (
    "morph",
    "no_forgetting",
    "fixed_reset",
    "context_only",
    "single_hypothesis",
    "no_mde",
    "no_probes",
    "no_skeptic",
    "independent_agents",
    "one_agent",
    "stateless_summary",
    "rerank",
    "bm25",
    "graph",
    # JSS revision retention arms (E4).
    "coupled_lifecycle",
    "transcript_only",
    "observation_deletion",
    "evict_recall",
    "summary_reset",
)

# E3 factorial cells are named cell_D?H?I?P?R? with digits 0/1, e.g. cell_D0H1I0P1R1.
CELL = __import__("re").compile(r"cell_D([01])H([01])I([01])P([01])R([01])")


def cell_name(d: int, h: int, i: int, p: int, r: int) -> str:
    return f"cell_D{d}H{h}I{i}P{p}R{r}"


def cell_changes(variant: str) -> dict:
    d, h, i, p, r = (int(x) for x in CELL.fullmatch(variant).groups())
    return dict(
        show_dialogue=bool(d),
        show_hypotheses=bool(h),
        show_interpretation=bool(i),
        provenance="detailed" if p else "compact",
        forgetting="adaptive" if r else "none",
    )


def fractional_cells() -> list[str]:
    """The 2^(5-1) resolution-V fraction with generator R = -DHIP (+/-1 coding).

    Both published corners are included: D1H1I1P1R0 (continuous context) and D0H0I0P0R0
    (observation-only view)."""
    cells = []
    for d in (0, 1):
        for h in (0, 1):
            for i in (0, 1):
                for p in (0, 1):
                    product = 1
                    for bit in (d, h, i, p):
                        product *= 1 if bit else -1
                    cells.append(cell_name(d, h, i, p, int(-product == 1)))
    return cells


def configuration(variant: str, **overrides) -> SearchConfig:
    if CELL.fullmatch(variant):
        return replace(
            SearchConfig(), **(cell_changes(variant) | dict(variant=variant) | overrides)
        )
    if variant not in VARIANTS:
        raise ValueError(f"Unknown variant: {variant}")
    changes = {
        "no_forgetting": dict(forgetting="none"),
        "fixed_reset": dict(forgetting="fixed"),
        "context_only": dict(retain_all_models=True),
        "single_hypothesis": dict(portfolio_size=1),
        "no_mde": dict(model_memory=False),
        "no_probes": dict(probes=False),
        "no_skeptic": dict(roles=("behavioral", "structural", "dynamic")),
        "independent_agents": dict(independent=True, share_evidence=False),
        "one_agent": dict(roles=("structural",)),
        "stateless_summary": dict(forgetting="stateless", model_memory=False),
        "rerank": dict(rounds=1, forgetting="none"),
        "coupled_lifecycle": dict(reset_clears_hypotheses=True),
        "transcript_only": dict(
            show_hypotheses=False,
            show_interpretation=False,
            provenance="none",
            observations_in_dialogue=True,
            dialogue_turns=6,
        ),
        "observation_deletion": dict(reset_hides_observations=True),
        "evict_recall": dict(forgetting="none", dialogue_turns=2, recall_chars=6000),
        "summary_reset": dict(reset_summary=True),
    }.get(variant, {})
    return replace(SearchConfig(), **(changes | dict(variant=variant) | overrides))


RESET_FIELDS = frozenset(
    {
        "reset_window",
        "reset_min_rounds",
        "reset_min_tokens",
        "reset_min_fraction",
        "reset_gain_rate",
        "reset_repetition",
        "reset_diversity",
    }
)
