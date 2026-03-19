from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence


DEFAULT_CANCEL_INTERACTION_AFTER_SWAP = True
DEFAULT_BLOCK_INTERACTION_DEBOUNCE_MS = 250
DEFAULT_OFFHANDABLE_ITEMS = (
    "minecraft:shield",
    "minecraft:totem_of_undying",
    "minecraft:arrow",
    "minecraft:nautilus_shell",
    "minecraft:map",
    "minecraft:filled_map",
    "minecraft:compass",
    "minecraft:recovery_compass",
)


@dataclass(frozen=True)
class PluginConfig:
    cancel_interaction_after_swap: bool
    block_interaction_debounce_ms: int
    offhandable_items: tuple[str, ...]

    @classmethod
    def from_dict(cls, raw_config: dict[str, Any], logger: Any) -> "PluginConfig":
        cancel_interaction_after_swap = raw_config.get(
            "cancel_interaction_after_swap", DEFAULT_CANCEL_INTERACTION_AFTER_SWAP
        )
        if not isinstance(cancel_interaction_after_swap, bool):
            logger.warning(
                "Config value 'cancel_interaction_after_swap' must be a boolean. Using default value."
            )
            cancel_interaction_after_swap = DEFAULT_CANCEL_INTERACTION_AFTER_SWAP

        block_interaction_debounce_ms = raw_config.get(
            "block_interaction_debounce_ms", DEFAULT_BLOCK_INTERACTION_DEBOUNCE_MS
        )
        if (
            isinstance(block_interaction_debounce_ms, bool)
            or not isinstance(block_interaction_debounce_ms, int)
            or block_interaction_debounce_ms < 0
        ):
            logger.warning(
                "Config value 'block_interaction_debounce_ms' must be a non-negative integer. Using default value."
            )
            block_interaction_debounce_ms = DEFAULT_BLOCK_INTERACTION_DEBOUNCE_MS

        offhandable_items = _load_item_id_list(
            raw_value=raw_config.get("offhandable_items"),
            fallback=DEFAULT_OFFHANDABLE_ITEMS,
            setting_name="offhandable_items",
            logger=logger,
        )
        return cls(
            cancel_interaction_after_swap=cancel_interaction_after_swap,
            block_interaction_debounce_ms=block_interaction_debounce_ms,
            offhandable_items=offhandable_items,
        )


def normalize_item_id(raw_value: str) -> str:
    normalized = raw_value.strip().lower()
    if ":" not in normalized:
        normalized = f"minecraft:{normalized}"
    return normalized


def _load_item_id_list(
    raw_value: Any,
    fallback: Sequence[str],
    setting_name: str,
    logger: Any,
) -> tuple[str, ...]:
    if not isinstance(raw_value, list):
        logger.warning(f"Config value '{setting_name}' must be an array. Using default value.")
        raw_value = list(fallback)

    normalized_items: list[str] = []
    seen_items: set[str] = set()

    for entry in raw_value:
        if not isinstance(entry, str):
            logger.warning(f"Skipping non-string value in '{setting_name}': {entry!r}")
            continue

        item_id = normalize_item_id(entry)
        if item_id in seen_items:
            continue

        seen_items.add(item_id)
        normalized_items.append(item_id)

    if normalized_items:
        return tuple(normalized_items)

    logger.warning(
        f"Config value '{setting_name}' produced no usable item ids. Falling back to built-in defaults."
    )
    return tuple(fallback)
