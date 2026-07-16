import os

_DIRS = ["data", "models", "report", "log"]


def init():
    for d in _DIRS:
        os.makedirs(d, exist_ok=True)
        print(f"  created  {d}/")
