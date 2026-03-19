from __future__ import annotations

import unittest

from endstone_offhand_swap.config import PluginConfig
from endstone_offhand_swap.services import OffhandSwapService


class FakePluginManager:
    def __init__(self, enabled_plugins: set[str]) -> None:
        self._enabled_plugins = enabled_plugins

    def is_plugin_enabled(self, plugin_name: str) -> bool:
        return plugin_name in self._enabled_plugins


class FakeItemType:
    def __init__(self, item_id: str) -> None:
        self.id = item_id


class FakeItemStack:
    def __init__(self, item_id: str) -> None:
        self.type = FakeItemType(item_id)


class FakeInventory:
    def __init__(self, main_hand, off_hand) -> None:
        self.item_in_main_hand = main_hand
        self.item_in_off_hand = off_hand


class FakePlayer:
    def __init__(self, inventory: FakeInventory) -> None:
        self.inventory = inventory


class OffhandSwapServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = PluginConfig(
            cancel_interaction_after_swap=True,
            offhandable_items=("minecraft:shield",),
            u_light_extra_items=("minecraft:torch",),
        )
        self.service = OffhandSwapService(self.config)

    def test_can_swap_base_item_without_u_light(self) -> None:
        plugin_manager = FakePluginManager(set())
        self.assertTrue(self.service.can_swap_item("minecraft:shield", plugin_manager))
        self.assertFalse(self.service.can_swap_item("minecraft:torch", plugin_manager))

    def test_can_swap_u_light_extra_item_when_plugin_enabled(self) -> None:
        plugin_manager = FakePluginManager({"u_dynamic_light"})
        self.assertTrue(self.service.can_swap_item("minecraft:torch", plugin_manager))

    def test_swap_moves_full_items_between_hands(self) -> None:
        main_hand_item = FakeItemStack("minecraft:shield")
        off_hand_item = FakeItemStack("minecraft:arrow")
        player = FakePlayer(FakeInventory(main_hand_item, off_hand_item))

        swapped = self.service.swap_player_main_hand_to_off_hand(player)

        self.assertTrue(swapped)
        self.assertIs(player.inventory.item_in_off_hand, main_hand_item)
        self.assertIs(player.inventory.item_in_main_hand, off_hand_item)

    def test_swap_handles_empty_offhand(self) -> None:
        main_hand_item = FakeItemStack("minecraft:shield")
        player = FakePlayer(FakeInventory(main_hand_item, None))

        swapped = self.service.swap_player_main_hand_to_off_hand(player)

        self.assertTrue(swapped)
        self.assertIs(player.inventory.item_in_off_hand, main_hand_item)
        self.assertIsNone(player.inventory.item_in_main_hand)


if __name__ == "__main__":
    unittest.main()
