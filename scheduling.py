from collections import deque

class Process:
    def __init__(self, pid, arrival_time, burst_time):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0

    def calculate_metrics(self):
        self.turnaround_time = self.completion_time - self.arrival_time
        self.waiting_time = self.turnaround_time - self.burst_time

def load_data():
    # Dataset: 5 processes handling tasks for CampusPrashasan
    return [
        Process("P1", 0, 8),
        Process("P2", 1, 4),
        Process("P3", 2, 9),
        Process("P4", 3, 2),
        Process("P5", 4, 5)
    ]

# 1. First-Come, First-Served (FCFS)
def run_fcfs(procs):
    procs.sort(key=lambda p: p.arrival_time)
    
    t = 0
    for p in procs:
        if t < p.arrival_time:
            t = p.arrival_time
        t += p.burst_time
        p.completion_time = t
        p.calculate_metrics()
    return procs

# 2. Non-Preemptive Shortest Job First (SJF)
def run_sjf(procs):
    n = len(procs)
    completed = []
    ready_queue = []
    t = 0
    unvisited = sorted(procs, key=lambda p: p.arrival_time)

    while len(completed) < n:
        while unvisited and unvisited[0].arrival_time <= t:
            ready_queue.append(unvisited.pop(0))

        if not ready_queue:
            t = unvisited[0].arrival_time
            continue

        # Tiebreak rule: Smallest Burst Time -> Earlier Arrival -> Definition order
        ready_queue.sort(key=lambda p: (p.burst_time, p.arrival_time))
        p = ready_queue.pop(0)

        t += p.burst_time
        p.completion_time = t
        p.calculate_metrics()
        completed.append(p)

    return completed

# 3. Round Robin
def run_round_robin(procs, quantum):
    proc_map = {p.pid: p for p in procs}
    unvisited = sorted(procs, key=lambda p: p.arrival_time)
    ready_queue = deque()
    t = 0
    
    if unvisited:
        t = unvisited[0].arrival_time
        while unvisited and unvisited[0].arrival_time <= t:
            ready_queue.append(unvisited.pop(0))

    while ready_queue or unvisited:
        if not ready_queue and unvisited:
            t = unvisited[0].arrival_time
            while unvisited and unvisited[0].arrival_time <= t:
                ready_queue.append(unvisited.pop(0))

        p = ready_queue.popleft()
        exec_time = min(quantum, p.remaining_time)
        p.remaining_time -= exec_time
        t += exec_time

        # First enqueue processes that arrived during this time slot
        newly_arrived = []
        while unvisited and unvisited[0].arrival_time <= t:
            newly_arrived.append(unvisited.pop(0))
        ready_queue.extend(newly_arrived)

        # Then re-enqueue the preempted process if work remains
        if p.remaining_time > 0:
            ready_queue.append(p)
        else:
            p.completion_time = t
            p.calculate_metrics()

    return list(proc_map.values())

def print_table(title, procs):
    print(f"\n=== {title} ===")
    print(f"{'PID':<6}{'Arrival':<10}{'Burst':<8}{'Wait':<10}{'Turnaround':<12}")
    print("-" * 46)
    
    procs_sorted = sorted(procs, key=lambda p: p.pid)
    total_wt = sum(p.waiting_time for p in procs_sorted)
    total_tat = sum(p.turnaround_time for p in procs_sorted)
    n = len(procs_sorted)

    for p in procs_sorted:
        print(f"{p.pid:<6}{p.arrival_time:<10}{p.burst_time:<8}{p.waiting_time:<10}{p.turnaround_time:<12}")

    print("-" * 46)
    print(f"Avg Wait Time: {total_wt / n:.2f}")
    print(f"Avg Turnaround Time: {total_tat / n:.2f}")

if __name__ == "__main__":
    q = 3
    print_table("FCFS", run_fcfs(load_data()))
    print_table("SJF (Non-Preemptive)", run_sjf(load_data()))
    print_table(f"Round Robin (Quantum = {q})", run_round_robin(load_data(), q))