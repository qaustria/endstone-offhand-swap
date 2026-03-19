# Offhand Swap

Offhand Swap lets players move allowed items into their offhand just by right-clicking.

If the item in the player's main hand is allowed, the plugin swaps it with whatever is already in the offhand. The full item is moved without being changed. Custom names, enchantments, and NBT data remain the same.

By default, the plugin works on both right-click air and right-click block interactions. When a swap happens on a block click, the interaction is cancelled by default so the player does not also place or use the item by accident.

## U-Light support

If `u_dynamic_light` is enabled on the server, the plugin can also allow torch items in the offhand. That list is configurable.

## Config

The plugin creates a `config.toml` where you can control:

- whether the original right-click should be cancelled after a successful swap
- which items are allowed in the offhand
- which extra items should become allowed when U-Light is enabled

The default allowed items are:

- shield
- totem of undying
- arrow
- firework rocket
- nautilus shell
- map
- filled map
- compass
- recovery compass

## License

This project uses the MIT license.
