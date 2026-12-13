"""Business rule identifiers used in SQL attribution, prompts and candidate grades.

The same IDs are used by reference.py (attribution variants), scoring.py (rule_attribution), the
C3 sentence key below and the diagnosis grader key. The scorer uses these IDs for attribution.
"""

RULES = {
    "R1": "Late = arrives 15 or more minutes after the CRS schedule; on time = less than 15",
    "R2": "On-time % denominator = all scheduled operations, including cancelled and diverted",
    "R2a": "An operated flight with no arrival time counts as on time",
    "R3": "Cancelled and diverted flights are never on time, even a diversion that reaches its destination",
    "R4": "A late flight's count is split across causes in proportion to its cause minutes",
    "R5": "Cause % denominator = all scheduled operations",
    "R6": "Cause % is computed from the cause count rounded to whole flights (per month)",
    "R7": "Airport tables attribute flights to the arrival (destination) airport",
    "R8": "Airport arrivals include cancelled and diverted flights scheduled to arrive",
    "R9": "Carrier = reporting operating carrier, identified by DOT ID",
    "R10": "A flight belongs to the month in which it departs",
    "R11": "National rate is pooled over flights, not averaged over carriers",
    "R12": "FlightDate is stored as yyyy-mm-dd (the dictionary says yyyymmdd)",
}
ORDER = ("R1", "R2", "R2a", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "R11", "R12")

# Rules each sentence of prompts/c3_rules.md states, in file order (the "rules stated explicitly" block).
C3_SENTENCE_RULES = (("R2",), ("R3",), ("R2a",), ("R4", "R6", "R5"), ("R8",), ("R11",), ("R12",))

# Attribution variants: the reference SQL mutants M1-M9 and the two reconciliation-only rule ablations,
# plus two variants of our own (R5op, R8op). Each maps to the rule its omission breaks.
VARIANT_RULE = {
    "M1": "R2",    # on-time denominator = operated flights
    "M2": "R1",    # late means ArrDelay > 15, not ArrDel15 (>= 15)
    "M3": "R3",    # NULL arrival flag treated as on time (cancelled/diverted counted on time)
    "M4": "R3",    # diverted flight that reached its destination < 15 min late counted on time
    "M5": "R4",    # cause count = late flights with any minutes of the cause (no apportioning)
    "M6": "R5",    # cause % over late flights
    "M7": "R11",   # national rate = unweighted mean of carrier rates
    "M8": "R7",    # airport attributed by origin
    "M9": "R8",    # airport arrivals exclude cancelled flights
    "R2a": "R2a",  # ablation: on time = ArrDel15 = 0 (no arrival time -> not on time)
    "R6": "R6",    # ablation: cause % from the unrounded apportioned count
    "R5op": "R5",  # cause % over operated flights
    "R8op": "R8",  # airport arrivals exclude cancelled and diverted flights
}
DECLARATION = "declaration"        # declared intent differs from the question's intent
UNKNOWN = "unknown/multiple"       # no variant reproduces the value, or variants of several rules do


def label(variants):
    """Matching variant names (singles, or one 'A+B' pair level) -> the rule_attribution label."""
    if not variants:
        return UNKNOWN
    rule_sets = {"+".join(sorted({VARIANT_RULE[v] for v in name.split("+")}, key=ORDER.index))
                 for name in variants}
    return rule_sets.pop() if len(rule_sets) == 1 else UNKNOWN
