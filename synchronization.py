import threading

ITERATIONS = 100000

# 1. Unsynchronized version using a Barrier to force lost updates deterministically
def run_unsynchronized():
    counter = 0
    barrier = threading.Barrier(2)

    def worker():
        nonlocal counter
        for _ in range(ITERATIONS):
            # Both threads read shared state
            temp = counter
            
            # Barrier forces both threads to sync right after reading the same value
            barrier.wait()
            
            # Both write back stale increment
            counter = temp + 1

    t1 = threading.Thread(target=worker, name="Aarav_Worker")
    t2 = threading.Thread(target=worker, name="Priya_Worker")

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    expected = ITERATIONS * 2
    print("--- Unsynchronized (Barrier Collision Forced) ---")
    print(f"Expected count: {expected}")
    print(f"Actual count:   {counter}")
    print(f"Result: {'FAILED (Deterministic race condition occurred)' if counter != expected else 'PASSED'}\n")

# 2. Synchronized version using Binary Semaphore
def run_synchronized():
    counter = 0
    sem = threading.Semaphore(1)

    def worker():
        nonlocal counter
        for _ in range(ITERATIONS):
            sem.acquire()
            try:
                # Barrier removed to prevent deadlock inside critical section
                temp = counter
                counter = temp + 1
            finally:
                sem.release()

    t1 = threading.Thread(target=worker, name="Aarav_Worker")
    t2 = threading.Thread(target=worker, name="Priya_Worker")

    t1.start()
    t2.start()
    t1.join()
    t2.join()

    expected = ITERATIONS * 2
    print("--- Synchronized (Binary Semaphore) ---")
    print(f"Expected count: {expected}")
    print(f"Actual count:   {counter}")
    print(f"Result: {'PASSED (Correct atomic increments)' if counter == expected else 'FAILED'}\n")

if __name__ == "__main__":
    run_unsynchronized()
    run_synchronized()