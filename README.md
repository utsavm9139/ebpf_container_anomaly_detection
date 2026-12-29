# Container syscall monitor

The included synthetic x86-64 traces exercise per-thread triples. Each unseen window generates an alert. JSON lines contain monotonic event time in ns, thread ID, syscall number and receipt time in ns. Use the same architecture and application version for all captures.

## Live Linux collection

Use a dedicated Linux cgroup v2 host with BCC Python bindings, matching kernel headers, tracefs and authorized BPF access. Use the system Python with BCC installed. Replace 12345 with the inode from `stat -c %i /sys/fs/cgroup/YOUR_CONTAINER`. Run integration tests during training and a separate normal workload during validation.

```sh
sudo /usr/bin/python3 main.py capture 12345 60 > baseline.jsonl
sudo /usr/bin/python3 main.py capture 12345 3600 > validation.jsonl
python main.py baseline.jsonl validation.jsonl 1
sudo /usr/bin/python3 overhead.py 12345 30
```

Only supply elapsed hours for all-benign validation. Omit hours for mixed traffic. Keep a steady workload for alternating CPU measurements. Host CPU percentage-point differences include unrelated activity. Delivery latency ends at the collector callback. Analysis CPU time covers offline replay. Discard runs reporting lost events. Exact cgroup matching excludes descendants. TID reuse and benign changes can cause alerts. Novelty alone does not identify intent. Live attachment and overhead remain unverified here.

## Quick start

From the extracted repository root on Linux with Python 3.12, run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python main.py
```

See [sample.json](sample.json) for a recorded run. Timing varies by machine.
