from __future__ import annotations

import time

from endstone_offhand_swap.config import PluginConfig


class OffhandSwapService:
    def __init__(self, config: PluginConfig) -> None:
        self._config = config
        self._last_block_swap_times: dict[object, float] = {}

    def is_supported_action(self, action) -> bool:
        action_name = getattr(action, "name", str(action))
        return action_name in ("RIGHT_CLICK_AIR", "RIGHT_CLICK_BLOCK")

    def can_swap_item(self, item_type_id: str) -> bool:
        return item_type_id in self._config.offhandable_items

    def is_block_swap_on_cooldown(self, action, player, now: float | None = None) -> bool:
        if not self._is_block_interaction(action):
            return False

        if self._config.block_interaction_debounce_ms <= 0:
            return False

        last_swap_time = self._last_block_swap_times.get(player.unique_id)
        if last_swap_time is None:
            return False

        current_time = time.monotonic() if now is None else now
        debounce_seconds = self._config.block_interaction_debounce_ms / 1000
        return current_time - last_swap_time < debounce_seconds

    def record_swap(self, action, player, now: float | None = None) -> None:
        if not self._is_block_interaction(action):
            return

        if self._config.block_interaction_debounce_ms <= 0:
            return

        self._last_block_swap_times[player.unique_id] = time.monotonic() if now is None else now

    def swap_player_main_hand_to_off_hand(self, player) -> bool:
        inventory = player.inventory
        main_hand_item = inventory.item_in_main_hand
        if main_hand_item is None:
            return False

        off_hand_item = inventory.item_in_off_hand
        inventory.item_in_off_hand = main_hand_item
        inventory.item_in_main_hand = off_hand_item
        return True

    def effective_item_ids(self) -> tuple[str, ...]:
        return self._config.offhandable_items

    def _is_block_interaction(self, action) -> bool:
        action_name = getattr(action, "name", str(action))
        return action_name == "RIGHT_CLICK_BLOCK"
