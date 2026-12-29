import json, sys, time, statistics
from collections import deque, defaultdict


def capture(cgroup, seconds):
    from bcc import BPF

    program = BPF(
        text="""
    struct event { u64 ts; u32 tid; u32 id; };
    BPF_PERF_OUTPUT(events);
    TRACEPOINT_PROBE(raw_syscalls, sys_enter) {
        if (bpf_get_current_cgroup_id() != GROUP_IDULL) return 0;
        struct event e = {};
        e.ts = bpf_ktime_get_ns();
        e.tid = (u32)bpf_get_current_pid_tgid();
        e.id = args->id;
        events.perf_submit(args, &e, sizeof(e));
        return 0;
    }
    """.replace("GROUP_ID", str(int(cgroup)))
    )

    def receive(cpu, data, size):
        e = program["events"].event(data)
        print(json.dumps([e.ts, e.tid, e.id, time.monotonic_ns()]), flush=True)

    def lost(cpu, count):
        print("Lost events:", count, file=sys.stderr)

    program["events"].open_perf_buffer(receive, lost_cb=lost)
    until = time.monotonic() + float(seconds)
    while time.monotonic() < until:
        program.perf_buffer_poll(timeout=100)


def windows(rows):
    history = defaultdict(lambda: deque(maxlen=3))
    for ts, tid, call, received in rows:
        h = history[tid]
        h.append(call)
        if len(h) == 3:
            yield ts, tid, tuple(h), received


def evaluate(training, events, benign_hours=None):
    profile = {w for _, _, w, _ in windows(training)}
    if not profile:
        raise ValueError("No complete training windows")
    alerts = []
    cpu = time.process_time()
    for ts, tid, w, received in windows(events):
        if w not in profile:
            alerts.append(
                dict(ts=ts, tid=tid, sequence=w, delivery_us=(received - ts) / 1000)
            )
    elapsed = time.process_time() - cpu
    return dict(
        profile_size=len(profile),
        alerts=alerts,
        analysis_cpu_ms=elapsed * 1000,
        median_delivery_us=statistics.median(a["delivery_us"] for a in alerts)
        if alerts
        else None,
        false_alarms_per_hour=len(alerts) / benign_hours if benign_hours else None,
    )


def read(path):
    with open(path) as f:
        for line in f:
            yield json.loads(line)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "capture":
        capture(*args[1:])
    else:
        train, test, *hours = args or ["train.jsonl", "mixed.jsonl"]
        print(
            json.dumps(
                evaluate(read(train), read(test), float(hours[0]) if hours else None),
                indent=2,
            )
        )
