# Environment

The `State` class in `state.py` represents a complete Blocks World configuration.

- A block maps to another block, `TABLE`, or `HAND`.
- States are validated when created.
- `State.key()` provides a stable hashable representation for BFS.
- `State.copy()` creates an independent state.
- Derived properties such as clear blocks and the held block are calculated from the mapping.
