"""
fingerprint.py

Deterministic fingerprinting of a frozen market-event scenario.

Because the GA path and the random-baseline path each receive an
independently deep-copied list of MarketEvent objects, object
identity (`is`) can never be used to prove they hold the same
scenario. This module hashes a canonical content representation
instead, so two deep copies of the same scenario always produce the
same fingerprint, and any content divergence is caught immediately.
"""

import hashlib
import json
from enum import Enum
from typing import Any, Sequence


def _canonicalize(value: Any) -> Any:
    """
    Recursively convert a value into a JSON-serializable, order
    -stable representation. Enum members are reduced to their
    `.value`; dict keys are sorted so key insertion order never
    affects the resulting hash.
    """

    if isinstance(value, Enum):
        return value.value

    if isinstance(value, dict):
        return {
            str(key): _canonicalize(item)
            for key, item in sorted(
                value.items(),
                key=lambda pair: str(pair[0]),
            )
        }

    if isinstance(value, (list, tuple)):
        return [_canonicalize(item) for item in value]

    return value


def _canonical_event(event: Any) -> dict:
    """
    Build the canonical representation of a single MarketEvent.
    Deliberately reads only the five fields that define the
    scenario's content (timestamp, event_type, severity,
    description, metadata) -- not object identity.
    """

    return {
        "timestamp": int(event.timestamp),
        "event_type": _canonicalize(event.event_type),
        "severity": float(event.severity),
        "description": str(event.description),
        "metadata": _canonicalize(event.metadata),
    }


def compute_scenario_fingerprint(market_events: Sequence) -> str:
    """
    Compute a SHA-256 fingerprint of a frozen market-event scenario.

    Event order is preserved (not sorted) because it is part of the
    scenario's meaning; only per-event field representation and
    metadata key order are normalized.
    """

    canonical_events = [
        _canonical_event(event) for event in market_events
    ]

    canonical_json = json.dumps(
        canonical_events,
        sort_keys=True,
        separators=(",", ":"),
    )

    return hashlib.sha256(
        canonical_json.encode("utf-8")
    ).hexdigest()
