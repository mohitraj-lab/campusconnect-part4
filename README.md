# CampusConnect Part 4: CPU Scheduling, Synchronization & Deadlock Analysis

## 1. Simulator Rules & Tie-Breaking
To ensure the output is deterministic and reproducible, the following tie-breaking rules are applied:
- **Priority Convention**: Higher numeric value = higher priority (e.g., Priority 5 beats Priority 1).
- **Same Arrival Time**: Ordered by initial definition order (PID order).
- **SJF Tie-Break**: Smallest burst time comes first. If equal, resolved by earlier arrival time, then initial definition order.
- **Round Robin Quantum Preemption**: When a process is preempted at the end of its quantum $T$, any *new* processes arriving at $T$ are enqueued into the ready queue **before** the preempted process is returned to the back of the queue.

---

## 2. Priority Scheduling with Aging

### Starvation Scenario
Consider a low-priority task `P1_StudentPortalSync` (Priority **1**) submitted at $t=0$. If high-priority request handlers (`P_Aarav_Batch`, `P_Priya_Reports`, etc., with Priority **5**) continuously arrive every 3 time units, `P1_StudentPortalSync` will suffer indefinite starvation without aging, as the queue will always have Priority 5 tasks ahead of it.

### Aging Solution
To resolve starvation, an aging rule is applied: **increase a waiting task's priority by +1 for every 4 wait time units**.

| Time ($t$) | Event / Task State | `P1_StudentPortalSync` Status | Priority | Notes |
|---|---|---|---|---|
| **0** | `P1` arrives, `P_Aarav` arrives | Waiting | **1** | `P_Aarav` (Priority 5) takes CPU. |
| **3** | `P_Priya` arrives | Waiting | **1** | `P1` waiting time = 3. |
| **4** | Aging trigger | Waiting | **2** | **Waited 4 units**: Priority increments $1 \to 2$. |
| **6** | `P_Dev` arrives | Waiting | **2** | `P1` waiting time = 6. |
| **8** | Aging trigger | Waiting | **3** | **Waited 8 units**: Priority increments $2 \to 3$. |
| **9** | `P_Rohan` arrives | Waiting | **3** | `P1` waiting time = 9. |
| **12** | Aging trigger | Waiting | **4** | **Waited 12 units**: Priority increments $3 \to 4$. |
| **16** | Aging trigger / Scheduled | Running | **5** | Priority reaches 5, matching incoming tasks and resolving starvation. |

---

## 3. Synchronization Analysis

### Why Unsynchronized Increment Fails Deterministically
In `synchronization.py`, `run_unsynchronized()` forces a lost update on every iteration by placing `threading.Barrier(2)` between the read and write operations:
1. Thread 1 (`Aarav_Worker`) reads shared counter value `V`.
2. Thread 2 (`Priya_Worker`) reads shared counter value `V`.
3. Both hit `barrier.wait()` and synchronize.
4. Thread 1 writes back `V + 1`.
5. Thread 2 writes back `V + 1`.

Because both threads complete their read before either can write back, both write using the same stale read `V`, losing exactly 1 count per iteration deterministically.

### Synchronized Fix
In `run_synchronized()`, a `threading.Semaphore(1)` encloses the read-modify-write steps. The barrier is removed because keeping it inside the critical section would cause a deadlock (Thread 1 would acquire the lock and block at the barrier waiting for Thread 2, which can never reach the barrier without acquiring the lock first). Mutual exclusion guarantees atomic operations and a correct final counter every time.

---

## 4. Deadlock Analysis

### CampusConnect Backend Scenario
Consider 3 background services and 3 backend resources:
- **Processes**: 
  - `P1` (`Aarav_AuthService`)
  - `P2` (`Priya_FeePaymentEngine`)
  - `P3` (`Dev_AttendanceWorker`)
- **Resources**: 
  - `R1` (Database Connection Pool Lock)
  - `R2` (Audit Log File Lock)
  - `R3` (Redis Cache Cluster Lock)

### The 4 Necessary Conditions
1. **Mutual Exclusion**: Each lock (`R1`, `R2`, `R3`) can be held by at most one process at a time.
2. **Hold and Wait**: `P1` holds `R1` while waiting for `R2`, `P2` holds `R2` while waiting for `R3`, and `P3` holds `R3` while waiting for `R1`.
3. **No Preemption**: Locks cannot be forcibly taken away from processes; they can only be released voluntarily upon completion.
4. **Circular Wait**: A closed dependency loop exists where `P1` waits for `P2`, `P2` waits for `P3`, and `P3` waits for `P1`.

### Resource Allocation Graph (Directed Edges)
- `R1 -> P1 (allocated)`
- `P1 -> R2 (requested)`
- `R2 -> P2 (allocated)`
- `P2 -> R3 (requested)`
- `R3 -> P3 (allocated)`
- `P3 -> R1 (requested)`

### Deadlock Prevention & Resolution
- **Edge to Remove**: Removing the request edge **`P3 -> R1 (requested)`** breaks the circular wait condition and prevents the deadlock.
- **Prevention Strategy**: **Impose Resource Ordering** (enforce a strict global hierarchy for acquiring locks, e.g., must acquire `R1` before `R2` before `R3`).
- **Limitation**: Reduces runtime concurrency and forces processes to acquire locks earlier than required, leading to reduced resource utilization.