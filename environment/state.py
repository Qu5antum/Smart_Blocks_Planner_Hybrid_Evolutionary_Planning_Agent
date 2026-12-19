"""State representation for the Blocks World environment."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, ClassVar

if TYPE_CHECKING:
    from .actions import Action


class InvalidStateError(ValueError):
    """Raised when a state violates the Blocks World rules."""


@dataclass
class State:
    """A Blocks World configuration.

    ``blocks`` maps every block to its support. A support is either another
    block name, ``TABLE``, or ``HAND``.
    """

    TABLE: ClassVar[str] = "TABLE"
    HAND: ClassVar[str] = "HAND"

    blocks: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Validate the state as soon as it is created."""
        self.blocks = dict(self.blocks)
        self.validate()

    def copy(self) -> State:
        """Return an independent copy of this state."""
        return State(self.blocks.copy())

    def key(self) -> tuple[tuple[str, str], ...]:
        """Return a stable, hashable key for search algorithms."""
        return tuple(sorted(self.blocks.items()))

    def validate(self) -> None:
        """Validate all structural rules of a Blocks World state."""
        block_names = set(self.blocks)

        for block, support in self.blocks.items():
            if not isinstance(block, str) or not block:
                raise InvalidStateError("Block names must be non-empty strings")
            
            if not isinstance(support, str) or not support:
                raise InvalidStateError(
                    f"Support for block {block!r} must be a non-empty string"
                )
            
            if support not in block_names and support not in {self.TABLE, self.HAND}:
                raise InvalidStateError(
                    f"Block {block!r} refers to unknown support {support!r}"
                )
            
            if support == block:
                raise InvalidStateError(f"Block {block} cannot support itself")

        held_blocks = [block for block, support in self.blocks.items() if support == self.HAND]

        if len(held_blocks) > 1:
            raise InvalidStateError("The robot cannot hold more than one block")

        supported_blocks: dict[str, list[str]] = {}
        
        for block, support in self.blocks.items():
            if support in block_names:
                supported_blocks.setdefault(support, []).append(block)

        for support, children in supported_blocks.items():
            if len(children) > 1:
                raise InvalidStateError(
                    f"Block {support} cannot support multiple blocks: {children}"
                )

        held_block = held_blocks[0] if held_blocks else None
        if held_block is not None and held_block in supported_blocks:
            raise InvalidStateError(
                f"Held block {held_block} cannot support another block"
            )

        for block in block_names:
            self._validate_chain(block, block_names)

    def _validate_chain(self, start: str, block_names: set[str]) -> None:
        """Reject cycles while following the support chain from ``start``."""
        visited: set[str] = set()
        current = start

        while current in block_names:
            if current in visited:
                raise InvalidStateError("Circular stacking relationships are not allowed")
            visited.add(current)
            current = self.blocks[current]

    def _require_block(self, block: str) -> None:
        if block not in self.blocks:
            raise KeyError(f"Unknown block: {block}")

    def is_clear(self, block: str) -> bool:
        """Return whether no other block is directly on ``block``."""
        self._require_block(block)
        return block not in self.blocks.values()

    def held_block(self) -> str | None:
        """Return the block held by the robot, or ``None``."""
        for block, support in self.blocks.items():
            if support == self.HAND:
                return block
        return None

    def hand_empty(self) -> bool:
        """Return whether the robot is holding no block."""
        return self.held_block() is None

    def support_of(self, block: str) -> str:
        """Return the support of ``block``."""
        self._require_block(block)
        return self.blocks[block]

    def is_goal(self, goal: State) -> bool:
        """Return whether this state exactly matches ``goal``."""
        if not isinstance(goal, State):
            raise TypeError("goal must be a State instance")
        return self.key() == goal.key()

    def get_legal_actions(self) -> list[Action]:
        """Return all actions currently legal in this state.

        The local import avoids a runtime circular dependency between the
        state and action modules while exposing the shared object API.
        """
        from .actions import get_legal_actions

        return get_legal_actions(self)
