"""Prefix replay for the forked reset experiment (E5).

A shadow run records every LLM exchange. A branch replays that run's exchanges up to a fork
step, verifying that each request is byte-identical, then reseeds the live backend and
continues. Both branches (reset / no reset) therefore share an identical prefix even when GPU
sampling is not bit-reproducible, and differ only in what happens at the fork.
"""

from __future__ import annotations

import hashlib
import json

from morph_fl.inference.local import BudgetExceeded, InvalidModelResponse


def request_digest(messages: list[dict]) -> str:
    return hashlib.sha256(json.dumps(messages, sort_keys=True).encode()).hexdigest()


class PrefixDiverged(RuntimeError):
    """A replayed request differs from the recorded one: the prefix is not identical."""


class RecordingBackend:
    """Wraps a live backend and records each exchange for later replay."""

    def __init__(self, inner):
        self.inner = inner
        self.exchanges: list[dict] = []

    def __getattr__(self, name):
        return getattr(self.inner, name)

    def __setattr__(self, name, value):
        if name in {"inner", "exchanges"}:
            object.__setattr__(self, name, value)
        else:
            setattr(self.inner, name, value)

    def ask(self, messages, remaining, *args, **kwargs):
        before_in, before_out = self.inner.input_tokens, self.inner.output_tokens
        entry = dict(digest=request_digest(messages))
        try:
            response, raw = self.inner.ask(messages, remaining, *args, **kwargs)
            entry.update(kind="ok", response=response, raw=raw)
            return response, raw
        except BudgetExceeded as exc:
            entry.update(kind="budget", error=str(exc))
            raise
        except (ValueError, TypeError, KeyError) as exc:
            entry.update(kind="invalid", error=str(exc), raw=getattr(exc, "raw", None))
            raise
        finally:
            entry.update(
                input_tokens=self.inner.input_tokens - before_in,
                output_tokens=self.inner.output_tokens - before_out,
            )
            self.exchanges.append(entry)


class ReplayBackend:
    """Replays the first `prefix` recorded exchanges, then delegates to a live backend."""

    def __init__(self, inner, exchanges: list[dict], prefix: int, fork_seed: int | None = None):
        object.__setattr__(self, "inner", inner)
        object.__setattr__(self, "queue", list(exchanges[:prefix]))
        object.__setattr__(self, "fork_seed", fork_seed)
        object.__setattr__(self, "replayed", 0)
        object.__setattr__(self, "input_tokens", 0)
        object.__setattr__(self, "output_tokens", 0)

    def __getattr__(self, name):
        return getattr(self.inner, name)

    def __setattr__(self, name, value):
        if name in {"input_tokens", "output_tokens", "replayed", "queue", "fork_seed"}:
            object.__setattr__(self, name, value)
        else:
            setattr(self.inner, name, value)

    def ask(self, messages, remaining, *args, **kwargs):
        if self.queue:
            entry = self.queue.pop(0)
            if entry["digest"] != request_digest(messages):
                raise PrefixDiverged(f"request {self.replayed} differs from the recording")
            self.replayed += 1
            self.input_tokens += entry["input_tokens"]
            self.output_tokens += entry["output_tokens"]
            if entry["kind"] == "budget":
                raise BudgetExceeded(entry["error"])
            if entry["kind"] == "invalid":
                raise InvalidModelResponse(entry["error"], entry.get("raw"))
            return entry["response"], entry["raw"]
        if self.fork_seed is not None:
            self.inner.set_seed(self.fork_seed)
            self.fork_seed = None
        before_in, before_out = self.inner.input_tokens, self.inner.output_tokens
        try:
            return self.inner.ask(messages, remaining, *args, **kwargs)
        finally:
            self.input_tokens += self.inner.input_tokens - before_in
            self.output_tokens += self.inner.output_tokens - before_out
