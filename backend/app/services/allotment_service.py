
from random import Random
from secrets import SystemRandom


def allocate_lots(
    applications: list[tuple[int, int]],
    available_lots: int,
    rng: Random | None = None
) -> dict[int, int]:

    
    if available_lots < 0:
        raise ValueError("Available lots cannot be negative")

    requested = {}

    
    for application_id, lots in applications:

        if lots <= 0:
            raise ValueError("Requested lots must be positive")

        if application_id in requested:
            raise ValueError("Duplicate application ID")

        requested[application_id] = lots

    
    allocations = {
        application_id: 0
        for application_id in requested
    }

    total_demand = sum(requested.values())

    
    if total_demand <= available_lots:
        return requested.copy()

   
    if rng is None:
        rng = SystemRandom()

    remaining_lots = available_lots
    eligible = list(requested.keys())

    
    while remaining_lots > 0 and eligible:

        rng.shuffle(eligible)

        for application_id in eligible:

            if remaining_lots == 0:
                break

            allocations[application_id] += 1
            remaining_lots -= 1

        eligible = [
            application_id
            for application_id in eligible
            if allocations[application_id]
            < requested[application_id]
        ]

    return allocations
