"""Compare host CPU usage across alternating matched workload intervals."""

import subprocess, sys, statistics, time, json


def counters():
    with open("/proc/stat") as f:
        a = list(map(int, f.readline().split()[1:9]))
    return sum(a), a[3] + a[4]


def measure(seconds):
    total, idle = counters()
    time.sleep(seconds)
    end, rest = counters()
    return 100 * (1 - (rest - idle) / (end - total))


if __name__ == "__main__":
    group = sys.argv[1]
    seconds = int(sys.argv[2])
    plain, active = [], []
    for i in range(4):
        for enabled in [False, True] if i % 2 == 0 else [True, False]:
            if not enabled:
                plain.append(measure(seconds))
                continue
            with subprocess.Popen(
                [sys.executable, "main.py", "capture", group, str(seconds + 5)],
                stdout=subprocess.DEVNULL,
            ) as proc:
                try:
                    time.sleep(3)
                    active.append(measure(seconds))
                    if proc.poll() is not None:
                        raise RuntimeError("collector exited")
                finally:
                    proc.terminate()
    print(
        json.dumps(
            dict(
                baseline=plain,
                traced=active,
                percentage_points=statistics.mean(active) - statistics.mean(plain),
            )
        )
    )
