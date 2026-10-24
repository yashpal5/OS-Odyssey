from .contiguous import (
    ALLOCATION_ALGORITHMS,
    Block,
    MemoryAllocationConfig,
    MemoryProcess,
    simulate_allocation,
)
from .paging import (
    PAGE_ALGORITHMS,
    PageReplacementConfig,
    simulate_page_replacement,
)

__all__ = [
    "ALLOCATION_ALGORITHMS",
    "Block",
    "MemoryAllocationConfig",
    "MemoryProcess",
    "simulate_allocation",
    "PAGE_ALGORITHMS",
    "PageReplacementConfig",
    "simulate_page_replacement",
]
