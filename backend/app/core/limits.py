"""Documented input limits (Technical Design §5, §11).

Limits protect the local application from accidental resource exhaustion and
are enforced in the simulation core so the API and CLI behave identically.
"""

SCHEMA_VERSION = "1.0"

# CPU scheduling
CPU_MAX_PROCESSES = 50
CPU_MAX_ARRIVAL = 1000
CPU_MAX_BURST = 100
CPU_MAX_QUANTUM = 100
CPU_MAX_PRIORITY = 999

# Memory Allocation
MEM_MAX_BLOCKS = 100
MEM_MAX_PROCESSES = 100
MEM_MAX_SIZE = 1_000_000

# Page Replacement
PAGE_MAX_FRAMES = 50
PAGE_MAX_REFERENCES = 1000

# Deadlock
DEADLOCK_MAX_PROCESSES = 50
DEADLOCK_MAX_RESOURCES = 20
DEADLOCK_MAX_INSTANCES = 1000

# Generic
MAX_EVENTS = 25_000
MAX_COMPARE_ALGORITHMS = 8
RUN_STORE_CAPACITY = 200
