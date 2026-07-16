from typing import Any, Callable, Dict, Optional, TypeVar

from common.logging_utils import setup_logger

T = TypeVar("T")

logger = setup_logger("Registry")


class Registry:
    def __init__(self, name: str):
        self._name = name
        self._registry: Dict[str, Any] = {}

    @property
    def name(self) -> str:
        return self._name

    def register(self, name: Optional[str] = None) -> Callable[[T], T]:
        def wrapper(obj: T) -> T:
            key = name if name is not None else obj.__name__
            if key in self._registry:
                raise KeyError(
                    f"'{key}' is already registered in registry '{self._name}'"
                )
            self._registry[key] = obj
            logger.info("Registered [%s] → %s.%s", key, obj.__module__, obj.__qualname__)
            return obj
        return wrapper

    def get(self, name: str) -> Any:
        if name not in self._registry:
            raise KeyError(
                f"'{name}' not found in registry '{self._name}'. "
                f"Available: {list(self._registry.keys())}"
            )
        logger.debug("Get [%s] from %s", name, self._name)
        return self._registry[name]

    def build(self, name: str, **kwargs) -> Any:
        obj = self.get(name)
        instance = obj(**kwargs)
        logger.info("Built [%s] ← %s(%s)", name, obj.__qualname__, kwargs)
        return instance

    def remove(self, name: str) -> None:
        if name not in self._registry:
            logger.warning("Remove skipped: [%s] not in %s", name, self._name)
            return
        del self._registry[name]
        logger.info("Removed [%s] from %s", name, self._name)

    def contains(self, name: str) -> bool:
        return name in self._registry

    def keys(self):
        return self._registry.keys()

    def values(self):
        return self._registry.values()

    def items(self):
        return self._registry.items()

    def __contains__(self, name: str) -> bool:
        return self.contains(name)

    def __repr__(self) -> str:
        return f"Registry(name='{self._name}', items={list(self._registry.keys())})"


MODELS = Registry("models")
DATASETS = Registry("datasets")
OPTIMIZERS = Registry("optimizers")
LOSSES = Registry("losses")
SCHEDULERS = Registry("schedulers")
TRANSFORMS = Registry("transforms")
HOOKS = Registry("hooks")
METRICS = Registry("metrics")
