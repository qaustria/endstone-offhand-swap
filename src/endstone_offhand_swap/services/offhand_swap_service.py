from __future__ import annotations

from endstone_offhand_swap.config import PluginConfig, U_DYNAMIC_LIGHT_PLUGIN_NAME


class OffhandSwapService:
    def __init__(self, config: PluginConfig) -> None:
        self._config = config

    def is_supported_action(self, action) -> bool:
        action_name = getattr(action, "name", str(action))
        return action_name in ("RIGHT_CLICK_AIR", "RIGHT_CLICK_BLOCK")

    def can_swap_item(self, item_type_id: str, plugin_manager) -> bool:
        return item_type_id in self._effective_item_ids(plugin_manager)

    def swap_player_main_hand_to_off_hand(self, player) -> bool:
        inventory = player.inventory
        main_hand_item = inventory.item_in_main_hand
        if main_hand_item is None:
            return False

        off_hand_item = inventory.item_in_off_hand
        inventory.item_in_off_hand = main_hand_item
        inventory.item_in_main_hand = off_hand_item
        return True

    def is_u_light_enabled(self, plugin_manager) -> bool:
        try:
            return plugin_manager.is_plugin_enabled(U_DYNAMIC_LIGHT_PLUGIN_NAME)
        except Exception:
            return False

    def effective_item_ids(self, plugin_manager) -> tuple[str, ...]:
        return tuple(sorted(self._effective_item_ids(plugin_manager)))

    def _effective_item_ids(self, plugin_manager) -> set[str]:
        item_ids = set(self._config.offhandable_items)
        if self.is_u_light_enabled(plugin_manager):
            item_ids.update(self._config.u_light_extra_items)
        return item_ids
