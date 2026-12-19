import os

# Max speed reduction (mph) allowed for Smart Cruise Control (Vision/Map) curve slowdown.
# 0 = off (no cap, stock behavior). Plain file because the params key list is compiled into libparams_c.so.
SCC_MAX_DROP_FILE = "/data/gv70/scc_max_drop"
SCC_MAX_DROP_DEFAULT = 10
SCC_MAX_DROP_MIN = 0
SCC_MAX_DROP_MAX = 10


def get_scc_max_drop_options() -> list[int]:
  return list(range(SCC_MAX_DROP_MIN, SCC_MAX_DROP_MAX + 1))


def read_scc_max_drop() -> int:
  try:
    with open(SCC_MAX_DROP_FILE) as f:
      value = int(float(f.read().strip()))
  except (OSError, ValueError):
    return SCC_MAX_DROP_DEFAULT
  return min(max(value, SCC_MAX_DROP_MIN), SCC_MAX_DROP_MAX)


def write_scc_max_drop(value: int) -> None:
  value = min(max(int(value), SCC_MAX_DROP_MIN), SCC_MAX_DROP_MAX)
  os.makedirs(os.path.dirname(SCC_MAX_DROP_FILE), exist_ok=True)
  tmp = SCC_MAX_DROP_FILE + ".tmp"
  with open(tmp, "w") as f:
    f.write(f"{value}")
    f.flush()
    os.fsync(f.fileno())
  os.replace(tmp, SCC_MAX_DROP_FILE)
