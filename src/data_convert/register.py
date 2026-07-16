from typing import Any, Callable, Optional

from common.logging_utils import setup_logger

logger = setup_logger("Convert")


class Convert:
    def __init__(self):
        self._registry: dict[str, Callable] = {}

    def register(self, name: Optional[str] = None) -> Callable:
        def wrapper(func: Callable) -> Callable:
            key = name if name is not None else func.__name__
            if key in self._registry:
                raise KeyError(f"convert function '{key}' is already registered")
            self._registry[key] = func
            logger.info("Registered convert [%s] → %s.%s", key, func.__module__, func.__qualname__)
            return func
        return wrapper

    def get(self, name: str) -> Callable:
        if name not in self._registry:
            raise KeyError(
                f"convert function '{name}' not found. "
                f"Available: {list(self._registry.keys())}"
            )
        logger.debug("Get convert [%s]", name)
        return self._registry[name]

    def convert(self, name: str, *args, **kwargs) -> Any:
        logger.info("Running convert [%s] ...", name)
        result = self.get(name)(*args, **kwargs)
        logger.info("Convert [%s] done → %s", name, type(result).__name__)
        return result

    def keys(self):
        return self._registry.keys()

    def __contains__(self, name: str) -> bool:
        return name in self._registry

    def __repr__(self) -> str:
        return f"Convert(registered={list(self._registry.keys())})"


convert = Convert()
register = convert.register