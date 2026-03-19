from __future__ import annotations

import unittest
import uuid

from endstone_offhand_swap.config import PluginConfig
from endstone_offhand_swap.services import OffhandSwapService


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
        self.unique_id = uuid.uuid4()
        self.inventory = inventory


class FakeAction:
    def __init__(self, name: str) -> None:
        self.name = name


class OffhandSwapServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = PluginConfig(
            cancel_interaction_after_swap=True,
            block_interaction_debounce_ms=250,
            offhandable_items=("minecraft:shield",),
        )
        self.service = OffhandSwapService(self.config)

    def test_can_swap_allowed_items(self) -> None:
        self.assertTrue(self.service.can_swap_item("minecraft:shield"))
        self.assertFalse(self.service.can_swap_item("minecraft:torch"))

    def test_block_swap_debounce_only_applies_within_window(self) -> None:
        player = FakePlayer(FakeInventory(None, None))
        action = FakeAction("RIGHT_CLICK_BLOCK")

        self.assertFalse(self.service.is_block_swap_on_cooldown(action, player, now=10.0))

        self.service.record_swap(action, player, now=10.0)

        self.assertTrue(self.service.is_block_swap_on_cooldown(action, player, now=10.1))
        self.assertFalse(self.service.is_block_swap_on_cooldown(action, player, now=10.3))

    def test_right_click_air_is_not_debounced(self) -> None:
        player = FakePlayer(FakeInventory(None, None))
        action = FakeAction("RIGHT_CLICK_AIR")

        self.service.record_swap(action, player, now=10.0)

        self.assertFalse(self.service.is_block_swap_on_cooldown(action, player, now=10.1))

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

    def test_zero_debounce_disables_block_throttle(self) -> None:
        service = OffhandSwapService(
            PluginConfig(
                cancel_interaction_after_swap=True,
                block_interaction_debounce_ms=0,
                offhandable_items=("minecraft:shield",),
            )
        )
        player = FakePlayer(FakeInventory(None, None))
        action = FakeAction("RIGHT_CLICK_BLOCK")

        service.record_swap(action, player, now=10.0)

        self.assertFalse(service.is_block_swap_on_cooldown(action, player, now=10.01))


if __name__ == "__main__":
    unittest.main()
