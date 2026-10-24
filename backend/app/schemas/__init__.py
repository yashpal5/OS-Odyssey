"""Pydantic request contracts (Technical Design §6, API spec §4–5).

Pydantic handles structural/type validation (-> 400 INVALID_INPUT). Domain
rules such as duplicate PIDs or missing priorities live in the simulation core
(-> 422 DOMAIN_CONSTRAINT_VIOLATION) so the CLI enforces them identically.
"""
