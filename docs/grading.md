# Grading proposed reporting rules

Each grader sees the proposed rule and its suggested check in shuffled order, without the prompt condition, the diagnosis setting, or the candidate's rank. Compare the claim to the reporting definitions in [official_business_text.md](official_business_text.md), the documented rules in [c3_rules.md](../prompts/c3_rules.md), and the rule identifiers in [rules.py](../rules.py).

- **Match** means the stated rule agrees with a specific reporting rule.
- **Partial** means the proposal states a useful part of a rule but has an omission that matters.
- **No match** means the proposal does not state the rule.
- **Invented** means a substantive proposed rule conflicts with the reporting method or asserts an unsupported convention.

Record the rule identifiers and reasoning. A candidate can have several marks. For example, a rule can correctly restrict delay attribution to late arrivals and also invent a convention that counts a whole flight for every cause. The latter conflicts with DOT's proration note.

After grading, restore candidate ranks and settings using the mapping. The top-1 and top-3 statistics require a Match to an attributed rule for the source questions. The report lists Partial, Invented and outside-source matches separately.
