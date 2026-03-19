__all__ = ["OffhandSwapPlugin"]


def __getattr__(name: str):
    if name == "OffhandSwapPlugin":
        from .plugin import OffhandSwapPlugin

        return OffhandSwapPlugin
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
