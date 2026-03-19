from __future__ import annotations

import unittest

from endstone_offhand_swap.config import (
    DEFAULT_BLOCK_INTERACTION_DEBOUNCE_MS,
    DEFAULT_OFFHANDABLE_ITEMS,
    PluginConfig,
    normalize_item_id,
)


class FakeLogger:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def warning(self, message: str) -> None:
        self.messages.append(message)


class PluginConfigTests(unittest.TestCase):
    def test_normalize_item_id_adds_minecraft_namespace(self) -> None:
        self.assertEqual(normalize_item_id("shield"), "minecraft:shield")

    def test_firework_rocket_is_not_in_default_items(self) -> None:
        self.assertNotIn("minecraft:firework_rocket", DEFAULT_OFFHANDABLE_ITEMS)

    def test_config_normalizes_and_deduplicates_items(self) -> None:
        logger = FakeLogger()
        config = PluginConfig.from_dict(
            {
                "cancel_interaction_after_swap": True,
                "block_interaction_debounce_ms": 400,
                "offhandable_items": ["shield", " minecraft:shield ", "arrow"],
            },
            logger,
        )

        self.assertEqual(config.block_interaction_debounce_ms, 400)
        self.assertEqual(
            config.offhandable_items,
            ("minecraft:shield", "minecraft:arrow"),
        )

    def test_config_uses_defaults_for_invalid_shapes(self) -> None:
        logger = FakeLogger()
        config = PluginConfig.from_dict(
            {
                "cancel_interaction_after_swap": "yes",
                "block_interaction_debounce_ms": -1,
                "offhandable_items": "shield",
            },
            logger,
        )

        self.assertTrue(config.cancel_interaction_after_swap)
        self.assertEqual(
            config.block_interaction_debounce_ms,
            DEFAULT_BLOCK_INTERACTION_DEBOUNCE_MS,
        )
        self.assertEqual(config.offhandable_items, DEFAULT_OFFHANDABLE_ITEMS)
        self.assertTrue(logger.messages)


if __name__ == "__main__":
    unittest.main()
