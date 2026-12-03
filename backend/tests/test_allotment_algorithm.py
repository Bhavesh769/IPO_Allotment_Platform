
from random import Random

import pytest

from time import perf_counter
from statistics import median

from app.services.allotment_service import allocate_lots


def test_undersubscribed_ipo():
    applications = [(1, 3), (2, 2)]

    result = allocate_lots(applications, 10)

    assert result == {1: 3, 2: 2}


def test_fully_subscribed_ipo():
    applications = [(1, 3), (2, 2)]

    result = allocate_lots(applications, 5)

    assert result == {1: 3, 2: 2}


def test_oversubscribed_ipo():
    applications = [(1, 3), (2, 2), (3, 2)]

    result = allocate_lots(applications, 5)

    assert sum(result.values()) == 5

    for application_id, requested in applications:
        assert 0 <= result[application_id] <= requested


def test_zero_supply():
    result = allocate_lots([(1, 3), (2, 2)], 0)

    assert result == {1: 0, 2: 0}


def test_empty_applications():
    assert allocate_lots([], 100) == {}


def test_single_applicant():
    assert allocate_lots([(1, 10)], 5) == {1: 5}


def test_negative_supply():
    with pytest.raises(ValueError):
        allocate_lots([(1, 5)], -10)


def test_zero_requested_lots():
    with pytest.raises(ValueError):
        allocate_lots([(1, 0)], 10)


def test_negative_requested_lots():
    with pytest.raises(ValueError):
        allocate_lots([(1, -5)], 10)


def test_duplicate_application_id():
    with pytest.raises(ValueError):
        allocate_lots([(1, 3), (1, 2)], 10)


def test_reproducibility():
    applications = [(1, 3), (2, 2), (3, 2)]

    result1 = allocate_lots(
        applications, 5, rng=Random(42)
    )

    result2 = allocate_lots(
        applications, 5, rng=Random(42)
    )

    assert result1 == result2


def test_round_based_fairness():
    applications = [(1, 5), (2, 5), (3, 5)]

    result = allocate_lots(applications, 4)

    assert sorted(result.values()) == [1, 1, 2]


def test_supply_less_than_applicants():
    applications = [(1, 1), (2, 1), (3, 1)]

    result = allocate_lots(applications, 2)

    assert sorted(result.values()) == [0, 1, 1]



def verify_invariants(applications, supply, result):

    requested = dict(applications)
    total_demand = sum(requested.values())

    # Every application must have a result
    assert result.keys() == requested.keys()

    # Total allocation must be correct
    assert sum(result.values()) == min(
        supply, total_demand
    )

    # Individual allocation limits
    for application_id, lots in applications:
        assert 0 <= result[application_id] <= lots

    # Round-based fairness
    unsatisfied = [
        result[app_id]
        for app_id, lots in applications
        if result[app_id] < lots
    ]

    if unsatisfied:
        assert max(result.values()) <= min(unsatisfied) + 1


@pytest.mark.parametrize("seed", range(100))
def test_randomized_allocation(seed):

    rng = Random(seed)

    number_of_applications = rng.randint(1, 500)

    applications = [
        (i, rng.randint(1, 10))
        for i in range(1, number_of_applications + 1)
    ]

    total_demand = sum(
        lots for _, lots in applications
    )

    supply = rng.randint(0, total_demand + 100)

    result = allocate_lots(
        applications, supply, rng=Random(seed)
    )

    verify_invariants(applications, supply, result)



@pytest.mark.parametrize(
    "number_of_applications",
    [1000, 10000, 100000]
)
def test_large_scale_allocation(number_of_applications):

    rng = Random(42)

    applications = [
        (i, rng.randint(1, 5))
        for i in range(1, number_of_applications + 1)
    ]

    total_demand = sum(
        lots for _, lots in applications
    )

    supply = total_demand // 2

    execution_times = []

    # Execute three times
    for seed in range(3):

        lottery_rng = Random(seed)

        start = perf_counter()

        result = allocate_lots(
            applications, supply, rng=lottery_rng
        )

        end = perf_counter()

        execution_times.append(end - start)

        verify_invariants(applications, supply, result)

    median_time = median(execution_times)

    print("\n--- Allotment Performance ---")
    print(f"Applications: {number_of_applications:,}")
    print(f"Total demand: {total_demand:,}")
    print(f"Available supply: {supply:,}")
    print(f"Allotted lots: {sum(result.values()):,}")
    print(f"Subscription: {total_demand / supply:.2f}x")
    print(f"Median execution time: {median_time:.6f}s")
    print("Allocation invariants: PASSED")
