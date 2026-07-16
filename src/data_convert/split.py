import os
import random
from typing import Any, Optional

from data_convert.register import register


def _parse_env(path: str) -> dict[str, str]:
    env = {}
    if not os.path.isfile(path):
        return env
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            env[key.strip()] = val.strip().strip("\"'")
    return env


_env = _parse_env(os.path.join(os.getcwd(), ".env"))


def _env_float(key: str, default: float) -> float:
    raw = _env.get(key)
    return float(raw) if raw else default


def _env_bool(key: str, default: bool) -> bool:
    raw = _env.get(key, "").lower()
    if raw in ("1", "true", "yes"):
        return True
    if raw in ("0", "false", "no"):
        return False
    return default


def _env_int(key: str, default: int) -> int:
    raw = _env.get(key)
    return int(raw) if raw else default


_DEFAULT_TRAIN = _env_float("SPLIT_TRAIN", 0.7)
_DEFAULT_VAL = _env_float("SPLIT_VAL", 0.15)
_DEFAULT_TEST = _env_float("SPLIT_TEST", 0.15)
_DEFAULT_SHUFFLE = _env_bool("SPLIT_SHUFFLE", True)
_DEFAULT_SEED = _env_int("SPLIT_SEED", 42)


def _validate_ratios(train: float, val: float, test: float) -> None:
    total = train + val + test
    if abs(total - 1.0) > 1e-6:
        raise ValueError(f"ratios must sum to 1.0, got {total}")


def _split_indices(
    n: int,
    train: float,
    val: float,
    test: float,
    shuffle: bool,
    seed: Optional[int],
) -> dict[str, list[int]]:
    indices = list(range(n))
    if shuffle:
        rng = random.Random(seed)
        rng.shuffle(indices)

    t = int(n * train)
    v = int(n * (train + val))

    return {
        "train": indices[:t],
        "val": indices[t:v],
        "test": indices[v:],
    }


@register("split")
def split_dataset(
    data: list,
    train: float = _DEFAULT_TRAIN,
    val: float = _DEFAULT_VAL,
    test: float = _DEFAULT_TEST,
    shuffle: bool = _DEFAULT_SHUFFLE,
    seed: Optional[int] = _DEFAULT_SEED,
) -> dict[str, list]:
    _validate_ratios(train, val, test)
    idx = _split_indices(len(data), train, val, test, shuffle, seed)
    return {k: [data[i] for i in v] for k, v in idx.items()}


@register("split_paths")
def split_paths(
    paths: list[str],
    train: float = _DEFAULT_TRAIN,
    val: float = _DEFAULT_VAL,
    test: float = _DEFAULT_TEST,
    shuffle: bool = _DEFAULT_SHUFFLE,
    seed: Optional[int] = _DEFAULT_SEED,
) -> dict[str, list[str]]:
    _validate_ratios(train, val, test)
    idx = _split_indices(len(paths), train, val, test, shuffle, seed)
    return {k: [paths[i] for i in v] for k, v in idx.items()}


@register("split_csv")
def split_csv(
    csv_path: str,
    train: float = _DEFAULT_TRAIN,
    val: float = _DEFAULT_VAL,
    test: float = _DEFAULT_TEST,
    shuffle: bool = _DEFAULT_SHUFFLE,
    seed: Optional[int] = _DEFAULT_SEED,
) -> dict[str, list[str]]:
    with open(csv_path) as f:
        lines = [line.strip() for line in f if line.strip()]

    header = lines[0] if lines else ""
    body = lines[1:] if len(lines) > 1 else []

    _validate_ratios(train, val, test)
    idx = _split_indices(len(body), train, val, test, shuffle, seed)
    return {k: [header] + [body[i] for i in v] if header else [body[i] for i in v] for k, v in idx.items()}
