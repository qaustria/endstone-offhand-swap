
from endstone.event import PlayerInteractEvent, event_handler
from endstone.plugin import Plugin

from endstone_offhand_swap.config import PluginConfig
from endstone_offhand_swap.services import OffhandSwapService


class OffhandSwapPlugin(Plugin):
    api_version = "0.11"
    load = "POSTWORLD"
    prefix = "OffhandSwap"
    description = "Swap configured items into the offhand when players right-click."

    def on_load(self) -> None:
        self.save_default_config()
        self._config = PluginConfig.from_dict(self.config, self.logger)
        self._swap_service = OffhandSwapService(self._config)

    def on_enable(self) -> None:
        self.register_events(self)

    @event_handler
    def on_player_interact(self, event: PlayerInteractEvent) -> None:
        if not self._swap_service.is_supported_action(event.action):
            return

        if not event.has_item or event.item is None:
            return

        current_main_hand_item = event.player.inventory.item_in_main_hand
        if current_main_hand_item is None:
            return

        item_type_id = current_main_hand_item.type.id
        if not self._swap_service.can_swap_item(item_type_id):
            return

        if self._swap_service.is_block_swap_on_cooldown(event.action, event.player):
            return

        if self._config.cancel_interaction_after_swap:
            event.cancel()

        if self._swap_service.swap_player_main_hand_to_off_hand(event.player):
            self._swap_service.record_swap(event.action, event.player)
