# IPO Allotment Algorithm — Technical Report

## Problem

Distribute limited IPO lots among investors fairly without exceeding available supply or individual application demand.

## Solution

Implemented a randomized round-based lottery algorithm with input validation, duplicate application ID detection and injectable randomness for reproducible testing.

## Complexity

- Time complexity: O(N + L)
- Space complexity: O(N)

N represents the number of applications and L represents the number of allocated lots.

## Benchmark Environment

- CPU: Intel Core i7-12650H
- Physical cores: 10
- Logical processors: 16
- RAM: 15.68 GiB
- OS: Windows
- Python: 3.13.5
- Pytest: 9.2.0

## Benchmark Methodology

- Synthetic applications requesting 1–5 lots each.
- Approximately 2x subscription.
- Three executions per dataset.
- Median execution time measured using perf_counter().
- Seeded randomness for reproducibility.
- Single-threaded, in-memory execution.

## Performance Results

| Applications | Demand | Supply | Allocated | Median time |
|---:|---:|---:|---:|---:|
| 1,000 | 3,004 | 1,502 | 1,502 | 1.269 ms |
| 10,000 | 30,135 | 15,067 | 15,067 | 10.185 ms |
| 100,000 | 299,926 | 149,963 | 149,963 | 196.053 ms |

## Correctness Testing

- 13 predefined correctness tests.
- 100 randomized test scenarios.
- 3 large-scale benchmark tests.
- Total: 116/116 tests passed.
- Final test suite duration: 1.02 seconds.
- Zero excess allocations across tested scenarios.

## Mutation Testing

An intentional off-by-one error was introduced by changing the stopping condition from remaining_lots == 0 to remaining_lots < 0.

Observed results:

- Scenario 1: Allocated 6 lots against a supply of 5.
- Scenario 2: Allocated 3 lots against a supply of 2.
- Both targeted tests successfully detected the defect.
- After restoring the correct implementation, all 116 tests passed.

## Reproduce Results

From the backend directory:

`python -m pytest tests/test_allotment_algorithm.py -q -s`

## Raw Evidence

- [Successful test results](evidence/allotment/test_results.txt)
- [Mutation test results](evidence/allotment/mutation_test.txt)

## Limitations

The benchmark measures the standalone Python algorithm using seeded randomness. It does not include PostgreSQL, RabbitMQ, HTTP requests or network overhead. Default SystemRandom performance has not yet been benchmarked.

The allocation policy is an educational simulation and does not represent actual IPO allotment regulations.