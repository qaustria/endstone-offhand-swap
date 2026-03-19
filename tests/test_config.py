from __future__ import annotations

import unittest
from unittest.mock import patch

from endstone_offhand_swap.config import (
    DEFAULT_OFFHANDABLE_ITEMS,
    PluginConfig,
    U_DYNAMIC_LIGHT_PLUGIN_NAME,
    normalize_item_id,
)


class FakeLogger:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def warning(self, message: str) -> None:
        self.messages.append(message)


def fake_item_type_get(name: str):
    valid_ids = {
        "minecraft:shield",
        "minecraft:totem_of_undying",
        "minecraft:torch",
        "minecraft:arrow",
        "minecraft:firework_rocket",
        "minecraft:nautilus_shell",
        "minecraft:map",
        "minecraft:filled_map",
        "minecraft:compass",
        "minecraft:recovery_compass",
        "minecraft:soul_torch",
        "minecraft:redstone_torch",
    }
    return object() if name in valid_ids else None


class PluginConfigTests(unittest.TestCase):
    def test_normalize_item_id_adds_minecraft_namespace(self) -> None:
        self.assertEqual(normalize_item_id("shield"), "minecraft:shield")

    @patch(
        "endstone_offhand_swap.config._item_type_exists",
        side_effect=lambda name: fake_item_type_get(name) is not None,
    )
    def test_config_filters_unknown_items(self, _mock_get) -> None:
        logger = FakeLogger()
        config = PluginConfig.from_dict(
            {
                "cancel_interaction_after_swap": True,
                "offhandable_items": ["shield", "minecraft:unknown_item", "arrow"],
                "u_light_extra_items": ["torch"],
            },
            logger,
        )

        self.assertEqual(
            config.offhandable_items,
            ("minecraft:shield", "minecraft:arrow"),
        )
        self.assertEqual(config.u_light_extra_items, ("minecraft:torch",))
        self.assertTrue(any("unknown item type" in message for message in logger.messages))

    @patch("endstone_offhand_swap.config._item_type_exists", side_effect=lambda name: fake_item_type_get(name) is not None)
    def test_config_uses_defaults_for_invalid_shapes(self, _mock_get) -> None:
        logger = FakeLogger()
        config = PluginConfig.from_dict(
            {
                "cancel_interaction_after_swap": "yes",
                "offhandable_items": "shield",
                "u_light_extra_items": [],
            },
            logger,
        )

        self.assertTrue(config.cancel_interaction_after_swap)
        self.assertEqual(config.offhandable_items, DEFAULT_OFFHANDABLE_ITEMS)
        self.assertTrue(logger.messages)

    def test_u_dynamic_light_plugin_name_is_fixed(self) -> None:
        self.assertEqual(U_DYNAMIC_LIGHT_PLUGIN_NAME, "u_dynamic_light")


if __name__ == "__main__":
    unittest.main()
