import time
import tracemalloc
import statistics

from helpers import is_solved
from helpers import count_conflicts
from backtracking import backtracking_algorithm
from genetic_algorithm import genetic_algorithm
from memetic_algorithm import memetic_algorithm

ALGORITHMS = {
    "Backtracking": backtracking_algorithm,
    "Genetic": genetic_algorithm,
    "Memetic": memetic_algorithm
}


def run_algorithm(puzzle, name):
    if name not in ALGORITHMS:
        raise ValueError("Unknown algorithm")

    algorithm = ALGORITHMS[name]

    tracemalloc.start()
    start_time = time.perf_counter()

    try:
        solution, iterations, extra = algorithm(puzzle)
    finally:
        execution_time = time.perf_counter() - start_time
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    success = solution is not None and is_solved(solution, puzzle)

    conflicts = None
    if solution is not None:
        conflicts = count_conflicts(solution)

    return {
        "algorithm": name,
        "size": len(puzzle),
        "solution": solution,
        "success": success,
        "execution_time": execution_time,
        "memory_kib": peak / 1024,
        "iterations": iterations,
        "iteration_unit": (
            "Attempts" if name == "Backtracking"
            else "Generations"
        ),
        "backtracks": extra if name == "Backtracking" else None,
        "conflicts": conflicts
    }


def compare_algorithms(puzzle):
    results = []

    for name in ALGORITHMS:
        result = run_algorithm(puzzle, name)
        results.append(result)

    return results


def run_trials(puzzle, name, runs=10):
    if runs < 1:
        raise ValueError("Runs must be at least 1")

    results = []

    for _ in range(runs):
        result = run_algorithm(puzzle, name)
        results.append(result)

    return results


def summarize_results(results):
    times = [r["execution_time"] for r in results]
    memories = [r["memory_kib"] for r in results]
    successes = sum(r["success"] for r in results)

    return {
        "runs": len(results),
        "mean_time": statistics.mean(times),
        "median_time": statistics.median(times),
        "std_dev": statistics.stdev(times) if len(times) > 1 else None,
        "best_time": min(times),
        "worst_time": max(times),
        "mean_memory": statistics.mean(memories),
        "success_rate": successes / len(results) * 100
    }