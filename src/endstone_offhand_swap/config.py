from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence


DEFAULT_CANCEL_INTERACTION_AFTER_SWAP = True
DEFAULT_OFFHANDABLE_ITEMS = (
    "minecraft:shield",
    "minecraft:totem_of_undying",
    "minecraft:arrow",
    "minecraft:firework_rocket",
    "minecraft:nautilus_shell",
    "minecraft:map",
    "minecraft:filled_map",
    "minecraft:compass",
    "minecraft:recovery_compass",
)
U_DYNAMIC_LIGHT_PLUGIN_NAME = "u_dynamic_light"
DEFAULT_U_LIGHT_EXTRA_ITEMS = (
    "minecraft:torch",
    "minecraft:soul_torch",
    "minecraft:redstone_torch",
)


@dataclass(frozen=True)
class PluginConfig:
    cancel_interaction_after_swap: bool
    offhandable_items: tuple[str, ...]
    u_light_extra_items: tuple[str, ...]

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

        offhandable_items = _load_item_id_list(
            raw_value=raw_config.get("offhandable_items"),
            fallback=DEFAULT_OFFHANDABLE_ITEMS,
            setting_name="offhandable_items",
            logger=logger,
        )
        u_light_extra_items = _load_item_id_list(
            raw_value=raw_config.get("u_light_extra_items"),
            fallback=DEFAULT_U_LIGHT_EXTRA_ITEMS,
            setting_name="u_light_extra_items",
            logger=logger,
        )
        return cls(
            cancel_interaction_after_swap=cancel_interaction_after_swap,
            offhandable_items=offhandable_items,
            u_light_extra_items=u_light_extra_items,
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

    validated_items: list[str] = []
    seen_items: set[str] = set()

    for entry in raw_value:
        if not isinstance(entry, str):
            logger.warning(f"Skipping non-string value in '{setting_name}': {entry!r}")
            continue

        item_id = normalize_item_id(entry)
        if item_id in seen_items:
            continue

        if not _item_type_exists(item_id):
            logger.warning(f"Skipping unknown item type in '{setting_name}': {item_id}")
            continue

        seen_items.add(item_id)
        validated_items.append(item_id)

    if validated_items:
        return tuple(validated_items)

    logger.warning(
        f"Config value '{setting_name}' produced no valid item ids. Falling back to built-in defaults."
    )
    return tuple(fallback)
def _item_type_exists(item_id: str) -> bool:
    try:
        from endstone.inventory import ItemType
    except Exception:
        return True

    return ItemType.get(item_id) is not None
