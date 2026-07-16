import os
import sys
import time
import traceback
from datetime import datetime
from functools import wraps
from typing import Any, Callable, Optional

from common.logging_utils import setup_logger

logger = setup_logger("Task")
_REPORT_DIR = os.path.join(os.getcwd(), "report")
_LOG_DIR = os.path.join(os.getcwd(), "log")


def _daemonize(name: str) -> None:
    sys.stdout.flush()
    sys.stderr.flush()
    pid = os.fork()
    if pid > 0:
        print(f"[Task {name}] started in background (PID {pid})")
        sys.stdout.flush()
        sys.exit(0)

    os.setsid()
    pid = os.fork()
    if pid > 0:
        sys.exit(0)

    os.chdir(os.getcwd())
    os.umask(0)

    os.makedirs(_LOG_DIR, exist_ok=True)
    logpath = os.path.join(_LOG_DIR, f"{name}.log")
    f = open(logpath, "a", buffering=1)
    os.dup2(f.fileno(), sys.stdout.fileno())
    os.dup2(f.fileno(), sys.stderr.fileno())
    f.close()


class Task:
    def __init__(self):
        self._registry: dict[str, Callable] = {}
        os.makedirs(_REPORT_DIR, exist_ok=True)

    def register(self, name: Optional[str] = None, daemon: bool = False) -> Callable:
        def decorator(func: Callable) -> Callable:
            key = name if name is not None else func.__name__
            self._registry[key] = func
            logger.info("Registered task [%s] → %s.%s", key, func.__module__, func.__qualname__)

            @wraps(func)
            def wrapper(*args, **kwargs) -> Any:
                if daemon:
                    _daemonize(key)

                t0 = time.time()
                t0_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                error = None
                result = None
                try:
                    result = func(*args, **kwargs)
                    return result
                except Exception as e:
                    error = e
                    raise
                finally:
                    t1_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    elapsed = time.time() - t0
                    self._save_report(key, t0_str, t1_str, elapsed, result, error)

            return wrapper
        return decorator

    def _save_report(
        self,
        name: str,
        t0_str: str,
        t1_str: str,
        elapsed: float,
        result: Any,
        error: Optional[Exception],
    ) -> None:
        status = "FAILED" if error else "SUCCESS"
        elapsed_str = f"{elapsed:.2f}s"

        lines = [
            f"# Task Report: {name}",
            "",
            f"- **Status**: {status}",
            f"- **Start**: {t0_str}",
            f"- **End**:   {t1_str}",
            f"- **Elapsed**: {elapsed_str}",
            "",
        ]
        if error:
            lines.append("## Error")
            lines.append("")
            lines.append(f"```")
            lines.append(str(error))
            lines.append(traceback.format_exc().rstrip())
            lines.append("```")
        else:
            lines.append("## Output")
            lines.append("")
            lines.append(f"{result}")

        lines.append("")

        filename = f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = os.path.join(_REPORT_DIR, filename)
        with open(filepath, "w") as f:
            f.write("\n".join(lines))
        logger.info("Report saved → %s", filepath)


task = Task()
register = task.register
