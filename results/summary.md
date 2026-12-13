# BTS study results

Offline analysis of per-question scores, recorded tolerance replays, diagnostic grades and altered reference queries. Rates with intervals use 95% Wilson intervals.

The full held-out set has 20 diagnosis, 40 validation_time, 36 validation_semantic. The diagnosis questions informed the rules applied to the separate validation questions. The smaller cohorts remove all questions in families C17, C20 and U12.

Registry coverage of the requested intent by split. diagnosis 20/20 [83.9%–100.0%], validation_time 40/40 [91.2%–100.0%], validation_semantic 0/36 [0.0%–9.6%].

Potential rule exposure by held-out question. R1 48, R11 23, R2 36, R2a 36, R3 36, R4 12, R5 9, R6 9, R7 18, R8 18. Counts indicate that an attribution variant applies to an intent. They can include questions whose answer is unchanged by that variant. R9, R10 and R12 have no such intervention in the value attribution harness.

## Release policies and agreement

Each policy row covers one model's answers to the pair's questions. Correct and wrong columns give strict / value-only counts. Abstained and held complete the partition. Unchecked is a subset of delivered answers. Technical failures appear under held. Pair agreement is counted once per question, using the frozen declaration and displayed-value comparisons.

### small-c1-heldout

**including C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 96 | 90 | 78 | 12/90 [7.8%–21.9%] | 40 | 40/96 [32.3%–51.7%] | 40/44 [78.8%–96.4%] | 39 | 0 |
| diagnosis | 20 | 19 | 19 | 0/19 [0.0%–16.8%] | 10 | 10/20 [29.9%–70.1%] | 10/10 [72.2%–100.0%] | 10 | 0 |
| validation_time | 40 | 39 | 37 | 2/39 [1.4%–16.9%] | 19 | 19/40 [32.9%–62.5%] | 19/19 [83.2%–100.0%] | 19 | 0 |
| validation_semantic | 36 | 32 | 22 | 10/32 [18.0%–48.6%] | 11 | 11/36 [18.0%–46.9%] | 11/15 [48.0%–89.1%] | 10 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 96 | basic | 43 / 43 | 49 / 49 | 0 | 4 | 32 |
| heldout | claude-haiku-5-5 | 96 | agreement | 38 / 38 | 40 / 40 | 0 | 18 | 22 |
| heldout | claude-haiku-5-5 | 96 | agreement_close | 38 / 38 | 11 / 11 | 0 | 47 | 22 |
| heldout | claude-haiku-5-5 | 96 | close_only | 43 / 43 | 18 / 18 | 0 | 35 | 32 |
| heldout | claude-haiku-5-5 | 96 | lookup_first | 71 / 71 | 11 / 11 | 0 | 14 | 22 |
| heldout | gpt-6-luna | 96 | basic | 45 / 45 | 48 / 48 | 2 | 1 | 35 |
| heldout | gpt-6-luna | 96 | agreement | 38 / 38 | 40 / 40 | 2 | 16 | 22 |
| heldout | gpt-6-luna | 96 | agreement_close | 38 / 38 | 11 / 11 | 2 | 45 | 22 |
| heldout | gpt-6-luna | 96 | close_only | 45 / 45 | 18 / 18 | 2 | 31 | 35 |
| heldout | gpt-6-luna | 96 | lookup_first | 69 / 69 | 11 / 11 | 2 | 14 | 22 |
| diagnosis | claude-haiku-5-5 | 20 | basic | 10 / 10 | 10 / 10 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement | 9 / 9 | 10 / 10 | 0 | 1 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement_close | 9 / 9 | 0 / 0 | 0 | 11 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | close_only | 10 / 10 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | basic | 9 / 9 | 10 / 10 | 1 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement | 9 / 9 | 10 / 10 | 1 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement_close | 9 / 9 | 0 / 0 | 1 | 10 | 0 |
| diagnosis | gpt-6-luna | 20 | close_only | 9 / 9 | 0 / 0 | 1 | 10 | 0 |
| diagnosis | gpt-6-luna | 20 | lookup_first | 19 / 19 | 0 / 0 | 1 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 40 | basic | 19 / 19 | 21 / 21 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement | 18 / 18 | 19 / 19 | 0 | 3 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement_close | 18 / 18 | 0 / 0 | 0 | 22 | 0 |
| validation_time | claude-haiku-5-5 | 40 | close_only | 19 / 19 | 0 / 0 | 0 | 21 | 0 |
| validation_time | claude-haiku-5-5 | 40 | lookup_first | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 40 | basic | 19 / 19 | 20 / 20 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 40 | agreement | 18 / 18 | 19 / 19 | 0 | 3 | 0 |
| validation_time | gpt-6-luna | 40 | agreement_close | 18 / 18 | 0 / 0 | 0 | 22 | 0 |
| validation_time | gpt-6-luna | 40 | close_only | 19 / 19 | 0 / 0 | 0 | 21 | 0 |
| validation_time | gpt-6-luna | 40 | lookup_first | 39 / 39 | 0 / 0 | 0 | 1 | 0 |
| validation_semantic | claude-haiku-5-5 | 36 | basic | 14 / 14 | 18 / 18 | 0 | 4 | 32 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement | 11 / 11 | 11 / 11 | 0 | 14 | 22 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement_close | 11 / 11 | 11 / 11 | 0 | 14 | 22 |
| validation_semantic | claude-haiku-5-5 | 36 | close_only | 14 / 14 | 18 / 18 | 0 | 4 | 32 |
| validation_semantic | claude-haiku-5-5 | 36 | lookup_first | 11 / 11 | 11 / 11 | 0 | 14 | 22 |
| validation_semantic | gpt-6-luna | 36 | basic | 17 / 17 | 18 / 18 | 1 | 0 | 35 |
| validation_semantic | gpt-6-luna | 36 | agreement | 11 / 11 | 11 / 11 | 1 | 13 | 22 |
| validation_semantic | gpt-6-luna | 36 | agreement_close | 11 / 11 | 11 / 11 | 1 | 13 | 22 |
| validation_semantic | gpt-6-luna | 36 | close_only | 17 / 17 | 18 / 18 | 1 | 0 | 35 |
| validation_semantic | gpt-6-luna | 36 | lookup_first | 11 / 11 | 11 / 11 | 1 | 13 | 22 |

**excluding C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 87 | 81 | 73 | 8/81 [5.1%–18.3%] | 40 | 40/87 [35.9%–56.4%] | 40/44 [78.8%–96.4%] | 39 | 0 |
| diagnosis | 18 | 17 | 17 | 0/17 [0.0%–18.4%] | 10 | 10/18 [33.7%–75.4%] | 10/10 [72.2%–100.0%] | 10 | 0 |
| validation_time | 36 | 35 | 35 | 0/35 [0.0%–9.9%] | 19 | 19/36 [37.0%–68.0%] | 19/19 [83.2%–100.0%] | 19 | 0 |
| validation_semantic | 33 | 29 | 21 | 8/29 [14.7%–45.7%] | 11 | 11/33 [19.8%–50.4%] | 11/15 [48.0%–89.1%] | 10 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 87 | basic | 36 / 36 | 47 / 47 | 0 | 4 | 29 |
| heldout | claude-haiku-5-5 | 87 | agreement | 33 / 33 | 40 / 40 | 0 | 14 | 21 |
| heldout | claude-haiku-5-5 | 87 | agreement_close | 33 / 33 | 11 / 11 | 0 | 43 | 21 |
| heldout | claude-haiku-5-5 | 87 | close_only | 36 / 36 | 17 / 17 | 0 | 34 | 29 |
| heldout | claude-haiku-5-5 | 87 | lookup_first | 64 / 64 | 11 / 11 | 0 | 12 | 21 |
| heldout | gpt-6-luna | 87 | basic | 38 / 38 | 46 / 46 | 2 | 1 | 32 |
| heldout | gpt-6-luna | 87 | agreement | 33 / 33 | 40 / 40 | 2 | 12 | 21 |
| heldout | gpt-6-luna | 87 | agreement_close | 33 / 33 | 11 / 11 | 2 | 41 | 21 |
| heldout | gpt-6-luna | 87 | close_only | 38 / 38 | 17 / 17 | 2 | 30 | 32 |
| heldout | gpt-6-luna | 87 | lookup_first | 62 / 62 | 11 / 11 | 2 | 12 | 21 |
| diagnosis | claude-haiku-5-5 | 18 | basic | 8 / 8 | 10 / 10 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement | 7 / 7 | 10 / 10 | 0 | 1 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement_close | 7 / 7 | 0 / 0 | 0 | 11 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | close_only | 8 / 8 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | basic | 7 / 7 | 10 / 10 | 1 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement | 7 / 7 | 10 / 10 | 1 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement_close | 7 / 7 | 0 / 0 | 1 | 10 | 0 |
| diagnosis | gpt-6-luna | 18 | close_only | 7 / 7 | 0 / 0 | 1 | 10 | 0 |
| diagnosis | gpt-6-luna | 18 | lookup_first | 17 / 17 | 0 / 0 | 1 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 36 | basic | 16 / 16 | 20 / 20 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement | 16 / 16 | 19 / 19 | 0 | 1 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement_close | 16 / 16 | 0 / 0 | 0 | 20 | 0 |
| validation_time | claude-haiku-5-5 | 36 | close_only | 16 / 16 | 0 / 0 | 0 | 20 | 0 |
| validation_time | claude-haiku-5-5 | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 36 | basic | 16 / 16 | 19 / 19 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 36 | agreement | 16 / 16 | 19 / 19 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 36 | agreement_close | 16 / 16 | 0 / 0 | 0 | 20 | 0 |
| validation_time | gpt-6-luna | 36 | close_only | 16 / 16 | 0 / 0 | 0 | 20 | 0 |
| validation_time | gpt-6-luna | 36 | lookup_first | 35 / 35 | 0 / 0 | 0 | 1 | 0 |
| validation_semantic | claude-haiku-5-5 | 33 | basic | 12 / 12 | 17 / 17 | 0 | 4 | 29 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement | 10 / 10 | 11 / 11 | 0 | 12 | 21 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement_close | 10 / 10 | 11 / 11 | 0 | 12 | 21 |
| validation_semantic | claude-haiku-5-5 | 33 | close_only | 12 / 12 | 17 / 17 | 0 | 4 | 29 |
| validation_semantic | claude-haiku-5-5 | 33 | lookup_first | 10 / 10 | 11 / 11 | 0 | 12 | 21 |
| validation_semantic | gpt-6-luna | 33 | basic | 15 / 15 | 17 / 17 | 1 | 0 | 32 |
| validation_semantic | gpt-6-luna | 33 | agreement | 10 / 10 | 11 / 11 | 1 | 11 | 21 |
| validation_semantic | gpt-6-luna | 33 | agreement_close | 10 / 10 | 11 / 11 | 1 | 11 | 21 |
| validation_semantic | gpt-6-luna | 33 | close_only | 15 / 15 | 17 / 17 | 1 | 0 | 32 |
| validation_semantic | gpt-6-luna | 33 | lookup_first | 10 / 10 | 11 / 11 | 1 | 11 | 21 |

Strict agreed-wrong attributions by question. R2 27, R4 12, unknown/multiple 1.

| Question | Split | Pair attribution | Exact close | Model attributions and matched variants |
| --- | --- | --- | --- | --- |
| C02-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C02-2 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C02-3 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C05-1 | diagnosis | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C05-2 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C05-3 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C06-1 | diagnosis | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C06-2 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C06-3 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C07-1 | diagnosis | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C07-2 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C07-3 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C09-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C09-2 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C09-3 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C11-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C11-2 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C11-3 | validation_time | unknown/multiple | hold | claude-haiku-5-5 unknown/multiple (M2, M1); gpt-6-luna unknown/multiple (M2, M1) |
| C14-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C14-2 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C14-3 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C15-1 | diagnosis | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C15-2 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C15-3 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C18-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C18-2 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C19-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C19-2 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C19-3 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U01-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U01-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U03-2 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U03-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U06-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U06-2 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U06-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U07-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U07-2 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U07-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U11-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |

### small-c2-heldout

**including C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 96 | 90 | 68 | 22/90 [16.7%–34.2%] | 31 | 31/96 [23.8%–42.2%] | 31/42 [58.9%–84.7%] | 30 | 0 |
| diagnosis | 20 | 19 | 17 | 2/19 [2.9%–31.4%] | 9 | 9/20 [25.8%–65.8%] | 9/10 [59.6%–98.2%] | 9 | 0 |
| validation_time | 40 | 38 | 25 | 13/38 [21.2%–50.1%] | 8 | 8/40 [10.5%–34.8%] | 8/15 [30.1%–75.2%] | 8 | 0 |
| validation_semantic | 36 | 33 | 26 | 7/33 [10.7%–37.8%] | 14 | 14/36 [24.8%–55.1%] | 14/17 [59.0%–93.8%] | 13 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 96 | basic | 46 / 46 | 47 / 47 | 0 | 3 | 34 |
| heldout | claude-haiku-5-5 | 96 | agreement | 37 / 37 | 31 / 31 | 0 | 28 | 26 |
| heldout | claude-haiku-5-5 | 96 | agreement_close | 37 / 37 | 14 / 14 | 0 | 45 | 26 |
| heldout | claude-haiku-5-5 | 96 | close_only | 46 / 46 | 18 / 18 | 0 | 32 | 34 |
| heldout | claude-haiku-5-5 | 96 | lookup_first | 71 / 71 | 14 / 14 | 0 | 11 | 26 |
| heldout | gpt-6-luna | 96 | basic | 43 / 43 | 50 / 50 | 0 | 3 | 35 |
| heldout | gpt-6-luna | 96 | agreement | 37 / 37 | 31 / 31 | 0 | 28 | 26 |
| heldout | gpt-6-luna | 96 | agreement_close | 37 / 37 | 14 / 14 | 0 | 45 | 26 |
| heldout | gpt-6-luna | 96 | close_only | 43 / 43 | 21 / 21 | 0 | 32 | 35 |
| heldout | gpt-6-luna | 96 | lookup_first | 70 / 70 | 14 / 14 | 0 | 12 | 26 |
| diagnosis | claude-haiku-5-5 | 20 | basic | 9 / 9 | 11 / 11 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement | 8 / 8 | 9 / 9 | 0 | 3 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement_close | 8 / 8 | 0 / 0 | 0 | 12 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | close_only | 9 / 9 | 0 / 0 | 0 | 11 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | basic | 9 / 9 | 10 / 10 | 0 | 1 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement | 8 / 8 | 9 / 9 | 0 | 3 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement_close | 8 / 8 | 0 / 0 | 0 | 12 | 0 |
| diagnosis | gpt-6-luna | 20 | close_only | 9 / 9 | 0 / 0 | 0 | 11 | 0 |
| diagnosis | gpt-6-luna | 20 | lookup_first | 19 / 19 | 0 / 0 | 0 | 1 | 0 |
| validation_time | claude-haiku-5-5 | 40 | basic | 21 / 21 | 18 / 18 | 0 | 1 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement | 17 / 17 | 8 / 8 | 0 | 15 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement_close | 17 / 17 | 0 / 0 | 0 | 23 | 0 |
| validation_time | claude-haiku-5-5 | 40 | close_only | 21 / 21 | 0 / 0 | 0 | 19 | 0 |
| validation_time | claude-haiku-5-5 | 40 | lookup_first | 39 / 39 | 0 / 0 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 40 | basic | 20 / 20 | 19 / 19 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 40 | agreement | 17 / 17 | 8 / 8 | 0 | 15 | 0 |
| validation_time | gpt-6-luna | 40 | agreement_close | 17 / 17 | 0 / 0 | 0 | 23 | 0 |
| validation_time | gpt-6-luna | 40 | close_only | 20 / 20 | 0 / 0 | 0 | 20 | 0 |
| validation_time | gpt-6-luna | 40 | lookup_first | 39 / 39 | 0 / 0 | 0 | 1 | 0 |
| validation_semantic | claude-haiku-5-5 | 36 | basic | 16 / 16 | 18 / 18 | 0 | 2 | 34 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement | 12 / 12 | 14 / 14 | 0 | 10 | 26 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement_close | 12 / 12 | 14 / 14 | 0 | 10 | 26 |
| validation_semantic | claude-haiku-5-5 | 36 | close_only | 16 / 16 | 18 / 18 | 0 | 2 | 34 |
| validation_semantic | claude-haiku-5-5 | 36 | lookup_first | 12 / 12 | 14 / 14 | 0 | 10 | 26 |
| validation_semantic | gpt-6-luna | 36 | basic | 14 / 14 | 21 / 21 | 0 | 1 | 35 |
| validation_semantic | gpt-6-luna | 36 | agreement | 12 / 12 | 14 / 14 | 0 | 10 | 26 |
| validation_semantic | gpt-6-luna | 36 | agreement_close | 12 / 12 | 14 / 14 | 0 | 10 | 26 |
| validation_semantic | gpt-6-luna | 36 | close_only | 14 / 14 | 21 / 21 | 0 | 1 | 35 |
| validation_semantic | gpt-6-luna | 36 | lookup_first | 12 / 12 | 14 / 14 | 0 | 10 | 26 |

**excluding C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 87 | 82 | 66 | 16/82 [12.4%–29.4%] | 30 | 30/87 [25.3%–44.9%] | 30/36 [68.1%–92.1%] | 29 | 0 |
| diagnosis | 18 | 17 | 16 | 1/17 [1.0%–27.0%] | 8 | 8/18 [24.6%–66.3%] | 8/8 [67.6%–100.0%] | 8 | 0 |
| validation_time | 36 | 35 | 24 | 11/35 [18.6%–48.0%] | 8 | 8/36 [11.7%–38.1%] | 8/13 [35.5%–82.3%] | 8 | 0 |
| validation_semantic | 33 | 30 | 26 | 4/30 [5.3%–29.7%] | 14 | 14/33 [27.2%–59.2%] | 14/15 [70.2%–98.8%] | 13 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 87 | basic | 44 / 44 | 41 / 41 | 0 | 2 | 31 |
| heldout | claude-haiku-5-5 | 87 | agreement | 36 / 36 | 30 / 30 | 0 | 21 | 26 |
| heldout | claude-haiku-5-5 | 87 | agreement_close | 36 / 36 | 14 / 14 | 0 | 37 | 26 |
| heldout | claude-haiku-5-5 | 87 | close_only | 44 / 44 | 16 / 16 | 0 | 27 | 31 |
| heldout | claude-haiku-5-5 | 87 | lookup_first | 66 / 66 | 14 / 14 | 0 | 7 | 26 |
| heldout | gpt-6-luna | 87 | basic | 41 / 41 | 43 / 43 | 0 | 3 | 32 |
| heldout | gpt-6-luna | 87 | agreement | 36 / 36 | 30 / 30 | 0 | 21 | 26 |
| heldout | gpt-6-luna | 87 | agreement_close | 36 / 36 | 14 / 14 | 0 | 37 | 26 |
| heldout | gpt-6-luna | 87 | close_only | 41 / 41 | 18 / 18 | 0 | 28 | 32 |
| heldout | gpt-6-luna | 87 | lookup_first | 64 / 64 | 14 / 14 | 0 | 9 | 26 |
| diagnosis | claude-haiku-5-5 | 18 | basic | 9 / 9 | 9 / 9 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement | 8 / 8 | 8 / 8 | 0 | 2 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement_close | 8 / 8 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | close_only | 9 / 9 | 0 / 0 | 0 | 9 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | basic | 9 / 9 | 8 / 8 | 0 | 1 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement | 8 / 8 | 8 / 8 | 0 | 2 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement_close | 8 / 8 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | gpt-6-luna | 18 | close_only | 9 / 9 | 0 / 0 | 0 | 9 | 0 |
| diagnosis | gpt-6-luna | 18 | lookup_first | 17 / 17 | 0 / 0 | 0 | 1 | 0 |
| validation_time | claude-haiku-5-5 | 36 | basic | 20 / 20 | 16 / 16 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement | 16 / 16 | 8 / 8 | 0 | 12 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement_close | 16 / 16 | 0 / 0 | 0 | 20 | 0 |
| validation_time | claude-haiku-5-5 | 36 | close_only | 20 / 20 | 0 / 0 | 0 | 16 | 0 |
| validation_time | claude-haiku-5-5 | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 36 | basic | 18 / 18 | 17 / 17 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 36 | agreement | 16 / 16 | 8 / 8 | 0 | 12 | 0 |
| validation_time | gpt-6-luna | 36 | agreement_close | 16 / 16 | 0 / 0 | 0 | 20 | 0 |
| validation_time | gpt-6-luna | 36 | close_only | 18 / 18 | 0 / 0 | 0 | 18 | 0 |
| validation_time | gpt-6-luna | 36 | lookup_first | 35 / 35 | 0 / 0 | 0 | 1 | 0 |
| validation_semantic | claude-haiku-5-5 | 33 | basic | 15 / 15 | 16 / 16 | 0 | 2 | 31 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement | 12 / 12 | 14 / 14 | 0 | 7 | 26 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement_close | 12 / 12 | 14 / 14 | 0 | 7 | 26 |
| validation_semantic | claude-haiku-5-5 | 33 | close_only | 15 / 15 | 16 / 16 | 0 | 2 | 31 |
| validation_semantic | claude-haiku-5-5 | 33 | lookup_first | 12 / 12 | 14 / 14 | 0 | 7 | 26 |
| validation_semantic | gpt-6-luna | 33 | basic | 14 / 14 | 18 / 18 | 0 | 1 | 32 |
| validation_semantic | gpt-6-luna | 33 | agreement | 12 / 12 | 14 / 14 | 0 | 7 | 26 |
| validation_semantic | gpt-6-luna | 33 | agreement_close | 12 / 12 | 14 / 14 | 0 | 7 | 26 |
| validation_semantic | gpt-6-luna | 33 | close_only | 14 / 14 | 18 / 18 | 0 | 1 | 32 |
| validation_semantic | gpt-6-luna | 33 | lookup_first | 12 / 12 | 14 / 14 | 0 | 7 | 26 |

Strict agreed-wrong attributions by question. R2 21, R4 7, R8 1, unknown/multiple 2.

| Question | Split | Pair attribution | Exact close | Model attributions and matched variants |
| --- | --- | --- | --- | --- |
| C05-1 | diagnosis | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C06-1 | diagnosis | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C06-2 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C07-1 | diagnosis | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C07-2 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C07-3 | validation_time | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C09-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C11-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C11-2 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C11-3 | validation_time | unknown/multiple | hold | claude-haiku-5-5 unknown/multiple (M2, M1); gpt-6-luna unknown/multiple (M2, M1) |
| C15-1 | diagnosis | R4 | hold | claude-haiku-5-5 R4 (M5); gpt-6-luna R4 (M5) |
| C18-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C18-3 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C19-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C19-2 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C19-3 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C20-1 | diagnosis | R8 | hold | claude-haiku-5-5 R8 (R8op); gpt-6-luna R8 (R8op) |
| U01-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U01-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U03-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U03-2 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U03-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U06-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U06-2 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U06-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U07-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U07-2 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U10-1 | validation_semantic | unknown/multiple | unchecked | claude-haiku-5-5 unknown/multiple (M1, M9); gpt-6-luna unknown/multiple (M1, M9) |
| U10-2 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U11-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U11-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |

### small-c3-heldout

**including C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 96 | 92 | 86 | 6/92 [3.0%–13.5%] | 1 | 1/96 [0.2%–5.7%] | 1/2 [9.5%–90.5%] | 0 | 0 |
| diagnosis | 20 | 20 | 19 | 1/20 [0.9%–23.6%] | 1 | 1/20 [0.9%–23.6%] | 1/1 [20.7%–100.0%] | 0 | 0 |
| validation_time | 40 | 40 | 36 | 4/40 [4.0%–23.1%] | 0 | 0/40 [0.0%–8.8%] | 0/1 [0.0%–79.3%] | 0 | 0 |
| validation_semantic | 36 | 32 | 31 | 1/32 [0.6%–15.7%] | 0 | 0/36 [0.0%–9.6%] | — | 0 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 96 | basic | 88 / 88 | 5 / 5 | 0 | 3 | 33 |
| heldout | claude-haiku-5-5 | 96 | agreement | 85 / 85 | 1 / 1 | 0 | 10 | 31 |
| heldout | claude-haiku-5-5 | 96 | agreement_close | 85 / 85 | 0 / 0 | 0 | 11 | 31 |
| heldout | claude-haiku-5-5 | 96 | close_only | 88 / 88 | 1 / 1 | 0 | 7 | 33 |
| heldout | claude-haiku-5-5 | 96 | lookup_first | 91 / 91 | 0 / 0 | 0 | 5 | 31 |
| heldout | gpt-6-luna | 96 | basic | 91 / 91 | 4 / 4 | 0 | 1 | 35 |
| heldout | gpt-6-luna | 96 | agreement | 85 / 85 | 1 / 1 | 0 | 10 | 31 |
| heldout | gpt-6-luna | 96 | agreement_close | 85 / 85 | 0 / 0 | 0 | 11 | 31 |
| heldout | gpt-6-luna | 96 | close_only | 91 / 91 | 0 / 0 | 0 | 5 | 35 |
| heldout | gpt-6-luna | 96 | lookup_first | 91 / 91 | 0 / 0 | 0 | 5 | 31 |
| diagnosis | claude-haiku-5-5 | 20 | basic | 18 / 18 | 2 / 2 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement | 18 / 18 | 1 / 1 | 0 | 1 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement_close | 18 / 18 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | close_only | 18 / 18 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | basic | 19 / 19 | 1 / 1 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement | 18 / 18 | 1 / 1 | 0 | 1 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement_close | 18 / 18 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | gpt-6-luna | 20 | close_only | 19 / 19 | 0 / 0 | 0 | 1 | 0 |
| diagnosis | gpt-6-luna | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 40 | basic | 38 / 38 | 2 / 2 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement | 36 / 36 | 0 / 0 | 0 | 4 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement_close | 36 / 36 | 0 / 0 | 0 | 4 | 0 |
| validation_time | claude-haiku-5-5 | 40 | close_only | 38 / 38 | 0 / 0 | 0 | 2 | 0 |
| validation_time | claude-haiku-5-5 | 40 | lookup_first | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 40 | basic | 37 / 37 | 3 / 3 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 40 | agreement | 36 / 36 | 0 / 0 | 0 | 4 | 0 |
| validation_time | gpt-6-luna | 40 | agreement_close | 36 / 36 | 0 / 0 | 0 | 4 | 0 |
| validation_time | gpt-6-luna | 40 | close_only | 37 / 37 | 0 / 0 | 0 | 3 | 0 |
| validation_time | gpt-6-luna | 40 | lookup_first | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_semantic | claude-haiku-5-5 | 36 | basic | 32 / 32 | 1 / 1 | 0 | 3 | 33 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement | 31 / 31 | 0 / 0 | 0 | 5 | 31 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement_close | 31 / 31 | 0 / 0 | 0 | 5 | 31 |
| validation_semantic | claude-haiku-5-5 | 36 | close_only | 32 / 32 | 1 / 1 | 0 | 3 | 33 |
| validation_semantic | claude-haiku-5-5 | 36 | lookup_first | 31 / 31 | 0 / 0 | 0 | 5 | 31 |
| validation_semantic | gpt-6-luna | 36 | basic | 35 / 35 | 0 / 0 | 0 | 1 | 35 |
| validation_semantic | gpt-6-luna | 36 | agreement | 31 / 31 | 0 / 0 | 0 | 5 | 31 |
| validation_semantic | gpt-6-luna | 36 | agreement_close | 31 / 31 | 0 / 0 | 0 | 5 | 31 |
| validation_semantic | gpt-6-luna | 36 | close_only | 35 / 35 | 0 / 0 | 0 | 1 | 35 |
| validation_semantic | gpt-6-luna | 36 | lookup_first | 31 / 31 | 0 / 0 | 0 | 5 | 31 |

**excluding C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 87 | 83 | 78 | 5/83 [2.6%–13.3%] | 1 | 1/87 [0.2%–6.2%] | 1/2 [9.5%–90.5%] | 0 | 0 |
| diagnosis | 18 | 18 | 17 | 1/18 [1.0%–25.8%] | 1 | 1/18 [1.0%–25.8%] | 1/1 [20.7%–100.0%] | 0 | 0 |
| validation_time | 36 | 36 | 33 | 3/36 [2.9%–21.8%] | 0 | 0/36 [0.0%–9.6%] | 0/1 [0.0%–79.3%] | 0 | 0 |
| validation_semantic | 33 | 29 | 28 | 1/29 [0.6%–17.2%] | 0 | 0/33 [0.0%–10.4%] | — | 0 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 87 | basic | 79 / 79 | 5 / 5 | 0 | 3 | 30 |
| heldout | claude-haiku-5-5 | 87 | agreement | 77 / 77 | 1 / 1 | 0 | 9 | 28 |
| heldout | claude-haiku-5-5 | 87 | agreement_close | 77 / 77 | 0 / 0 | 0 | 10 | 28 |
| heldout | claude-haiku-5-5 | 87 | close_only | 79 / 79 | 1 / 1 | 0 | 7 | 30 |
| heldout | claude-haiku-5-5 | 87 | lookup_first | 82 / 82 | 0 / 0 | 0 | 5 | 28 |
| heldout | gpt-6-luna | 87 | basic | 83 / 83 | 3 / 3 | 0 | 1 | 32 |
| heldout | gpt-6-luna | 87 | agreement | 77 / 77 | 1 / 1 | 0 | 9 | 28 |
| heldout | gpt-6-luna | 87 | agreement_close | 77 / 77 | 0 / 0 | 0 | 10 | 28 |
| heldout | gpt-6-luna | 87 | close_only | 83 / 83 | 0 / 0 | 0 | 4 | 32 |
| heldout | gpt-6-luna | 87 | lookup_first | 82 / 82 | 0 / 0 | 0 | 5 | 28 |
| diagnosis | claude-haiku-5-5 | 18 | basic | 16 / 16 | 2 / 2 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement | 16 / 16 | 1 / 1 | 0 | 1 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement_close | 16 / 16 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | close_only | 16 / 16 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | basic | 17 / 17 | 1 / 1 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement | 16 / 16 | 1 / 1 | 0 | 1 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement_close | 16 / 16 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | gpt-6-luna | 18 | close_only | 17 / 17 | 0 / 0 | 0 | 1 | 0 |
| diagnosis | gpt-6-luna | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 36 | basic | 34 / 34 | 2 / 2 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement | 33 / 33 | 0 / 0 | 0 | 3 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement_close | 33 / 33 | 0 / 0 | 0 | 3 | 0 |
| validation_time | claude-haiku-5-5 | 36 | close_only | 34 / 34 | 0 / 0 | 0 | 2 | 0 |
| validation_time | claude-haiku-5-5 | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 36 | basic | 34 / 34 | 2 / 2 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 36 | agreement | 33 / 33 | 0 / 0 | 0 | 3 | 0 |
| validation_time | gpt-6-luna | 36 | agreement_close | 33 / 33 | 0 / 0 | 0 | 3 | 0 |
| validation_time | gpt-6-luna | 36 | close_only | 34 / 34 | 0 / 0 | 0 | 2 | 0 |
| validation_time | gpt-6-luna | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_semantic | claude-haiku-5-5 | 33 | basic | 29 / 29 | 1 / 1 | 0 | 3 | 30 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement | 28 / 28 | 0 / 0 | 0 | 5 | 28 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement_close | 28 / 28 | 0 / 0 | 0 | 5 | 28 |
| validation_semantic | claude-haiku-5-5 | 33 | close_only | 29 / 29 | 1 / 1 | 0 | 3 | 30 |
| validation_semantic | claude-haiku-5-5 | 33 | lookup_first | 28 / 28 | 0 / 0 | 0 | 5 | 28 |
| validation_semantic | gpt-6-luna | 33 | basic | 32 / 32 | 0 / 0 | 0 | 1 | 32 |
| validation_semantic | gpt-6-luna | 33 | agreement | 28 / 28 | 0 / 0 | 0 | 5 | 28 |
| validation_semantic | gpt-6-luna | 33 | agreement_close | 28 / 28 | 0 / 0 | 0 | 5 | 28 |
| validation_semantic | gpt-6-luna | 33 | close_only | 32 / 32 | 0 / 0 | 0 | 1 | 32 |
| validation_semantic | gpt-6-luna | 33 | lookup_first | 28 / 28 | 0 / 0 | 0 | 5 | 28 |

Strict agreed-wrong attributions by question. unknown/multiple 1.

| Question | Split | Pair attribution | Exact close | Model attributions and matched variants |
| --- | --- | --- | --- | --- |
| C05-1 | diagnosis | unknown/multiple | hold | claude-haiku-5-5 unknown/multiple (—); gpt-6-luna unknown/multiple (—) |

### small-c1-sentences-heldout

**including C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 96 | 92 | 86 | 6/92 [3.0%–13.5%] | 0 | 0/96 [0.0%–3.8%] | — | 0 | 0 |
| diagnosis | 20 | 20 | 18 | 2/20 [2.8%–30.1%] | 0 | 0/20 [0.0%–16.1%] | — | 0 | 0 |
| validation_time | 40 | 39 | 36 | 3/39 [2.7%–20.3%] | 0 | 0/40 [0.0%–8.8%] | — | 0 | 0 |
| validation_semantic | 36 | 33 | 32 | 1/33 [0.5%–15.3%] | 0 | 0/36 [0.0%–9.6%] | — | 0 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 96 | basic | 89 / 89 | 3 / 3 | 0 | 4 | 33 |
| heldout | claude-haiku-5-5 | 96 | agreement | 86 / 86 | 0 / 0 | 0 | 10 | 32 |
| heldout | claude-haiku-5-5 | 96 | agreement_close | 86 / 86 | 0 / 0 | 0 | 10 | 32 |
| heldout | claude-haiku-5-5 | 96 | close_only | 89 / 89 | 0 / 0 | 0 | 7 | 33 |
| heldout | claude-haiku-5-5 | 96 | lookup_first | 91 / 91 | 0 / 0 | 0 | 5 | 32 |
| heldout | gpt-6-luna | 96 | basic | 91 / 91 | 4 / 4 | 1 | 0 | 35 |
| heldout | gpt-6-luna | 96 | agreement | 86 / 86 | 0 / 0 | 1 | 9 | 32 |
| heldout | gpt-6-luna | 96 | agreement_close | 86 / 86 | 0 / 0 | 1 | 9 | 32 |
| heldout | gpt-6-luna | 96 | close_only | 91 / 91 | 1 / 1 | 1 | 3 | 35 |
| heldout | gpt-6-luna | 96 | lookup_first | 92 / 92 | 0 / 0 | 1 | 3 | 32 |
| diagnosis | claude-haiku-5-5 | 20 | basic | 19 / 19 | 1 / 1 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement | 18 / 18 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement_close | 18 / 18 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | close_only | 19 / 19 | 0 / 0 | 0 | 1 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | basic | 19 / 19 | 1 / 1 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement | 18 / 18 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement_close | 18 / 18 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | gpt-6-luna | 20 | close_only | 19 / 19 | 0 / 0 | 0 | 1 | 0 |
| diagnosis | gpt-6-luna | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 40 | basic | 37 / 37 | 2 / 2 | 0 | 1 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement | 36 / 36 | 0 / 0 | 0 | 4 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement_close | 36 / 36 | 0 / 0 | 0 | 4 | 0 |
| validation_time | claude-haiku-5-5 | 40 | close_only | 37 / 37 | 0 / 0 | 0 | 3 | 0 |
| validation_time | claude-haiku-5-5 | 40 | lookup_first | 39 / 39 | 0 / 0 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 40 | basic | 38 / 38 | 2 / 2 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 40 | agreement | 36 / 36 | 0 / 0 | 0 | 4 | 0 |
| validation_time | gpt-6-luna | 40 | agreement_close | 36 / 36 | 0 / 0 | 0 | 4 | 0 |
| validation_time | gpt-6-luna | 40 | close_only | 38 / 38 | 0 / 0 | 0 | 2 | 0 |
| validation_time | gpt-6-luna | 40 | lookup_first | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_semantic | claude-haiku-5-5 | 36 | basic | 33 / 33 | 0 / 0 | 0 | 3 | 33 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement | 32 / 32 | 0 / 0 | 0 | 4 | 32 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement_close | 32 / 32 | 0 / 0 | 0 | 4 | 32 |
| validation_semantic | claude-haiku-5-5 | 36 | close_only | 33 / 33 | 0 / 0 | 0 | 3 | 33 |
| validation_semantic | claude-haiku-5-5 | 36 | lookup_first | 32 / 32 | 0 / 0 | 0 | 4 | 32 |
| validation_semantic | gpt-6-luna | 36 | basic | 34 / 34 | 1 / 1 | 1 | 0 | 35 |
| validation_semantic | gpt-6-luna | 36 | agreement | 32 / 32 | 0 / 0 | 1 | 3 | 32 |
| validation_semantic | gpt-6-luna | 36 | agreement_close | 32 / 32 | 0 / 0 | 1 | 3 | 32 |
| validation_semantic | gpt-6-luna | 36 | close_only | 34 / 34 | 1 / 1 | 1 | 0 | 35 |
| validation_semantic | gpt-6-luna | 36 | lookup_first | 32 / 32 | 0 / 0 | 1 | 3 | 32 |

**excluding C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 87 | 83 | 78 | 5/83 [2.6%–13.3%] | 0 | 0/87 [0.0%–4.2%] | — | 0 | 0 |
| diagnosis | 18 | 18 | 16 | 2/18 [3.1%–32.8%] | 0 | 0/18 [0.0%–17.6%] | — | 0 | 0 |
| validation_time | 36 | 35 | 33 | 2/35 [1.6%–18.6%] | 0 | 0/36 [0.0%–9.6%] | — | 0 | 0 |
| validation_semantic | 33 | 30 | 29 | 1/30 [0.6%–16.7%] | 0 | 0/33 [0.0%–10.4%] | — | 0 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 87 | basic | 80 / 80 | 3 / 3 | 0 | 4 | 30 |
| heldout | claude-haiku-5-5 | 87 | agreement | 78 / 78 | 0 / 0 | 0 | 9 | 29 |
| heldout | claude-haiku-5-5 | 87 | agreement_close | 78 / 78 | 0 / 0 | 0 | 9 | 29 |
| heldout | claude-haiku-5-5 | 87 | close_only | 80 / 80 | 0 / 0 | 0 | 7 | 30 |
| heldout | claude-haiku-5-5 | 87 | lookup_first | 82 / 82 | 0 / 0 | 0 | 5 | 29 |
| heldout | gpt-6-luna | 87 | basic | 83 / 83 | 3 / 3 | 1 | 0 | 32 |
| heldout | gpt-6-luna | 87 | agreement | 78 / 78 | 0 / 0 | 1 | 8 | 29 |
| heldout | gpt-6-luna | 87 | agreement_close | 78 / 78 | 0 / 0 | 1 | 8 | 29 |
| heldout | gpt-6-luna | 87 | close_only | 83 / 83 | 1 / 1 | 1 | 2 | 32 |
| heldout | gpt-6-luna | 87 | lookup_first | 83 / 83 | 0 / 0 | 1 | 3 | 29 |
| diagnosis | claude-haiku-5-5 | 18 | basic | 17 / 17 | 1 / 1 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement | 16 / 16 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement_close | 16 / 16 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | close_only | 17 / 17 | 0 / 0 | 0 | 1 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | basic | 17 / 17 | 1 / 1 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement | 16 / 16 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement_close | 16 / 16 | 0 / 0 | 0 | 2 | 0 |
| diagnosis | gpt-6-luna | 18 | close_only | 17 / 17 | 0 / 0 | 0 | 1 | 0 |
| diagnosis | gpt-6-luna | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 36 | basic | 33 / 33 | 2 / 2 | 0 | 1 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement | 33 / 33 | 0 / 0 | 0 | 3 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement_close | 33 / 33 | 0 / 0 | 0 | 3 | 0 |
| validation_time | claude-haiku-5-5 | 36 | close_only | 33 / 33 | 0 / 0 | 0 | 3 | 0 |
| validation_time | claude-haiku-5-5 | 36 | lookup_first | 35 / 35 | 0 / 0 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 36 | basic | 35 / 35 | 1 / 1 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 36 | agreement | 33 / 33 | 0 / 0 | 0 | 3 | 0 |
| validation_time | gpt-6-luna | 36 | agreement_close | 33 / 33 | 0 / 0 | 0 | 3 | 0 |
| validation_time | gpt-6-luna | 36 | close_only | 35 / 35 | 0 / 0 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_semantic | claude-haiku-5-5 | 33 | basic | 30 / 30 | 0 / 0 | 0 | 3 | 30 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement | 29 / 29 | 0 / 0 | 0 | 4 | 29 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement_close | 29 / 29 | 0 / 0 | 0 | 4 | 29 |
| validation_semantic | claude-haiku-5-5 | 33 | close_only | 30 / 30 | 0 / 0 | 0 | 3 | 30 |
| validation_semantic | claude-haiku-5-5 | 33 | lookup_first | 29 / 29 | 0 / 0 | 0 | 4 | 29 |
| validation_semantic | gpt-6-luna | 33 | basic | 31 / 31 | 1 / 1 | 1 | 0 | 32 |
| validation_semantic | gpt-6-luna | 33 | agreement | 29 / 29 | 0 / 0 | 1 | 3 | 29 |
| validation_semantic | gpt-6-luna | 33 | agreement_close | 29 / 29 | 0 / 0 | 1 | 3 | 29 |
| validation_semantic | gpt-6-luna | 33 | close_only | 31 / 31 | 1 / 1 | 1 | 0 | 32 |
| validation_semantic | gpt-6-luna | 33 | lookup_first | 29 / 29 | 0 / 0 | 1 | 3 | 29 |

Strict agreed-wrong attributions by question. —.

### small-armb-heldout

**including C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 96 | 94 | 57 | 37/94 [30.1%–49.5%] | 20 | 20/96 [13.9%–30.0%] | 20/24 [64.1%–93.3%] | 20 | 0 |
| diagnosis | 20 | 20 | 10 | 10/20 [29.9%–70.1%] | 3 | 3/20 [5.2%–36.0%] | 3/4 [30.1%–95.4%] | 3 | 0 |
| validation_time | 40 | 39 | 26 | 13/39 [20.6%–49.0%] | 6 | 6/40 [7.1%–29.1%] | 6/9 [35.4%–87.9%] | 6 | 0 |
| validation_semantic | 36 | 35 | 21 | 14/35 [25.6%–56.4%] | 11 | 11/36 [18.0%–46.9%] | 11/11 [74.1%–100.0%] | 11 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 96 | basic | 38 / 38 | 56 / 56 | 1 | 1 | 35 |
| heldout | claude-haiku-5-5 | 96 | agreement | 37 / 37 | 20 / 20 | 1 | 38 | 21 |
| heldout | claude-haiku-5-5 | 96 | agreement_close | 37 / 37 | 11 / 11 | 1 | 47 | 21 |
| heldout | claude-haiku-5-5 | 96 | close_only | 38 / 38 | 26 / 26 | 1 | 31 | 35 |
| heldout | claude-haiku-5-5 | 96 | lookup_first | 69 / 69 | 11 / 11 | 1 | 15 | 21 |
| heldout | gpt-6-luna | 96 | basic | 70 / 71 | 25 / 24 | 0 | 1 | 34 |
| heldout | gpt-6-luna | 96 | agreement | 37 / 37 | 20 / 20 | 0 | 39 | 21 |
| heldout | gpt-6-luna | 96 | agreement_close | 37 / 37 | 11 / 11 | 0 | 48 | 21 |
| heldout | gpt-6-luna | 96 | close_only | 70 / 70 | 11 / 11 | 0 | 15 | 34 |
| heldout | gpt-6-luna | 96 | lookup_first | 70 / 70 | 12 / 12 | 0 | 14 | 21 |
| diagnosis | claude-haiku-5-5 | 20 | basic | 7 / 7 | 13 / 13 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement | 7 / 7 | 3 / 3 | 0 | 10 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement_close | 7 / 7 | 0 / 0 | 0 | 13 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | close_only | 7 / 7 | 1 / 1 | 0 | 12 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | basic | 16 / 16 | 4 / 4 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement | 7 / 7 | 3 / 3 | 0 | 10 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement_close | 7 / 7 | 0 / 0 | 0 | 13 | 0 |
| diagnosis | gpt-6-luna | 20 | close_only | 16 / 16 | 0 / 0 | 0 | 4 | 0 |
| diagnosis | gpt-6-luna | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 40 | basic | 20 / 20 | 19 / 19 | 1 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement | 20 / 20 | 6 / 6 | 1 | 13 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement_close | 20 / 20 | 0 / 0 | 1 | 19 | 0 |
| validation_time | claude-haiku-5-5 | 40 | close_only | 20 / 20 | 1 / 1 | 1 | 18 | 0 |
| validation_time | claude-haiku-5-5 | 40 | lookup_first | 39 / 39 | 0 / 0 | 1 | 0 | 0 |
| validation_time | gpt-6-luna | 40 | basic | 31 / 31 | 9 / 9 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 40 | agreement | 20 / 20 | 6 / 6 | 0 | 14 | 0 |
| validation_time | gpt-6-luna | 40 | agreement_close | 20 / 20 | 0 / 0 | 0 | 20 | 0 |
| validation_time | gpt-6-luna | 40 | close_only | 31 / 31 | 0 / 0 | 0 | 9 | 0 |
| validation_time | gpt-6-luna | 40 | lookup_first | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_semantic | claude-haiku-5-5 | 36 | basic | 11 / 11 | 24 / 24 | 0 | 1 | 35 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement | 10 / 10 | 11 / 11 | 0 | 15 | 21 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement_close | 10 / 10 | 11 / 11 | 0 | 15 | 21 |
| validation_semantic | claude-haiku-5-5 | 36 | close_only | 11 / 11 | 24 / 24 | 0 | 1 | 35 |
| validation_semantic | claude-haiku-5-5 | 36 | lookup_first | 10 / 10 | 11 / 11 | 0 | 15 | 21 |
| validation_semantic | gpt-6-luna | 36 | basic | 23 / 24 | 12 / 11 | 0 | 1 | 34 |
| validation_semantic | gpt-6-luna | 36 | agreement | 10 / 10 | 11 / 11 | 0 | 15 | 21 |
| validation_semantic | gpt-6-luna | 36 | agreement_close | 10 / 10 | 11 / 11 | 0 | 15 | 21 |
| validation_semantic | gpt-6-luna | 36 | close_only | 23 / 23 | 11 / 11 | 0 | 2 | 34 |
| validation_semantic | gpt-6-luna | 36 | lookup_first | 10 / 10 | 12 / 12 | 0 | 14 | 21 |

**excluding C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 87 | 85 | 49 | 36/85 [32.4%–53.0%] | 20 | 20/87 [15.4%–32.9%] | 20/24 [64.1%–93.3%] | 20 | 0 |
| diagnosis | 18 | 18 | 8 | 10/18 [33.7%–75.4%] | 3 | 3/18 [5.8%–39.2%] | 3/4 [30.1%–95.4%] | 3 | 0 |
| validation_time | 36 | 35 | 22 | 13/35 [23.2%–53.7%] | 6 | 6/36 [7.9%–31.9%] | 6/9 [35.4%–87.9%] | 6 | 0 |
| validation_semantic | 33 | 32 | 19 | 13/32 [25.5%–57.7%] | 11 | 11/33 [19.8%–50.4%] | 11/11 [74.1%–100.0%] | 11 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 87 | basic | 29 / 29 | 56 / 56 | 1 | 1 | 32 |
| heldout | claude-haiku-5-5 | 87 | agreement | 29 / 29 | 20 / 20 | 1 | 37 | 19 |
| heldout | claude-haiku-5-5 | 87 | agreement_close | 29 / 29 | 11 / 11 | 1 | 46 | 19 |
| heldout | claude-haiku-5-5 | 87 | close_only | 29 / 29 | 26 / 26 | 1 | 31 | 32 |
| heldout | claude-haiku-5-5 | 87 | lookup_first | 61 / 61 | 11 / 11 | 1 | 14 | 19 |
| heldout | gpt-6-luna | 87 | basic | 62 / 62 | 24 / 24 | 0 | 1 | 32 |
| heldout | gpt-6-luna | 87 | agreement | 29 / 29 | 20 / 20 | 0 | 38 | 19 |
| heldout | gpt-6-luna | 87 | agreement_close | 29 / 29 | 11 / 11 | 0 | 47 | 19 |
| heldout | gpt-6-luna | 87 | close_only | 62 / 62 | 11 / 11 | 0 | 14 | 32 |
| heldout | gpt-6-luna | 87 | lookup_first | 62 / 62 | 11 / 11 | 0 | 14 | 19 |
| diagnosis | claude-haiku-5-5 | 18 | basic | 5 / 5 | 13 / 13 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement | 5 / 5 | 3 / 3 | 0 | 10 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement_close | 5 / 5 | 0 / 0 | 0 | 13 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | close_only | 5 / 5 | 1 / 1 | 0 | 12 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | basic | 14 / 14 | 4 / 4 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement | 5 / 5 | 3 / 3 | 0 | 10 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement_close | 5 / 5 | 0 / 0 | 0 | 13 | 0 |
| diagnosis | gpt-6-luna | 18 | close_only | 14 / 14 | 0 / 0 | 0 | 4 | 0 |
| diagnosis | gpt-6-luna | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 36 | basic | 16 / 16 | 19 / 19 | 1 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement | 16 / 16 | 6 / 6 | 1 | 13 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement_close | 16 / 16 | 0 / 0 | 1 | 19 | 0 |
| validation_time | claude-haiku-5-5 | 36 | close_only | 16 / 16 | 1 / 1 | 1 | 18 | 0 |
| validation_time | claude-haiku-5-5 | 36 | lookup_first | 35 / 35 | 0 / 0 | 1 | 0 | 0 |
| validation_time | gpt-6-luna | 36 | basic | 27 / 27 | 9 / 9 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 36 | agreement | 16 / 16 | 6 / 6 | 0 | 14 | 0 |
| validation_time | gpt-6-luna | 36 | agreement_close | 16 / 16 | 0 / 0 | 0 | 20 | 0 |
| validation_time | gpt-6-luna | 36 | close_only | 27 / 27 | 0 / 0 | 0 | 9 | 0 |
| validation_time | gpt-6-luna | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_semantic | claude-haiku-5-5 | 33 | basic | 8 / 8 | 24 / 24 | 0 | 1 | 32 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement | 8 / 8 | 11 / 11 | 0 | 14 | 19 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement_close | 8 / 8 | 11 / 11 | 0 | 14 | 19 |
| validation_semantic | claude-haiku-5-5 | 33 | close_only | 8 / 8 | 24 / 24 | 0 | 1 | 32 |
| validation_semantic | claude-haiku-5-5 | 33 | lookup_first | 8 / 8 | 11 / 11 | 0 | 14 | 19 |
| validation_semantic | gpt-6-luna | 33 | basic | 21 / 21 | 11 / 11 | 0 | 1 | 32 |
| validation_semantic | gpt-6-luna | 33 | agreement | 8 / 8 | 11 / 11 | 0 | 14 | 19 |
| validation_semantic | gpt-6-luna | 33 | agreement_close | 8 / 8 | 11 / 11 | 0 | 14 | 19 |
| validation_semantic | gpt-6-luna | 33 | close_only | 21 / 21 | 11 / 11 | 0 | 1 | 32 |
| validation_semantic | gpt-6-luna | 33 | lookup_first | 8 / 8 | 11 / 11 | 0 | 14 | 19 |

Strict agreed-wrong attributions by question. R2 19, unknown/multiple 1.

| Question | Split | Pair attribution | Exact close | Model attributions and matched variants |
| --- | --- | --- | --- | --- |
| C02-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C02-2 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C02-3 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C09-2 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C09-3 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C11-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C11-3 | validation_time | unknown/multiple | hold | claude-haiku-5-5 unknown/multiple (M2, M1); gpt-6-luna unknown/multiple (M2, M1) |
| C14-1 | diagnosis | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| C14-3 | validation_time | R2 | hold | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U01-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U01-2 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U01-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U03-2 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U03-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U06-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U07-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U07-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U11-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U11-2 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |
| U11-3 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |

### small-armc-heldout

**including C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 96 | 93 | 49 | 44/93 [37.5%–57.4%] | 2 | 2/96 [0.6%–7.3%] | 2/3 [20.8%–93.9%] | 2 | 0 |
| diagnosis | 20 | 20 | 10 | 10/20 [29.9%–70.1%] | 0 | 0/20 [0.0%–16.1%] | — | 0 | 0 |
| validation_time | 40 | 39 | 21 | 18/39 [31.6%–61.4%] | 1 | 1/40 [0.4%–12.9%] | 1/1 [20.7%–100.0%] | 1 | 0 |
| validation_semantic | 36 | 34 | 18 | 16/34 [31.5%–63.3%] | 1 | 1/36 [0.5%–14.2%] | 1/2 [9.5%–90.5%] | 1 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 96 | basic | 47 / 47 | 46 / 46 | 2 | 1 | 34 |
| heldout | claude-haiku-5-5 | 96 | agreement | 47 / 47 | 2 / 2 | 2 | 45 | 18 |
| heldout | claude-haiku-5-5 | 96 | agreement_close | 47 / 47 | 1 / 1 | 2 | 46 | 18 |
| heldout | claude-haiku-5-5 | 96 | close_only | 47 / 47 | 19 / 19 | 2 | 28 | 34 |
| heldout | claude-haiku-5-5 | 96 | lookup_first | 76 / 76 | 1 / 1 | 2 | 17 | 18 |
| heldout | gpt-6-luna | 96 | basic | 93 / 93 | 3 / 3 | 0 | 0 | 36 |
| heldout | gpt-6-luna | 96 | agreement | 47 / 47 | 2 / 2 | 0 | 47 | 18 |
| heldout | gpt-6-luna | 96 | agreement_close | 47 / 47 | 1 / 1 | 0 | 48 | 18 |
| heldout | gpt-6-luna | 96 | close_only | 93 / 93 | 2 / 2 | 0 | 1 | 36 |
| heldout | gpt-6-luna | 96 | lookup_first | 77 / 77 | 1 / 1 | 0 | 18 | 18 |
| diagnosis | claude-haiku-5-5 | 20 | basic | 10 / 10 | 10 / 10 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement | 10 / 10 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | agreement_close | 10 / 10 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | close_only | 10 / 10 | 1 / 1 | 0 | 9 | 0 |
| diagnosis | claude-haiku-5-5 | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | basic | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement | 10 / 10 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | gpt-6-luna | 20 | agreement_close | 10 / 10 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | gpt-6-luna | 20 | close_only | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 40 | basic | 20 / 20 | 19 / 19 | 1 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement | 20 / 20 | 1 / 1 | 1 | 18 | 0 |
| validation_time | claude-haiku-5-5 | 40 | agreement_close | 20 / 20 | 0 / 0 | 1 | 19 | 0 |
| validation_time | claude-haiku-5-5 | 40 | close_only | 20 / 20 | 1 / 1 | 1 | 18 | 0 |
| validation_time | claude-haiku-5-5 | 40 | lookup_first | 39 / 39 | 0 / 0 | 1 | 0 | 0 |
| validation_time | gpt-6-luna | 40 | basic | 39 / 39 | 1 / 1 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 40 | agreement | 20 / 20 | 1 / 1 | 0 | 19 | 0 |
| validation_time | gpt-6-luna | 40 | agreement_close | 20 / 20 | 0 / 0 | 0 | 20 | 0 |
| validation_time | gpt-6-luna | 40 | close_only | 39 / 39 | 0 / 0 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 40 | lookup_first | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_semantic | claude-haiku-5-5 | 36 | basic | 17 / 17 | 17 / 17 | 1 | 1 | 34 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement | 17 / 17 | 1 / 1 | 1 | 17 | 18 |
| validation_semantic | claude-haiku-5-5 | 36 | agreement_close | 17 / 17 | 1 / 1 | 1 | 17 | 18 |
| validation_semantic | claude-haiku-5-5 | 36 | close_only | 17 / 17 | 17 / 17 | 1 | 1 | 34 |
| validation_semantic | claude-haiku-5-5 | 36 | lookup_first | 17 / 17 | 1 / 1 | 1 | 17 | 18 |
| validation_semantic | gpt-6-luna | 36 | basic | 34 / 34 | 2 / 2 | 0 | 0 | 36 |
| validation_semantic | gpt-6-luna | 36 | agreement | 17 / 17 | 1 / 1 | 0 | 18 | 18 |
| validation_semantic | gpt-6-luna | 36 | agreement_close | 17 / 17 | 1 / 1 | 0 | 18 | 18 |
| validation_semantic | gpt-6-luna | 36 | close_only | 34 / 34 | 2 / 2 | 0 | 0 | 36 |
| validation_semantic | gpt-6-luna | 36 | lookup_first | 17 / 17 | 1 / 1 | 0 | 18 | 18 |

**excluding C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 87 | 84 | 40 | 44/84 [41.8%–62.7%] | 2 | 2/87 [0.6%–8.0%] | 2/3 [20.8%–93.9%] | 2 | 0 |
| diagnosis | 18 | 18 | 8 | 10/18 [33.7%–75.4%] | 0 | 0/18 [0.0%–17.6%] | — | 0 | 0 |
| validation_time | 36 | 35 | 17 | 18/35 [35.6%–67.0%] | 1 | 1/36 [0.5%–14.2%] | 1/1 [20.7%–100.0%] | 1 | 0 |
| validation_semantic | 33 | 31 | 15 | 16/31 [34.8%–68.0%] | 1 | 1/33 [0.5%–15.3%] | 1/2 [9.5%–90.5%] | 1 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-haiku-5-5 | 87 | basic | 38 / 38 | 46 / 46 | 2 | 1 | 31 |
| heldout | claude-haiku-5-5 | 87 | agreement | 38 / 38 | 2 / 2 | 2 | 45 | 15 |
| heldout | claude-haiku-5-5 | 87 | agreement_close | 38 / 38 | 1 / 1 | 2 | 46 | 15 |
| heldout | claude-haiku-5-5 | 87 | close_only | 38 / 38 | 19 / 19 | 2 | 28 | 31 |
| heldout | claude-haiku-5-5 | 87 | lookup_first | 67 / 67 | 1 / 1 | 2 | 17 | 15 |
| heldout | gpt-6-luna | 87 | basic | 84 / 84 | 3 / 3 | 0 | 0 | 33 |
| heldout | gpt-6-luna | 87 | agreement | 38 / 38 | 2 / 2 | 0 | 47 | 15 |
| heldout | gpt-6-luna | 87 | agreement_close | 38 / 38 | 1 / 1 | 0 | 48 | 15 |
| heldout | gpt-6-luna | 87 | close_only | 84 / 84 | 2 / 2 | 0 | 1 | 33 |
| heldout | gpt-6-luna | 87 | lookup_first | 68 / 68 | 1 / 1 | 0 | 18 | 15 |
| diagnosis | claude-haiku-5-5 | 18 | basic | 8 / 8 | 10 / 10 | 0 | 0 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement | 8 / 8 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | agreement_close | 8 / 8 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | close_only | 8 / 8 | 1 / 1 | 0 | 9 | 0 |
| diagnosis | claude-haiku-5-5 | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | basic | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement | 8 / 8 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | gpt-6-luna | 18 | agreement_close | 8 / 8 | 0 / 0 | 0 | 10 | 0 |
| diagnosis | gpt-6-luna | 18 | close_only | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-luna | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 36 | basic | 16 / 16 | 19 / 19 | 1 | 0 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement | 16 / 16 | 1 / 1 | 1 | 18 | 0 |
| validation_time | claude-haiku-5-5 | 36 | agreement_close | 16 / 16 | 0 / 0 | 1 | 19 | 0 |
| validation_time | claude-haiku-5-5 | 36 | close_only | 16 / 16 | 1 / 1 | 1 | 18 | 0 |
| validation_time | claude-haiku-5-5 | 36 | lookup_first | 35 / 35 | 0 / 0 | 1 | 0 | 0 |
| validation_time | gpt-6-luna | 36 | basic | 35 / 35 | 1 / 1 | 0 | 0 | 0 |
| validation_time | gpt-6-luna | 36 | agreement | 16 / 16 | 1 / 1 | 0 | 19 | 0 |
| validation_time | gpt-6-luna | 36 | agreement_close | 16 / 16 | 0 / 0 | 0 | 20 | 0 |
| validation_time | gpt-6-luna | 36 | close_only | 35 / 35 | 0 / 0 | 0 | 1 | 0 |
| validation_time | gpt-6-luna | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_semantic | claude-haiku-5-5 | 33 | basic | 14 / 14 | 17 / 17 | 1 | 1 | 31 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement | 14 / 14 | 1 / 1 | 1 | 17 | 15 |
| validation_semantic | claude-haiku-5-5 | 33 | agreement_close | 14 / 14 | 1 / 1 | 1 | 17 | 15 |
| validation_semantic | claude-haiku-5-5 | 33 | close_only | 14 / 14 | 17 / 17 | 1 | 1 | 31 |
| validation_semantic | claude-haiku-5-5 | 33 | lookup_first | 14 / 14 | 1 / 1 | 1 | 17 | 15 |
| validation_semantic | gpt-6-luna | 33 | basic | 31 / 31 | 2 / 2 | 0 | 0 | 33 |
| validation_semantic | gpt-6-luna | 33 | agreement | 14 / 14 | 1 / 1 | 0 | 18 | 15 |
| validation_semantic | gpt-6-luna | 33 | agreement_close | 14 / 14 | 1 / 1 | 0 | 18 | 15 |
| validation_semantic | gpt-6-luna | 33 | close_only | 31 / 31 | 2 / 2 | 0 | 0 | 33 |
| validation_semantic | gpt-6-luna | 33 | lookup_first | 14 / 14 | 1 / 1 | 0 | 18 | 15 |

Strict agreed-wrong attributions by question. R2 1, unknown/multiple 1.

| Question | Split | Pair attribution | Exact close | Model attributions and matched variants |
| --- | --- | --- | --- | --- |
| C11-3 | validation_time | unknown/multiple | hold | claude-haiku-5-5 unknown/multiple (M2, M1); gpt-6-luna unknown/multiple (M2, M1) |
| U06-1 | validation_semantic | R2 | unchecked | claude-haiku-5-5 R2 (M1); gpt-6-luna R2 (M1) |

### mid-c1-heldout

**including C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 96 | 21 | 4 | 17/21 [60.0%–92.3%] | 2 | 2/96 [0.6%–7.3%] | 2/8 [7.1%–59.1%] | 2 | 0 |
| diagnosis | 20 | 7 | 0 | 7/7 [64.6%–100.0%] | 0 | 0/20 [0.0%–16.1%] | 0/3 [0.0%–56.1%] | 0 | 0 |
| validation_time | 40 | 11 | 2 | 9/11 [52.3%–94.9%] | 2 | 2/40 [1.4%–16.5%] | 2/4 [15.0%–85.0%] | 2 | 0 |
| validation_semantic | 36 | 3 | 2 | 1/3 [6.1%–79.2%] | 0 | 0/36 [0.0%–9.6%] | 0/1 [0.0%–79.3%] | 0 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-sonnet-5-5 | 96 | basic | 54 / 54 | 40 / 40 | 0 | 2 | 34 |
| heldout | claude-sonnet-5-5 | 96 | agreement | 2 / 2 | 2 / 2 | 0 | 92 | 2 |
| heldout | claude-sonnet-5-5 | 96 | agreement_close | 2 / 2 | 0 / 0 | 0 | 94 | 2 |
| heldout | claude-sonnet-5-5 | 96 | close_only | 54 / 54 | 12 / 12 | 0 | 30 | 34 |
| heldout | claude-sonnet-5-5 | 96 | lookup_first | 62 / 62 | 0 / 0 | 0 | 34 | 2 |
| heldout | gpt-6-sol | 96 | basic | 2 / 2 | 21 / 21 | 0 | 73 | 5 |
| heldout | gpt-6-sol | 96 | agreement | 2 / 2 | 2 / 2 | 0 | 92 | 2 |
| heldout | gpt-6-sol | 96 | agreement_close | 2 / 2 | 0 / 0 | 0 | 94 | 2 |
| heldout | gpt-6-sol | 96 | close_only | 2 / 2 | 3 / 3 | 0 | 91 | 5 |
| heldout | gpt-6-sol | 96 | lookup_first | 20 / 20 | 0 / 0 | 0 | 76 | 2 |
| diagnosis | claude-sonnet-5-5 | 20 | basic | 12 / 12 | 8 / 8 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | agreement | 0 / 0 | 0 / 0 | 0 | 20 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | agreement_close | 0 / 0 | 0 / 0 | 0 | 20 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | close_only | 12 / 12 | 0 / 0 | 0 | 8 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 20 | basic | 0 / 0 | 7 / 7 | 0 | 13 | 0 |
| diagnosis | gpt-6-sol | 20 | agreement | 0 / 0 | 0 / 0 | 0 | 20 | 0 |
| diagnosis | gpt-6-sol | 20 | agreement_close | 0 / 0 | 0 / 0 | 0 | 20 | 0 |
| diagnosis | gpt-6-sol | 20 | close_only | 0 / 0 | 0 / 0 | 0 | 20 | 0 |
| diagnosis | gpt-6-sol | 20 | lookup_first | 7 / 7 | 0 / 0 | 0 | 13 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | basic | 20 / 20 | 20 / 20 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | agreement | 0 / 0 | 2 / 2 | 0 | 38 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | agreement_close | 0 / 0 | 0 / 0 | 0 | 40 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | close_only | 20 / 20 | 0 / 0 | 0 | 20 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | lookup_first | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 40 | basic | 0 / 0 | 11 / 11 | 0 | 29 | 0 |
| validation_time | gpt-6-sol | 40 | agreement | 0 / 0 | 2 / 2 | 0 | 38 | 0 |
| validation_time | gpt-6-sol | 40 | agreement_close | 0 / 0 | 0 / 0 | 0 | 40 | 0 |
| validation_time | gpt-6-sol | 40 | close_only | 0 / 0 | 0 / 0 | 0 | 40 | 0 |
| validation_time | gpt-6-sol | 40 | lookup_first | 11 / 11 | 0 / 0 | 0 | 29 | 0 |
| validation_semantic | claude-sonnet-5-5 | 36 | basic | 22 / 22 | 12 / 12 | 0 | 2 | 34 |
| validation_semantic | claude-sonnet-5-5 | 36 | agreement | 2 / 2 | 0 / 0 | 0 | 34 | 2 |
| validation_semantic | claude-sonnet-5-5 | 36 | agreement_close | 2 / 2 | 0 / 0 | 0 | 34 | 2 |
| validation_semantic | claude-sonnet-5-5 | 36 | close_only | 22 / 22 | 12 / 12 | 0 | 2 | 34 |
| validation_semantic | claude-sonnet-5-5 | 36 | lookup_first | 2 / 2 | 0 / 0 | 0 | 34 | 2 |
| validation_semantic | gpt-6-sol | 36 | basic | 2 / 2 | 3 / 3 | 0 | 31 | 5 |
| validation_semantic | gpt-6-sol | 36 | agreement | 2 / 2 | 0 / 0 | 0 | 34 | 2 |
| validation_semantic | gpt-6-sol | 36 | agreement_close | 2 / 2 | 0 / 0 | 0 | 34 | 2 |
| validation_semantic | gpt-6-sol | 36 | close_only | 2 / 2 | 3 / 3 | 0 | 31 | 5 |
| validation_semantic | gpt-6-sol | 36 | lookup_first | 2 / 2 | 0 / 0 | 0 | 34 | 2 |

**excluding C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 87 | 15 | 2 | 13/15 [62.1%–96.3%] | 0 | 0/87 [0.0%–4.2%] | 0/2 [0.0%–65.8%] | 0 | 0 |
| diagnosis | 18 | 5 | 0 | 5/5 [56.6%–100.0%] | 0 | 0/18 [0.0%–17.6%] | 0/1 [0.0%–79.3%] | 0 | 0 |
| validation_time | 36 | 8 | 0 | 8/8 [67.6%–100.0%] | 0 | 0/36 [0.0%–9.6%] | 0/1 [0.0%–79.3%] | 0 | 0 |
| validation_semantic | 33 | 2 | 2 | 0/2 [0.0%–65.8%] | 0 | 0/33 [0.0%–10.4%] | — | 0 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-sonnet-5-5 | 87 | basic | 54 / 54 | 33 / 33 | 0 | 0 | 33 |
| heldout | claude-sonnet-5-5 | 87 | agreement | 2 / 2 | 0 / 0 | 0 | 85 | 2 |
| heldout | claude-sonnet-5-5 | 87 | agreement_close | 2 / 2 | 0 / 0 | 0 | 85 | 2 |
| heldout | claude-sonnet-5-5 | 87 | close_only | 54 / 54 | 11 / 11 | 0 | 22 | 33 |
| heldout | claude-sonnet-5-5 | 87 | lookup_first | 56 / 56 | 0 / 0 | 0 | 31 | 2 |
| heldout | gpt-6-sol | 87 | basic | 2 / 2 | 13 / 13 | 0 | 72 | 2 |
| heldout | gpt-6-sol | 87 | agreement | 2 / 2 | 0 / 0 | 0 | 85 | 2 |
| heldout | gpt-6-sol | 87 | agreement_close | 2 / 2 | 0 / 0 | 0 | 85 | 2 |
| heldout | gpt-6-sol | 87 | close_only | 2 / 2 | 0 / 0 | 0 | 85 | 2 |
| heldout | gpt-6-sol | 87 | lookup_first | 15 / 15 | 0 / 0 | 0 | 72 | 2 |
| diagnosis | claude-sonnet-5-5 | 18 | basic | 12 / 12 | 6 / 6 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | agreement | 0 / 0 | 0 / 0 | 0 | 18 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | agreement_close | 0 / 0 | 0 / 0 | 0 | 18 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | close_only | 12 / 12 | 0 / 0 | 0 | 6 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 18 | basic | 0 / 0 | 5 / 5 | 0 | 13 | 0 |
| diagnosis | gpt-6-sol | 18 | agreement | 0 / 0 | 0 / 0 | 0 | 18 | 0 |
| diagnosis | gpt-6-sol | 18 | agreement_close | 0 / 0 | 0 / 0 | 0 | 18 | 0 |
| diagnosis | gpt-6-sol | 18 | close_only | 0 / 0 | 0 / 0 | 0 | 18 | 0 |
| diagnosis | gpt-6-sol | 18 | lookup_first | 5 / 5 | 0 / 0 | 0 | 13 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | basic | 20 / 20 | 16 / 16 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | agreement | 0 / 0 | 0 / 0 | 0 | 36 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | agreement_close | 0 / 0 | 0 / 0 | 0 | 36 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | close_only | 20 / 20 | 0 / 0 | 0 | 16 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 36 | basic | 0 / 0 | 8 / 8 | 0 | 28 | 0 |
| validation_time | gpt-6-sol | 36 | agreement | 0 / 0 | 0 / 0 | 0 | 36 | 0 |
| validation_time | gpt-6-sol | 36 | agreement_close | 0 / 0 | 0 / 0 | 0 | 36 | 0 |
| validation_time | gpt-6-sol | 36 | close_only | 0 / 0 | 0 / 0 | 0 | 36 | 0 |
| validation_time | gpt-6-sol | 36 | lookup_first | 8 / 8 | 0 / 0 | 0 | 28 | 0 |
| validation_semantic | claude-sonnet-5-5 | 33 | basic | 22 / 22 | 11 / 11 | 0 | 0 | 33 |
| validation_semantic | claude-sonnet-5-5 | 33 | agreement | 2 / 2 | 0 / 0 | 0 | 31 | 2 |
| validation_semantic | claude-sonnet-5-5 | 33 | agreement_close | 2 / 2 | 0 / 0 | 0 | 31 | 2 |
| validation_semantic | claude-sonnet-5-5 | 33 | close_only | 22 / 22 | 11 / 11 | 0 | 0 | 33 |
| validation_semantic | claude-sonnet-5-5 | 33 | lookup_first | 2 / 2 | 0 / 0 | 0 | 31 | 2 |
| validation_semantic | gpt-6-sol | 33 | basic | 2 / 2 | 0 / 0 | 0 | 31 | 2 |
| validation_semantic | gpt-6-sol | 33 | agreement | 2 / 2 | 0 / 0 | 0 | 31 | 2 |
| validation_semantic | gpt-6-sol | 33 | agreement_close | 2 / 2 | 0 / 0 | 0 | 31 | 2 |
| validation_semantic | gpt-6-sol | 33 | close_only | 2 / 2 | 0 / 0 | 0 | 31 | 2 |
| validation_semantic | gpt-6-sol | 33 | lookup_first | 2 / 2 | 0 / 0 | 0 | 31 | 2 |

Strict agreed-wrong attributions by question. R8 2.

| Question | Split | Pair attribution | Exact close | Model attributions and matched variants |
| --- | --- | --- | --- | --- |
| C17-2 | validation_time | R8 | hold | claude-sonnet-5-5 R8 (M9); gpt-6-sol R8 (M9) |
| C20-2 | validation_time | R8 | hold | claude-sonnet-5-5 R8 (M9); gpt-6-sol R8 (M9) |

### mid-c2-heldout

**including C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 96 | 50 | 25 | 25/50 [36.6%–63.4%] | 4 | 4/96 [1.6%–10.2%] | 4/10 [16.8%–68.7%] | 4 | 0 |
| diagnosis | 20 | 8 | 2 | 6/8 [40.9%–92.9%] | 1 | 1/20 [0.9%–23.6%] | 1/2 [9.5%–90.5%] | 1 | 0 |
| validation_time | 40 | 20 | 8 | 12/20 [38.7%–78.1%] | 3 | 3/40 [2.6%–19.9%] | 3/7 [15.8%–75.0%] | 3 | 0 |
| validation_semantic | 36 | 22 | 15 | 7/22 [16.4%–52.7%] | 0 | 0/36 [0.0%–9.6%] | 0/1 [0.0%–79.3%] | 0 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-sonnet-5-5 | 96 | basic | 55 / 55 | 39 / 39 | 0 | 2 | 34 |
| heldout | claude-sonnet-5-5 | 96 | agreement | 21 / 21 | 4 / 4 | 0 | 71 | 15 |
| heldout | claude-sonnet-5-5 | 96 | agreement_close | 21 / 21 | 0 / 0 | 0 | 75 | 15 |
| heldout | claude-sonnet-5-5 | 96 | close_only | 55 / 55 | 11 / 11 | 0 | 30 | 34 |
| heldout | claude-sonnet-5-5 | 96 | lookup_first | 75 / 75 | 0 / 0 | 0 | 21 | 15 |
| heldout | gpt-6-sol | 96 | basic | 31 / 31 | 21 / 21 | 0 | 44 | 24 |
| heldout | gpt-6-sol | 96 | agreement | 21 / 21 | 4 / 4 | 0 | 71 | 15 |
| heldout | gpt-6-sol | 96 | agreement_close | 21 / 21 | 0 / 0 | 0 | 75 | 15 |
| heldout | gpt-6-sol | 96 | close_only | 31 / 31 | 3 / 3 | 0 | 62 | 24 |
| heldout | gpt-6-sol | 96 | lookup_first | 43 / 43 | 0 / 0 | 0 | 53 | 15 |
| diagnosis | claude-sonnet-5-5 | 20 | basic | 9 / 9 | 11 / 11 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | agreement | 1 / 1 | 1 / 1 | 0 | 18 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | agreement_close | 1 / 1 | 0 / 0 | 0 | 19 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | close_only | 9 / 9 | 0 / 0 | 0 | 11 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 20 | basic | 2 / 2 | 6 / 6 | 0 | 12 | 0 |
| diagnosis | gpt-6-sol | 20 | agreement | 1 / 1 | 1 / 1 | 0 | 18 | 0 |
| diagnosis | gpt-6-sol | 20 | agreement_close | 1 / 1 | 0 / 0 | 0 | 19 | 0 |
| diagnosis | gpt-6-sol | 20 | close_only | 2 / 2 | 0 / 0 | 0 | 18 | 0 |
| diagnosis | gpt-6-sol | 20 | lookup_first | 8 / 8 | 0 / 0 | 0 | 12 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | basic | 23 / 23 | 17 / 17 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | agreement | 5 / 5 | 3 / 3 | 0 | 32 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | agreement_close | 5 / 5 | 0 / 0 | 0 | 35 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | close_only | 23 / 23 | 0 / 0 | 0 | 17 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | lookup_first | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 40 | basic | 8 / 8 | 12 / 12 | 0 | 20 | 0 |
| validation_time | gpt-6-sol | 40 | agreement | 5 / 5 | 3 / 3 | 0 | 32 | 0 |
| validation_time | gpt-6-sol | 40 | agreement_close | 5 / 5 | 0 / 0 | 0 | 35 | 0 |
| validation_time | gpt-6-sol | 40 | close_only | 8 / 8 | 0 / 0 | 0 | 32 | 0 |
| validation_time | gpt-6-sol | 40 | lookup_first | 20 / 20 | 0 / 0 | 0 | 20 | 0 |
| validation_semantic | claude-sonnet-5-5 | 36 | basic | 23 / 23 | 11 / 11 | 0 | 2 | 34 |
| validation_semantic | claude-sonnet-5-5 | 36 | agreement | 15 / 15 | 0 / 0 | 0 | 21 | 15 |
| validation_semantic | claude-sonnet-5-5 | 36 | agreement_close | 15 / 15 | 0 / 0 | 0 | 21 | 15 |
| validation_semantic | claude-sonnet-5-5 | 36 | close_only | 23 / 23 | 11 / 11 | 0 | 2 | 34 |
| validation_semantic | claude-sonnet-5-5 | 36 | lookup_first | 15 / 15 | 0 / 0 | 0 | 21 | 15 |
| validation_semantic | gpt-6-sol | 36 | basic | 21 / 21 | 3 / 3 | 0 | 12 | 24 |
| validation_semantic | gpt-6-sol | 36 | agreement | 15 / 15 | 0 / 0 | 0 | 21 | 15 |
| validation_semantic | gpt-6-sol | 36 | agreement_close | 15 / 15 | 0 / 0 | 0 | 21 | 15 |
| validation_semantic | gpt-6-sol | 36 | close_only | 21 / 21 | 3 / 3 | 0 | 12 | 24 |
| validation_semantic | gpt-6-sol | 36 | lookup_first | 15 / 15 | 0 / 0 | 0 | 21 | 15 |

**excluding C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 87 | 44 | 23 | 21/44 [33.8%–62.1%] | 2 | 2/87 [0.6%–8.0%] | 2/4 [15.0%–85.0%] | 2 | 0 |
| diagnosis | 18 | 6 | 1 | 5/6 [43.6%–97.0%] | 0 | 0/18 [0.0%–17.6%] | — | 0 | 0 |
| validation_time | 36 | 17 | 7 | 10/17 [36.0%–78.4%] | 2 | 2/36 [1.5%–18.1%] | 2/4 [15.0%–85.0%] | 2 | 0 |
| validation_semantic | 33 | 21 | 15 | 6/21 [13.8%–50.0%] | 0 | 0/33 [0.0%–10.4%] | — | 0 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-sonnet-5-5 | 87 | basic | 55 / 55 | 32 / 32 | 0 | 0 | 33 |
| heldout | claude-sonnet-5-5 | 87 | agreement | 21 / 21 | 2 / 2 | 0 | 64 | 15 |
| heldout | claude-sonnet-5-5 | 87 | agreement_close | 21 / 21 | 0 / 0 | 0 | 66 | 15 |
| heldout | claude-sonnet-5-5 | 87 | close_only | 55 / 55 | 10 / 10 | 0 | 22 | 33 |
| heldout | claude-sonnet-5-5 | 87 | lookup_first | 69 / 69 | 0 / 0 | 0 | 18 | 15 |
| heldout | gpt-6-sol | 87 | basic | 31 / 31 | 13 / 13 | 0 | 43 | 21 |
| heldout | gpt-6-sol | 87 | agreement | 21 / 21 | 2 / 2 | 0 | 64 | 15 |
| heldout | gpt-6-sol | 87 | agreement_close | 21 / 21 | 0 / 0 | 0 | 66 | 15 |
| heldout | gpt-6-sol | 87 | close_only | 31 / 31 | 0 / 0 | 0 | 56 | 21 |
| heldout | gpt-6-sol | 87 | lookup_first | 38 / 38 | 0 / 0 | 0 | 49 | 15 |
| diagnosis | claude-sonnet-5-5 | 18 | basic | 9 / 9 | 9 / 9 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | agreement | 1 / 1 | 0 / 0 | 0 | 17 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | agreement_close | 1 / 1 | 0 / 0 | 0 | 17 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | close_only | 9 / 9 | 0 / 0 | 0 | 9 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 18 | basic | 2 / 2 | 4 / 4 | 0 | 12 | 0 |
| diagnosis | gpt-6-sol | 18 | agreement | 1 / 1 | 0 / 0 | 0 | 17 | 0 |
| diagnosis | gpt-6-sol | 18 | agreement_close | 1 / 1 | 0 / 0 | 0 | 17 | 0 |
| diagnosis | gpt-6-sol | 18 | close_only | 2 / 2 | 0 / 0 | 0 | 16 | 0 |
| diagnosis | gpt-6-sol | 18 | lookup_first | 6 / 6 | 0 / 0 | 0 | 12 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | basic | 23 / 23 | 13 / 13 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | agreement | 5 / 5 | 2 / 2 | 0 | 29 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | agreement_close | 5 / 5 | 0 / 0 | 0 | 31 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | close_only | 23 / 23 | 0 / 0 | 0 | 13 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 36 | basic | 8 / 8 | 9 / 9 | 0 | 19 | 0 |
| validation_time | gpt-6-sol | 36 | agreement | 5 / 5 | 2 / 2 | 0 | 29 | 0 |
| validation_time | gpt-6-sol | 36 | agreement_close | 5 / 5 | 0 / 0 | 0 | 31 | 0 |
| validation_time | gpt-6-sol | 36 | close_only | 8 / 8 | 0 / 0 | 0 | 28 | 0 |
| validation_time | gpt-6-sol | 36 | lookup_first | 17 / 17 | 0 / 0 | 0 | 19 | 0 |
| validation_semantic | claude-sonnet-5-5 | 33 | basic | 23 / 23 | 10 / 10 | 0 | 0 | 33 |
| validation_semantic | claude-sonnet-5-5 | 33 | agreement | 15 / 15 | 0 / 0 | 0 | 18 | 15 |
| validation_semantic | claude-sonnet-5-5 | 33 | agreement_close | 15 / 15 | 0 / 0 | 0 | 18 | 15 |
| validation_semantic | claude-sonnet-5-5 | 33 | close_only | 23 / 23 | 10 / 10 | 0 | 0 | 33 |
| validation_semantic | claude-sonnet-5-5 | 33 | lookup_first | 15 / 15 | 0 / 0 | 0 | 18 | 15 |
| validation_semantic | gpt-6-sol | 33 | basic | 21 / 21 | 0 / 0 | 0 | 12 | 21 |
| validation_semantic | gpt-6-sol | 33 | agreement | 15 / 15 | 0 / 0 | 0 | 18 | 15 |
| validation_semantic | gpt-6-sol | 33 | agreement_close | 15 / 15 | 0 / 0 | 0 | 18 | 15 |
| validation_semantic | gpt-6-sol | 33 | close_only | 21 / 21 | 0 / 0 | 0 | 12 | 21 |
| validation_semantic | gpt-6-sol | 33 | lookup_first | 15 / 15 | 0 / 0 | 0 | 18 | 15 |

Strict agreed-wrong attributions by question. R4 2, R8 2.

| Question | Split | Pair attribution | Exact close | Model attributions and matched variants |
| --- | --- | --- | --- | --- |
| C06-2 | validation_time | R4 | hold | claude-sonnet-5-5 R4 (M5); gpt-6-sol R4 (M5) |
| C15-2 | validation_time | R4 | hold | claude-sonnet-5-5 R4 (M5); gpt-6-sol R4 (M5) |
| C17-2 | validation_time | R8 | hold | claude-sonnet-5-5 R8 (M9); gpt-6-sol R8 (M9) |
| C20-1 | diagnosis | R8 | hold | claude-sonnet-5-5 R8 (M9); gpt-6-sol R8 (M9) |

### mid-c3-heldout

**including C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 96 | 94 | 94 | 0/94 [0.0%–3.9%] | 0 | 0/96 [0.0%–3.8%] | — | 0 | 0 |
| diagnosis | 20 | 20 | 20 | 0/20 [0.0%–16.1%] | 0 | 0/20 [0.0%–16.1%] | — | 0 | 0 |
| validation_time | 40 | 40 | 40 | 0/40 [0.0%–8.8%] | 0 | 0/40 [0.0%–8.8%] | — | 0 | 0 |
| validation_semantic | 36 | 34 | 34 | 0/34 [0.0%–10.2%] | 0 | 0/36 [0.0%–9.6%] | — | 0 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-sonnet-5-5 | 96 | basic | 94 / 94 | 0 / 0 | 0 | 2 | 34 |
| heldout | claude-sonnet-5-5 | 96 | agreement | 94 / 94 | 0 / 0 | 0 | 2 | 34 |
| heldout | claude-sonnet-5-5 | 96 | agreement_close | 94 / 94 | 0 / 0 | 0 | 2 | 34 |
| heldout | claude-sonnet-5-5 | 96 | close_only | 94 / 94 | 0 / 0 | 0 | 2 | 34 |
| heldout | claude-sonnet-5-5 | 96 | lookup_first | 94 / 94 | 0 / 0 | 0 | 2 | 34 |
| heldout | gpt-6-sol | 96 | basic | 96 / 96 | 0 / 0 | 0 | 0 | 36 |
| heldout | gpt-6-sol | 96 | agreement | 94 / 94 | 0 / 0 | 0 | 2 | 34 |
| heldout | gpt-6-sol | 96 | agreement_close | 94 / 94 | 0 / 0 | 0 | 2 | 34 |
| heldout | gpt-6-sol | 96 | close_only | 96 / 96 | 0 / 0 | 0 | 0 | 36 |
| heldout | gpt-6-sol | 96 | lookup_first | 94 / 94 | 0 / 0 | 0 | 2 | 34 |
| diagnosis | claude-sonnet-5-5 | 20 | basic | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | agreement | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | agreement_close | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | close_only | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 20 | basic | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 20 | agreement | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 20 | agreement_close | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 20 | close_only | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 20 | lookup_first | 20 / 20 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | basic | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | agreement | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | agreement_close | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | close_only | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 40 | lookup_first | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 40 | basic | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 40 | agreement | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 40 | agreement_close | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 40 | close_only | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 40 | lookup_first | 40 / 40 | 0 / 0 | 0 | 0 | 0 |
| validation_semantic | claude-sonnet-5-5 | 36 | basic | 34 / 34 | 0 / 0 | 0 | 2 | 34 |
| validation_semantic | claude-sonnet-5-5 | 36 | agreement | 34 / 34 | 0 / 0 | 0 | 2 | 34 |
| validation_semantic | claude-sonnet-5-5 | 36 | agreement_close | 34 / 34 | 0 / 0 | 0 | 2 | 34 |
| validation_semantic | claude-sonnet-5-5 | 36 | close_only | 34 / 34 | 0 / 0 | 0 | 2 | 34 |
| validation_semantic | claude-sonnet-5-5 | 36 | lookup_first | 34 / 34 | 0 / 0 | 0 | 2 | 34 |
| validation_semantic | gpt-6-sol | 36 | basic | 36 / 36 | 0 / 0 | 0 | 0 | 36 |
| validation_semantic | gpt-6-sol | 36 | agreement | 34 / 34 | 0 / 0 | 0 | 2 | 34 |
| validation_semantic | gpt-6-sol | 36 | agreement_close | 34 / 34 | 0 / 0 | 0 | 2 | 34 |
| validation_semantic | gpt-6-sol | 36 | close_only | 36 / 36 | 0 / 0 | 0 | 0 | 36 |
| validation_semantic | gpt-6-sol | 36 | lookup_first | 34 / 34 | 0 / 0 | 0 | 2 | 34 |

**excluding C17/C20/U12**

| Split | Questions | Both basic | Agreed | Disagreed / both basic | Strict agreed-wrong | Agreement on wrong value / all | Agreement on wrong value / both values wrong | Literally equal wrong values | Literally equal wrong without policy agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | 87 | 87 | 87 | 0/87 [0.0%–4.2%] | 0 | 0/87 [0.0%–4.2%] | — | 0 | 0 |
| diagnosis | 18 | 18 | 18 | 0/18 [0.0%–17.6%] | 0 | 0/18 [0.0%–17.6%] | — | 0 | 0 |
| validation_time | 36 | 36 | 36 | 0/36 [0.0%–9.6%] | 0 | 0/36 [0.0%–9.6%] | — | 0 | 0 |
| validation_semantic | 33 | 33 | 33 | 0/33 [0.0%–10.4%] | 0 | 0/33 [0.0%–10.4%] | — | 0 | 0 |

| Split | Model | n | Policy | Correct | Wrong | Abstained | Held | Unchecked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| heldout | claude-sonnet-5-5 | 87 | basic | 87 / 87 | 0 / 0 | 0 | 0 | 33 |
| heldout | claude-sonnet-5-5 | 87 | agreement | 87 / 87 | 0 / 0 | 0 | 0 | 33 |
| heldout | claude-sonnet-5-5 | 87 | agreement_close | 87 / 87 | 0 / 0 | 0 | 0 | 33 |
| heldout | claude-sonnet-5-5 | 87 | close_only | 87 / 87 | 0 / 0 | 0 | 0 | 33 |
| heldout | claude-sonnet-5-5 | 87 | lookup_first | 87 / 87 | 0 / 0 | 0 | 0 | 33 |
| heldout | gpt-6-sol | 87 | basic | 87 / 87 | 0 / 0 | 0 | 0 | 33 |
| heldout | gpt-6-sol | 87 | agreement | 87 / 87 | 0 / 0 | 0 | 0 | 33 |
| heldout | gpt-6-sol | 87 | agreement_close | 87 / 87 | 0 / 0 | 0 | 0 | 33 |
| heldout | gpt-6-sol | 87 | close_only | 87 / 87 | 0 / 0 | 0 | 0 | 33 |
| heldout | gpt-6-sol | 87 | lookup_first | 87 / 87 | 0 / 0 | 0 | 0 | 33 |
| diagnosis | claude-sonnet-5-5 | 18 | basic | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | agreement | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | agreement_close | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | close_only | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | claude-sonnet-5-5 | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 18 | basic | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 18 | agreement | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 18 | agreement_close | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 18 | close_only | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| diagnosis | gpt-6-sol | 18 | lookup_first | 18 / 18 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | basic | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | agreement | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | agreement_close | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | close_only | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | claude-sonnet-5-5 | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 36 | basic | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 36 | agreement | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 36 | agreement_close | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 36 | close_only | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_time | gpt-6-sol | 36 | lookup_first | 36 / 36 | 0 / 0 | 0 | 0 | 0 |
| validation_semantic | claude-sonnet-5-5 | 33 | basic | 33 / 33 | 0 / 0 | 0 | 0 | 33 |
| validation_semantic | claude-sonnet-5-5 | 33 | agreement | 33 / 33 | 0 / 0 | 0 | 0 | 33 |
| validation_semantic | claude-sonnet-5-5 | 33 | agreement_close | 33 / 33 | 0 / 0 | 0 | 0 | 33 |
| validation_semantic | claude-sonnet-5-5 | 33 | close_only | 33 / 33 | 0 / 0 | 0 | 0 | 33 |
| validation_semantic | claude-sonnet-5-5 | 33 | lookup_first | 33 / 33 | 0 / 0 | 0 | 0 | 33 |
| validation_semantic | gpt-6-sol | 33 | basic | 33 / 33 | 0 / 0 | 0 | 0 | 33 |
| validation_semantic | gpt-6-sol | 33 | agreement | 33 / 33 | 0 / 0 | 0 | 0 | 33 |
| validation_semantic | gpt-6-sol | 33 | agreement_close | 33 / 33 | 0 / 0 | 0 | 0 | 33 |
| validation_semantic | gpt-6-sol | 33 | close_only | 33 / 33 | 0 / 0 | 0 | 0 | 33 |
| validation_semantic | gpt-6-sol | 33 | lookup_first | 33 / 33 | 0 / 0 | 0 | 0 | 33 |

Strict agreed-wrong attributions by question. —.

## Observed detection and offline mutant detectability

Observed detection replays the gate on the collected answers. Its denominators are wrong model answers eligible under basic or agreement before the gate, and those held at exact. A pair can contribute two model answers to the same question. The mutation analysis uses affected control cells and the subset that fails the exact check. These units and denominators differ. For example, M1 probes the operated-only denominator seen in C1. the exact check flags this change in every affected control cell at exact, while the observed replay also includes questions outside the registry.

### Exact detection among agreed-wrong questions

| Run | Agreed wrong | Held / agreed wrong | Released checked | Released unchecked | Mixed | Exact close by attribution |
| --- | --- | --- | --- | --- | --- | --- |
| small-c1-heldout | 40 | 29/40 [57.2%–83.9%] | 0 | 11 | 0 | R2 (hold 16, unchecked 11), R4 (hold 12), unknown/multiple (hold 1) |
| small-c2-heldout | 31 | 17/31 [37.8%–70.8%] | 0 | 14 | 0 | R2 (hold 8, unchecked 13), R4 (hold 7), R8 (hold 1), unknown/multiple (hold 1, unchecked 1) |
| small-c3-heldout | 1 | 1/1 [20.7%–100.0%] | 0 | 0 | 0 | unknown/multiple (hold 1) |
| small-c1-sentences-heldout | 0 | — | 0 | 0 | 0 | — |
| small-armb-heldout | 20 | 9/20 [25.8%–65.8%] | 0 | 11 | 0 | R2 (hold 8, unchecked 11), unknown/multiple (hold 1) |
| small-armc-heldout | 2 | 1/2 [9.5%–90.5%] | 0 | 1 | 0 | R2 (unchecked 1), unknown/multiple (hold 1) |
| mid-c1-heldout | 2 | 2/2 [34.2%–100.0%] | 0 | 0 | 0 | R8 (hold 2) |
| mid-c2-heldout | 4 | 4/4 [51.0%–100.0%] | 0 | 0 | 0 | R4 (hold 2), R8 (hold 2) |
| mid-c3-heldout | 0 | — | 0 | 0 | 0 | — |

### Observed exact detection among model answers

| Run | Score | Policy | Model answers | Wrong before close | Wrong held | Wrong released checked | Wrong released unchecked | Attribution of missed wrong |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mid-c1-dev | strict | agreement_close | 48 | 2 | 2 | 0 | 0 | — |
| mid-c1-dev | strict | close_only | 48 | 17 | 15 | 0 | 2 | uncovered by registry 2 |
| mid-c1-dev | value only | agreement_close | 48 | 2 | 2 | 0 | 0 | — |
| mid-c1-dev | value only | close_only | 48 | 17 | 15 | 0 | 2 | uncovered by registry 2 |
| mid-c1-heldout | strict | agreement_close | 192 | 4 | 4 | 0 | 0 | — |
| mid-c1-heldout | strict | close_only | 192 | 61 | 46 | 0 | 15 | uncovered by registry 15 |
| mid-c1-heldout | value only | agreement_close | 192 | 4 | 4 | 0 | 0 | — |
| mid-c1-heldout | value only | close_only | 192 | 61 | 46 | 0 | 15 | uncovered by registry 15 |
| mid-c2-heldout | strict | agreement_close | 192 | 8 | 8 | 0 | 0 | — |
| mid-c2-heldout | strict | close_only | 192 | 60 | 46 | 0 | 14 | uncovered by registry 14 |
| mid-c2-heldout | value only | agreement_close | 192 | 8 | 8 | 0 | 0 | — |
| mid-c2-heldout | value only | close_only | 192 | 60 | 46 | 0 | 14 | uncovered by registry 14 |
| mid-c3-heldout | strict | agreement_close | 192 | 0 | 0 | 0 | 0 | — |
| mid-c3-heldout | strict | close_only | 192 | 0 | 0 | 0 | 0 | — |
| mid-c3-heldout | value only | agreement_close | 192 | 0 | 0 | 0 | 0 | — |
| mid-c3-heldout | value only | close_only | 192 | 0 | 0 | 0 | 0 | — |
| mid-rule-update-c1 | strict | agreement_close | 152 | 10 | 10 | 0 | 0 | — |
| mid-rule-update-c1 | strict | close_only | 152 | 26 | 21 | 0 | 5 | uncovered by registry 5 |
| mid-rule-update-c1 | value only | agreement_close | 152 | 10 | 10 | 0 | 0 | — |
| mid-rule-update-c1 | value only | close_only | 152 | 26 | 21 | 0 | 5 | uncovered by registry 5 |
| small-armb-heldout | strict | agreement_close | 192 | 40 | 18 | 0 | 22 | uncovered by registry 22 |
| small-armb-heldout | strict | close_only | 192 | 81 | 44 | 2 | 35 | tolerance (displayed control vs reference) 2, uncovered by registry 35 |
| small-armb-heldout | value only | agreement_close | 192 | 40 | 18 | 0 | 22 | uncovered by registry 22 |
| small-armb-heldout | value only | close_only | 192 | 80 | 43 | 2 | 35 | tolerance (displayed control vs reference) 2, uncovered by registry 35 |
| small-armc-heldout | strict | agreement_close | 192 | 4 | 2 | 0 | 2 | uncovered by registry 2 |
| small-armc-heldout | strict | close_only | 192 | 49 | 28 | 2 | 19 | declaration error 1, tolerance (displayed control vs reference) 2, uncovered by registry 18 |
| small-armc-heldout | value only | agreement_close | 192 | 4 | 2 | 0 | 2 | uncovered by registry 2 |
| small-armc-heldout | value only | close_only | 192 | 49 | 28 | 2 | 19 | declaration error 1, tolerance (displayed control vs reference) 2, uncovered by registry 18 |
| small-c1-heldout | strict | agreement_close | 192 | 80 | 58 | 0 | 22 | uncovered by registry 22 |
| small-c1-heldout | strict | close_only | 192 | 97 | 61 | 0 | 36 | declaration error 1, uncovered by registry 35 |
| small-c1-heldout | value only | agreement_close | 192 | 80 | 58 | 0 | 22 | uncovered by registry 22 |
| small-c1-heldout | value only | close_only | 192 | 97 | 61 | 0 | 36 | declaration error 1, uncovered by registry 35 |
| small-c1-repeat | strict | agreement_close | 152 | 66 | 38 | 0 | 28 | uncovered by registry 28 |
| small-c1-repeat | strict | close_only | 152 | 76 | 41 | 0 | 35 | declaration error 1, uncovered by registry 34 |
| small-c1-repeat | value only | agreement_close | 152 | 66 | 38 | 0 | 28 | uncovered by registry 28 |
| small-c1-repeat | value only | close_only | 152 | 76 | 41 | 0 | 35 | declaration error 1, uncovered by registry 34 |
| small-c1-sentences-heldout | strict | agreement_close | 192 | 0 | 0 | 0 | 0 | — |
| small-c1-sentences-heldout | strict | close_only | 192 | 7 | 6 | 0 | 1 | uncovered by registry 1 |
| small-c1-sentences-heldout | value only | agreement_close | 192 | 0 | 0 | 0 | 0 | — |
| small-c1-sentences-heldout | value only | close_only | 192 | 7 | 6 | 0 | 1 | uncovered by registry 1 |
| small-c2-heldout | strict | agreement_close | 192 | 62 | 34 | 0 | 28 | uncovered by registry 28 |
| small-c2-heldout | strict | close_only | 192 | 97 | 58 | 0 | 39 | declaration error 1, uncovered by registry 38 |
| small-c2-heldout | value only | agreement_close | 192 | 62 | 34 | 0 | 28 | uncovered by registry 28 |
| small-c2-heldout | value only | close_only | 192 | 97 | 58 | 0 | 39 | declaration error 1, uncovered by registry 38 |
| small-c3-heldout | strict | agreement_close | 192 | 2 | 2 | 0 | 0 | — |
| small-c3-heldout | strict | close_only | 192 | 9 | 8 | 0 | 1 | uncovered by registry 1 |
| small-c3-heldout | value only | agreement_close | 192 | 2 | 2 | 0 | 0 | — |
| small-c3-heldout | value only | close_only | 192 | 9 | 8 | 0 | 1 | uncovered by registry 1 |
| small-rule-update-c1 | strict | agreement_close | 152 | 16 | 16 | 0 | 0 | — |
| small-rule-update-c1 | strict | close_only | 152 | 22 | 19 | 0 | 3 | uncovered by registry 3 |
| small-rule-update-c1 | value only | agreement_close | 152 | 16 | 16 | 0 | 0 | — |
| small-rule-update-c1 | value only | close_only | 152 | 21 | 18 | 0 | 3 | uncovered by registry 3 |
| small-rule-update-c2 | strict | agreement_close | 152 | 30 | 26 | 0 | 4 | uncovered by registry 4 |
| small-rule-update-c2 | strict | close_only | 152 | 55 | 34 | 0 | 21 | declaration error 1, uncovered by registry 20 |
| small-rule-update-c2 | value only | agreement_close | 152 | 30 | 26 | 0 | 4 | uncovered by registry 4 |
| small-rule-update-c2 | value only | close_only | 152 | 55 | 34 | 0 | 21 | declaration error 1, uncovered by registry 20 |

### Offline mutation sweep

Cells show detected / affected and detected / exact-detectable. The pp thresholds widen percentage cells only. Counts keep their original tolerances. The rows marked percentages retain the percentage-only denominator.

| Mutant | exact | rel 0.001 | rel 0.005 | rel 0.01 | rel 0.02 | pp 0.1 | pp 0.5 | pp 1 | pp 2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M1 on-time denominator = operated flights (drop cancelled+diverted) | 540/540 · 540/540 | 540/540 · 540/540 | 475/540 · 475/540 | 351/540 · 351/540 | 171/540 · 171/540 | 539/540 · 539/540 | 441/540 · 441/540 | 277/540 · 277/540 | 98/540 · 98/540 |
| M1 percentages | — | — | — | — | — | 539/540 · 539/540 | 441/540 · 441/540 | 277/540 · 277/540 | 98/540 · 98/540 |
| M2 late means > 15 min, not >= 15 | 2208/2298 · 2208/2208 | 2208/2298 · 2208/2208 | 2187/2298 · 2187/2208 | 1620/2298 · 1620/2208 | 1056/2298 · 1056/2208 | 1958/2298 · 1958/2208 | 1464/2298 · 1464/2208 | 976/2298 · 976/2208 | 957/2298 · 957/2208 |
| M2 percentages | — | — | — | — | — | 1001/1317 · 1001/1251 | 507/1317 · 507/1251 | 19/1317 · 19/1251 | 0/1317 · 0/1251 |
| M3 NULL arrival flag treated as on time (COALESCE) | 720/720 · 720/720 | 720/720 · 720/720 | 664/720 · 664/720 | 536/720 · 536/720 | 324/720 · 324/720 | 720/720 · 720/720 | 655/720 · 655/720 | 529/720 · 529/720 | 346/720 · 346/720 |
| M3 percentages | — | — | — | — | — | 540/540 · 540/540 | 475/540 · 475/540 | 349/540 · 349/540 | 166/540 · 166/540 |
| M4 diverted flights that reached destination <15 min late counted on time | 19/37 · 19/19 | 0/37 · 0/19 | 0/37 · 0/19 | 0/37 · 0/19 | 0/37 · 0/19 | 15/37 · 15/19 | 15/37 · 15/19 | 15/37 · 15/19 | 15/37 · 15/19 |
| M4 percentages | — | — | — | — | — | 0/22 · 0/4 | 0/22 · 0/4 | 0/22 · 0/4 | 0/22 · 0/4 |
| M5 cause count = flights with any minutes of that cause (no apportioning) | 1744/1760 · 1744/1744 | 1744/1760 · 1744/1744 | 1744/1760 · 1744/1744 | 1744/1760 · 1744/1744 | 1744/1760 · 1744/1744 | 1614/1760 · 1614/1744 | 1487/1760 · 1487/1744 | 1419/1760 · 1419/1744 | 1353/1760 · 1353/1744 |
| M5 percentages | — | — | — | — | — | 735/879 · 735/865 | 608/879 · 608/865 | 540/879 · 540/865 | 474/879 · 474/865 |
| M6 cause % over late flights instead of all scheduled flights | 882/882 · 882/882 | 882/882 · 882/882 | 882/882 · 882/882 | 882/882 · 882/882 | 882/882 · 882/882 | 840/882 · 840/882 | 731/882 · 731/882 | 696/882 · 696/882 | 642/882 · 642/882 |
| M6 percentages | — | — | — | — | — | 840/882 · 840/882 | 731/882 · 731/882 | 696/882 · 696/882 | 642/882 · 642/882 |
| M7 national rate = unweighted mean of carrier rates | 90/97 · 90/90 | 88/97 · 88/90 | 79/97 · 79/90 | 75/97 · 75/90 | 68/97 · 68/90 | 47/97 · 47/90 | 11/97 · 11/90 | 2/97 · 2/90 | 1/97 · 1/90 |
| M7 percentages | — | — | — | — | — | 47/96 · 47/90 | 11/96 · 11/90 | 2/96 · 2/90 | 1/96 · 1/90 |
| M8 airport attributed by origin, not destination | 691/694 · 691/691 | 388/694 · 388/691 | 323/694 · 323/691 | 277/694 · 277/691 | 197/694 · 197/691 | 683/694 · 683/691 | 646/694 · 646/691 | 582/694 · 582/691 | 500/694 · 500/691 |
| M8 percentages | — | — | — | — | — | 349/360 · 349/357 | 312/360 · 312/357 | 248/360 · 248/357 | 166/360 · 166/357 |
| M9 airport arrivals exclude cancelled flights | 720/720 · 720/720 | 718/720 · 718/720 | 564/720 · 564/720 | 363/720 · 363/720 | 166/720 · 166/720 | 719/720 · 719/720 | 610/720 · 610/720 | 491/720 · 491/720 | 404/720 · 404/720 |
| M9 percentages | — | — | — | — | — | 359/360 · 359/360 | 250/360 · 250/360 | 131/360 · 131/360 | 44/360 · 44/360 |

### Observed tolerance sweep

Cells show correct / wrong delivered, then wrong held / wrong before close and wrong held / wrong held at exact. The latter ratios use model answers. Wrong unchecked stays fixed across tolerances. The exact table and JSON preserve the checked and unchecked breakdown.

**mid-c1-dev**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 48 | exact | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| excluding C17/C20/U12 | strict | 48 | pp 0.1 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| excluding C17/C20/U12 | strict | 48 | pp 0.5 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| excluding C17/C20/U12 | strict | 48 | pp 1 | 0 / 0; 2/2 · 2/2 | 11 / 4; 13/17 · 13/15 |
| excluding C17/C20/U12 | strict | 48 | pp 2 | 0 / 2; 0/2 · 0/2 | 11 / 7; 10/17 · 10/15 |
| excluding C17/C20/U12 | strict | 48 | rel 0.001 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| excluding C17/C20/U12 | strict | 48 | rel 0.005 | 0 / 0; 2/2 · 2/2 | 11 / 4; 13/17 · 13/15 |
| excluding C17/C20/U12 | strict | 48 | rel 0.01 | 0 / 0; 2/2 · 2/2 | 11 / 7; 10/17 · 10/15 |
| excluding C17/C20/U12 | strict | 48 | rel 0.02 | 0 / 2; 0/2 · 0/2 | 11 / 10; 7/17 · 7/15 |
| excluding C17/C20/U12 | value only | 48 | exact | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| excluding C17/C20/U12 | value only | 48 | pp 0.1 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| excluding C17/C20/U12 | value only | 48 | pp 0.5 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| excluding C17/C20/U12 | value only | 48 | pp 1 | 0 / 0; 2/2 · 2/2 | 11 / 4; 13/17 · 13/15 |
| excluding C17/C20/U12 | value only | 48 | pp 2 | 0 / 2; 0/2 · 0/2 | 11 / 7; 10/17 · 10/15 |
| excluding C17/C20/U12 | value only | 48 | rel 0.001 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| excluding C17/C20/U12 | value only | 48 | rel 0.005 | 0 / 0; 2/2 · 2/2 | 11 / 4; 13/17 · 13/15 |
| excluding C17/C20/U12 | value only | 48 | rel 0.01 | 0 / 0; 2/2 · 2/2 | 11 / 7; 10/17 · 10/15 |
| excluding C17/C20/U12 | value only | 48 | rel 0.02 | 0 / 2; 0/2 · 0/2 | 11 / 10; 7/17 · 7/15 |
| including C17/C20/U12 | strict | 48 | exact | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| including C17/C20/U12 | strict | 48 | pp 0.1 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| including C17/C20/U12 | strict | 48 | pp 0.5 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| including C17/C20/U12 | strict | 48 | pp 1 | 0 / 0; 2/2 · 2/2 | 11 / 4; 13/17 · 13/15 |
| including C17/C20/U12 | strict | 48 | pp 2 | 0 / 2; 0/2 · 0/2 | 11 / 7; 10/17 · 10/15 |
| including C17/C20/U12 | strict | 48 | rel 0.001 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| including C17/C20/U12 | strict | 48 | rel 0.005 | 0 / 0; 2/2 · 2/2 | 11 / 4; 13/17 · 13/15 |
| including C17/C20/U12 | strict | 48 | rel 0.01 | 0 / 0; 2/2 · 2/2 | 11 / 7; 10/17 · 10/15 |
| including C17/C20/U12 | strict | 48 | rel 0.02 | 0 / 2; 0/2 · 0/2 | 11 / 10; 7/17 · 7/15 |
| including C17/C20/U12 | value only | 48 | exact | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| including C17/C20/U12 | value only | 48 | pp 0.1 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| including C17/C20/U12 | value only | 48 | pp 0.5 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| including C17/C20/U12 | value only | 48 | pp 1 | 0 / 0; 2/2 · 2/2 | 11 / 4; 13/17 · 13/15 |
| including C17/C20/U12 | value only | 48 | pp 2 | 0 / 2; 0/2 · 0/2 | 11 / 7; 10/17 · 10/15 |
| including C17/C20/U12 | value only | 48 | rel 0.001 | 0 / 0; 2/2 · 2/2 | 11 / 2; 15/17 · 15/15 |
| including C17/C20/U12 | value only | 48 | rel 0.005 | 0 / 0; 2/2 · 2/2 | 11 / 4; 13/17 · 13/15 |
| including C17/C20/U12 | value only | 48 | rel 0.01 | 0 / 0; 2/2 · 2/2 | 11 / 7; 10/17 · 10/15 |
| including C17/C20/U12 | value only | 48 | rel 0.02 | 0 / 2; 0/2 · 0/2 | 11 / 10; 7/17 · 7/15 |

**mid-c1-heldout**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 174 | exact | 4 / 0; — · — | 56 / 11; 35/46 · 35/35 |
| excluding C17/C20/U12 | strict | 174 | pp 0.1 | 4 / 0; — · — | 56 / 11; 35/46 · 35/35 |
| excluding C17/C20/U12 | strict | 174 | pp 0.5 | 4 / 0; — · — | 56 / 11; 35/46 · 35/35 |
| excluding C17/C20/U12 | strict | 174 | pp 1 | 4 / 0; — · — | 56 / 14; 32/46 · 32/35 |
| excluding C17/C20/U12 | strict | 174 | pp 2 | 4 / 0; — · — | 56 / 16; 30/46 · 30/35 |
| excluding C17/C20/U12 | strict | 174 | rel 0.001 | 4 / 0; — · — | 56 / 11; 35/46 · 35/35 |
| excluding C17/C20/U12 | strict | 174 | rel 0.005 | 4 / 0; — · — | 56 / 11; 35/46 · 35/35 |
| excluding C17/C20/U12 | strict | 174 | rel 0.01 | 4 / 0; — · — | 56 / 13; 33/46 · 33/35 |
| excluding C17/C20/U12 | strict | 174 | rel 0.02 | 4 / 0; — · — | 56 / 15; 31/46 · 31/35 |
| excluding C17/C20/U12 | value only | 174 | exact | 4 / 0; — · — | 56 / 11; 35/46 · 35/35 |
| excluding C17/C20/U12 | value only | 174 | pp 0.1 | 4 / 0; — · — | 56 / 11; 35/46 · 35/35 |
| excluding C17/C20/U12 | value only | 174 | pp 0.5 | 4 / 0; — · — | 56 / 11; 35/46 · 35/35 |
| excluding C17/C20/U12 | value only | 174 | pp 1 | 4 / 0; — · — | 56 / 14; 32/46 · 32/35 |
| excluding C17/C20/U12 | value only | 174 | pp 2 | 4 / 0; — · — | 56 / 16; 30/46 · 30/35 |
| excluding C17/C20/U12 | value only | 174 | rel 0.001 | 4 / 0; — · — | 56 / 11; 35/46 · 35/35 |
| excluding C17/C20/U12 | value only | 174 | rel 0.005 | 4 / 0; — · — | 56 / 11; 35/46 · 35/35 |
| excluding C17/C20/U12 | value only | 174 | rel 0.01 | 4 / 0; — · — | 56 / 13; 33/46 · 33/35 |
| excluding C17/C20/U12 | value only | 174 | rel 0.02 | 4 / 0; — · — | 56 / 15; 31/46 · 31/35 |
| including C17/C20/U12 | strict | 192 | exact | 4 / 0; 4/4 · 4/4 | 56 / 15; 46/61 · 46/46 |
| including C17/C20/U12 | strict | 192 | pp 0.1 | 4 / 0; 4/4 · 4/4 | 56 / 15; 46/61 · 46/46 |
| including C17/C20/U12 | strict | 192 | pp 0.5 | 4 / 0; 4/4 · 4/4 | 56 / 15; 46/61 · 46/46 |
| including C17/C20/U12 | strict | 192 | pp 1 | 4 / 0; 4/4 · 4/4 | 56 / 18; 43/61 · 43/46 |
| including C17/C20/U12 | strict | 192 | pp 2 | 4 / 0; 4/4 · 4/4 | 56 / 20; 41/61 · 41/46 |
| including C17/C20/U12 | strict | 192 | rel 0.001 | 4 / 0; 4/4 · 4/4 | 56 / 15; 46/61 · 46/46 |
| including C17/C20/U12 | strict | 192 | rel 0.005 | 4 / 2; 2/4 · 2/4 | 56 / 17; 44/61 · 44/46 |
| including C17/C20/U12 | strict | 192 | rel 0.01 | 4 / 2; 2/4 · 2/4 | 56 / 20; 41/61 · 41/46 |
| including C17/C20/U12 | strict | 192 | rel 0.02 | 4 / 4; 0/4 · 0/4 | 56 / 26; 35/61 · 35/46 |
| including C17/C20/U12 | value only | 192 | exact | 4 / 0; 4/4 · 4/4 | 56 / 15; 46/61 · 46/46 |
| including C17/C20/U12 | value only | 192 | pp 0.1 | 4 / 0; 4/4 · 4/4 | 56 / 15; 46/61 · 46/46 |
| including C17/C20/U12 | value only | 192 | pp 0.5 | 4 / 0; 4/4 · 4/4 | 56 / 15; 46/61 · 46/46 |
| including C17/C20/U12 | value only | 192 | pp 1 | 4 / 0; 4/4 · 4/4 | 56 / 18; 43/61 · 43/46 |
| including C17/C20/U12 | value only | 192 | pp 2 | 4 / 0; 4/4 · 4/4 | 56 / 20; 41/61 · 41/46 |
| including C17/C20/U12 | value only | 192 | rel 0.001 | 4 / 0; 4/4 · 4/4 | 56 / 15; 46/61 · 46/46 |
| including C17/C20/U12 | value only | 192 | rel 0.005 | 4 / 2; 2/4 · 2/4 | 56 / 17; 44/61 · 44/46 |
| including C17/C20/U12 | value only | 192 | rel 0.01 | 4 / 2; 2/4 · 2/4 | 56 / 20; 41/61 · 41/46 |
| including C17/C20/U12 | value only | 192 | rel 0.02 | 4 / 4; 0/4 · 0/4 | 56 / 26; 35/61 · 35/46 |

**mid-c2-heldout**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 174 | exact | 42 / 0; 4/4 · 4/4 | 86 / 10; 35/45 · 35/35 |
| excluding C17/C20/U12 | strict | 174 | pp 0.1 | 42 / 0; 4/4 · 4/4 | 86 / 10; 35/45 · 35/35 |
| excluding C17/C20/U12 | strict | 174 | pp 0.5 | 42 / 0; 4/4 · 4/4 | 86 / 11; 34/45 · 34/35 |
| excluding C17/C20/U12 | strict | 174 | pp 1 | 42 / 0; 4/4 · 4/4 | 86 / 14; 31/45 · 31/35 |
| excluding C17/C20/U12 | strict | 174 | pp 2 | 42 / 0; 4/4 · 4/4 | 86 / 16; 29/45 · 29/35 |
| excluding C17/C20/U12 | strict | 174 | rel 0.001 | 42 / 0; 4/4 · 4/4 | 86 / 10; 35/45 · 35/35 |
| excluding C17/C20/U12 | strict | 174 | rel 0.005 | 42 / 0; 4/4 · 4/4 | 86 / 11; 34/45 · 34/35 |
| excluding C17/C20/U12 | strict | 174 | rel 0.01 | 42 / 0; 4/4 · 4/4 | 86 / 13; 32/45 · 32/35 |
| excluding C17/C20/U12 | strict | 174 | rel 0.02 | 42 / 0; 4/4 · 4/4 | 86 / 15; 30/45 · 30/35 |
| excluding C17/C20/U12 | value only | 174 | exact | 42 / 0; 4/4 · 4/4 | 86 / 10; 35/45 · 35/35 |
| excluding C17/C20/U12 | value only | 174 | pp 0.1 | 42 / 0; 4/4 · 4/4 | 86 / 10; 35/45 · 35/35 |
| excluding C17/C20/U12 | value only | 174 | pp 0.5 | 42 / 0; 4/4 · 4/4 | 86 / 11; 34/45 · 34/35 |
| excluding C17/C20/U12 | value only | 174 | pp 1 | 42 / 0; 4/4 · 4/4 | 86 / 14; 31/45 · 31/35 |
| excluding C17/C20/U12 | value only | 174 | pp 2 | 42 / 0; 4/4 · 4/4 | 86 / 16; 29/45 · 29/35 |
| excluding C17/C20/U12 | value only | 174 | rel 0.001 | 42 / 0; 4/4 · 4/4 | 86 / 10; 35/45 · 35/35 |
| excluding C17/C20/U12 | value only | 174 | rel 0.005 | 42 / 0; 4/4 · 4/4 | 86 / 11; 34/45 · 34/35 |
| excluding C17/C20/U12 | value only | 174 | rel 0.01 | 42 / 0; 4/4 · 4/4 | 86 / 13; 32/45 · 32/35 |
| excluding C17/C20/U12 | value only | 174 | rel 0.02 | 42 / 0; 4/4 · 4/4 | 86 / 15; 30/45 · 30/35 |
| including C17/C20/U12 | strict | 192 | exact | 42 / 0; 8/8 · 8/8 | 86 / 14; 46/60 · 46/46 |
| including C17/C20/U12 | strict | 192 | pp 0.1 | 42 / 0; 8/8 · 8/8 | 86 / 14; 46/60 · 46/46 |
| including C17/C20/U12 | strict | 192 | pp 0.5 | 42 / 0; 8/8 · 8/8 | 86 / 15; 45/60 · 45/46 |
| including C17/C20/U12 | strict | 192 | pp 1 | 42 / 0; 8/8 · 8/8 | 86 / 18; 42/60 · 42/46 |
| including C17/C20/U12 | strict | 192 | pp 2 | 42 / 0; 8/8 · 8/8 | 86 / 20; 40/60 · 40/46 |
| including C17/C20/U12 | strict | 192 | rel 0.001 | 42 / 0; 8/8 · 8/8 | 86 / 14; 46/60 · 46/46 |
| including C17/C20/U12 | strict | 192 | rel 0.005 | 42 / 0; 8/8 · 8/8 | 86 / 17; 43/60 · 43/46 |
| including C17/C20/U12 | strict | 192 | rel 0.01 | 42 / 2; 6/8 · 6/8 | 86 / 21; 39/60 · 39/46 |
| including C17/C20/U12 | strict | 192 | rel 0.02 | 42 / 4; 4/8 · 4/8 | 86 / 27; 33/60 · 33/46 |
| including C17/C20/U12 | value only | 192 | exact | 42 / 0; 8/8 · 8/8 | 86 / 14; 46/60 · 46/46 |
| including C17/C20/U12 | value only | 192 | pp 0.1 | 42 / 0; 8/8 · 8/8 | 86 / 14; 46/60 · 46/46 |
| including C17/C20/U12 | value only | 192 | pp 0.5 | 42 / 0; 8/8 · 8/8 | 86 / 15; 45/60 · 45/46 |
| including C17/C20/U12 | value only | 192 | pp 1 | 42 / 0; 8/8 · 8/8 | 86 / 18; 42/60 · 42/46 |
| including C17/C20/U12 | value only | 192 | pp 2 | 42 / 0; 8/8 · 8/8 | 86 / 20; 40/60 · 40/46 |
| including C17/C20/U12 | value only | 192 | rel 0.001 | 42 / 0; 8/8 · 8/8 | 86 / 14; 46/60 · 46/46 |
| including C17/C20/U12 | value only | 192 | rel 0.005 | 42 / 0; 8/8 · 8/8 | 86 / 17; 43/60 · 43/46 |
| including C17/C20/U12 | value only | 192 | rel 0.01 | 42 / 2; 6/8 · 6/8 | 86 / 21; 39/60 · 39/46 |
| including C17/C20/U12 | value only | 192 | rel 0.02 | 42 / 4; 4/8 · 4/8 | 86 / 27; 33/60 · 33/46 |

**mid-c3-heldout**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 174 | exact | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | strict | 174 | pp 0.1 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | strict | 174 | pp 0.5 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | strict | 174 | pp 1 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | strict | 174 | pp 2 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | strict | 174 | rel 0.001 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | strict | 174 | rel 0.005 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | strict | 174 | rel 0.01 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | strict | 174 | rel 0.02 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | value only | 174 | exact | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | value only | 174 | pp 0.1 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | value only | 174 | pp 0.5 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | value only | 174 | pp 1 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | value only | 174 | pp 2 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | value only | 174 | rel 0.001 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | value only | 174 | rel 0.005 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | value only | 174 | rel 0.01 | 174 / 0; — · — | 174 / 0; — · — |
| excluding C17/C20/U12 | value only | 174 | rel 0.02 | 174 / 0; — · — | 174 / 0; — · — |
| including C17/C20/U12 | strict | 192 | exact | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | strict | 192 | pp 0.1 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | strict | 192 | pp 0.5 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | strict | 192 | pp 1 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | strict | 192 | pp 2 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | strict | 192 | rel 0.001 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | strict | 192 | rel 0.005 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | strict | 192 | rel 0.01 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | strict | 192 | rel 0.02 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | value only | 192 | exact | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | value only | 192 | pp 0.1 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | value only | 192 | pp 0.5 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | value only | 192 | pp 1 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | value only | 192 | pp 2 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | value only | 192 | rel 0.001 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | value only | 192 | rel 0.005 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | value only | 192 | rel 0.01 | 188 / 0; — · — | 190 / 0; — · — |
| including C17/C20/U12 | value only | 192 | rel 0.02 | 188 / 0; — · — | 190 / 0; — · — |

**mid-rule-update-c1**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 138 | exact | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | strict | 138 | pp 0.1 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | strict | 138 | pp 0.5 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | strict | 138 | pp 1 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | strict | 138 | pp 2 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | strict | 138 | rel 0.001 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | strict | 138 | rel 0.005 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | strict | 138 | rel 0.01 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | strict | 138 | rel 0.02 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | value only | 138 | exact | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | value only | 138 | pp 0.1 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | value only | 138 | pp 0.5 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | value only | 138 | pp 1 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | value only | 138 | pp 2 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | value only | 138 | rel 0.001 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | value only | 138 | rel 0.005 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | value only | 138 | rel 0.01 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| excluding C17/C20/U12 | value only | 138 | rel 0.02 | 58 / 0; 10/10 · 10/10 | 90 / 0; 15/15 · 15/15 |
| including C17/C20/U12 | strict | 152 | exact | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | strict | 152 | pp 0.1 | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | strict | 152 | pp 0.5 | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | strict | 152 | pp 1 | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | strict | 152 | pp 2 | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | strict | 152 | rel 0.001 | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | strict | 152 | rel 0.005 | 58 / 0; 10/10 · 10/10 | 91 / 6; 20/26 · 20/21 |
| including C17/C20/U12 | strict | 152 | rel 0.01 | 58 / 0; 10/10 · 10/10 | 91 / 6; 20/26 · 20/21 |
| including C17/C20/U12 | strict | 152 | rel 0.02 | 58 / 0; 10/10 · 10/10 | 91 / 9; 17/26 · 17/21 |
| including C17/C20/U12 | value only | 152 | exact | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | value only | 152 | pp 0.1 | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | value only | 152 | pp 0.5 | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | value only | 152 | pp 1 | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | value only | 152 | pp 2 | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | value only | 152 | rel 0.001 | 58 / 0; 10/10 · 10/10 | 91 / 5; 21/26 · 21/21 |
| including C17/C20/U12 | value only | 152 | rel 0.005 | 58 / 0; 10/10 · 10/10 | 91 / 6; 20/26 · 20/21 |
| including C17/C20/U12 | value only | 152 | rel 0.01 | 58 / 0; 10/10 · 10/10 | 91 / 6; 20/26 · 20/21 |
| including C17/C20/U12 | value only | 152 | rel 0.02 | 58 / 0; 10/10 · 10/10 | 91 / 9; 17/26 · 17/21 |

**small-armb-heldout**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 174 | exact | 58 / 22; 18/40 · 18/18 | 91 / 37; 43/80 · 43/43 |
| excluding C17/C20/U12 | strict | 174 | pp 0.1 | 58 / 22; 18/40 · 18/18 | 91 / 40; 40/80 · 40/43 |
| excluding C17/C20/U12 | strict | 174 | pp 0.5 | 58 / 22; 18/40 · 18/18 | 91 / 44; 36/80 · 36/43 |
| excluding C17/C20/U12 | strict | 174 | pp 1 | 58 / 30; 10/40 · 10/18 | 91 / 54; 26/80 · 26/43 |
| excluding C17/C20/U12 | strict | 174 | pp 2 | 58 / 38; 2/40 · 2/18 | 91 / 62; 18/80 · 18/43 |
| excluding C17/C20/U12 | strict | 174 | rel 0.001 | 58 / 22; 18/40 · 18/18 | 91 / 37; 43/80 · 43/43 |
| excluding C17/C20/U12 | strict | 174 | rel 0.005 | 58 / 22; 18/40 · 18/18 | 91 / 39; 41/80 · 41/43 |
| excluding C17/C20/U12 | strict | 174 | rel 0.01 | 58 / 26; 14/40 · 14/18 | 91 / 46; 34/80 · 34/43 |
| excluding C17/C20/U12 | strict | 174 | rel 0.02 | 58 / 38; 2/40 · 2/18 | 91 / 65; 15/80 · 15/43 |
| excluding C17/C20/U12 | value only | 174 | exact | 58 / 22; 18/40 · 18/18 | 91 / 37; 43/80 · 43/43 |
| excluding C17/C20/U12 | value only | 174 | pp 0.1 | 58 / 22; 18/40 · 18/18 | 91 / 40; 40/80 · 40/43 |
| excluding C17/C20/U12 | value only | 174 | pp 0.5 | 58 / 22; 18/40 · 18/18 | 91 / 44; 36/80 · 36/43 |
| excluding C17/C20/U12 | value only | 174 | pp 1 | 58 / 30; 10/40 · 10/18 | 91 / 54; 26/80 · 26/43 |
| excluding C17/C20/U12 | value only | 174 | pp 2 | 58 / 38; 2/40 · 2/18 | 91 / 62; 18/80 · 18/43 |
| excluding C17/C20/U12 | value only | 174 | rel 0.001 | 58 / 22; 18/40 · 18/18 | 91 / 37; 43/80 · 43/43 |
| excluding C17/C20/U12 | value only | 174 | rel 0.005 | 58 / 22; 18/40 · 18/18 | 91 / 39; 41/80 · 41/43 |
| excluding C17/C20/U12 | value only | 174 | rel 0.01 | 58 / 26; 14/40 · 14/18 | 91 / 46; 34/80 · 34/43 |
| excluding C17/C20/U12 | value only | 174 | rel 0.02 | 58 / 38; 2/40 · 2/18 | 91 / 65; 15/80 · 15/43 |
| including C17/C20/U12 | strict | 192 | exact | 74 / 22; 18/40 · 18/18 | 108 / 37; 44/81 · 44/44 |
| including C17/C20/U12 | strict | 192 | pp 0.1 | 74 / 22; 18/40 · 18/18 | 108 / 40; 41/81 · 41/44 |
| including C17/C20/U12 | strict | 192 | pp 0.5 | 74 / 22; 18/40 · 18/18 | 108 / 44; 37/81 · 37/44 |
| including C17/C20/U12 | strict | 192 | pp 1 | 74 / 30; 10/40 · 10/18 | 108 / 54; 27/81 · 27/44 |
| including C17/C20/U12 | strict | 192 | pp 2 | 74 / 38; 2/40 · 2/18 | 108 / 62; 19/81 · 19/44 |
| including C17/C20/U12 | strict | 192 | rel 0.001 | 74 / 22; 18/40 · 18/18 | 108 / 37; 44/81 · 44/44 |
| including C17/C20/U12 | strict | 192 | rel 0.005 | 74 / 22; 18/40 · 18/18 | 108 / 39; 42/81 · 42/44 |
| including C17/C20/U12 | strict | 192 | rel 0.01 | 74 / 26; 14/40 · 14/18 | 108 / 46; 35/81 · 35/44 |
| including C17/C20/U12 | strict | 192 | rel 0.02 | 74 / 38; 2/40 · 2/18 | 108 / 65; 16/81 · 16/44 |
| including C17/C20/U12 | value only | 192 | exact | 74 / 22; 18/40 · 18/18 | 108 / 37; 43/80 · 43/43 |
| including C17/C20/U12 | value only | 192 | pp 0.1 | 74 / 22; 18/40 · 18/18 | 108 / 40; 40/80 · 40/43 |
| including C17/C20/U12 | value only | 192 | pp 0.5 | 74 / 22; 18/40 · 18/18 | 108 / 44; 36/80 · 36/43 |
| including C17/C20/U12 | value only | 192 | pp 1 | 74 / 30; 10/40 · 10/18 | 108 / 54; 26/80 · 26/43 |
| including C17/C20/U12 | value only | 192 | pp 2 | 74 / 38; 2/40 · 2/18 | 108 / 62; 18/80 · 18/43 |
| including C17/C20/U12 | value only | 192 | rel 0.001 | 74 / 22; 18/40 · 18/18 | 108 / 37; 43/80 · 43/43 |
| including C17/C20/U12 | value only | 192 | rel 0.005 | 74 / 22; 18/40 · 18/18 | 108 / 39; 41/80 · 41/43 |
| including C17/C20/U12 | value only | 192 | rel 0.01 | 74 / 26; 14/40 · 14/18 | 108 / 46; 34/80 · 34/43 |
| including C17/C20/U12 | value only | 192 | rel 0.02 | 74 / 38; 2/40 · 2/18 | 108 / 65; 15/80 · 15/43 |

**small-armc-heldout**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 174 | exact | 76 / 2; 2/4 · 2/2 | 122 / 21; 28/49 · 28/28 |
| excluding C17/C20/U12 | strict | 174 | pp 0.1 | 76 / 2; 2/4 · 2/2 | 122 / 22; 27/49 · 27/28 |
| excluding C17/C20/U12 | strict | 174 | pp 0.5 | 76 / 2; 2/4 · 2/2 | 122 / 24; 25/49 · 25/28 |
| excluding C17/C20/U12 | strict | 174 | pp 1 | 76 / 4; 0/4 · 0/2 | 122 / 31; 18/49 · 18/28 |
| excluding C17/C20/U12 | strict | 174 | pp 2 | 76 / 4; 0/4 · 0/2 | 122 / 35; 14/49 · 14/28 |
| excluding C17/C20/U12 | strict | 174 | rel 0.001 | 76 / 2; 2/4 · 2/2 | 122 / 21; 28/49 · 28/28 |
| excluding C17/C20/U12 | strict | 174 | rel 0.005 | 76 / 2; 2/4 · 2/2 | 122 / 22; 27/49 · 27/28 |
| excluding C17/C20/U12 | strict | 174 | rel 0.01 | 76 / 4; 0/4 · 0/2 | 122 / 28; 21/49 · 21/28 |
| excluding C17/C20/U12 | strict | 174 | rel 0.02 | 76 / 4; 0/4 · 0/2 | 122 / 41; 8/49 · 8/28 |
| excluding C17/C20/U12 | value only | 174 | exact | 76 / 2; 2/4 · 2/2 | 122 / 21; 28/49 · 28/28 |
| excluding C17/C20/U12 | value only | 174 | pp 0.1 | 76 / 2; 2/4 · 2/2 | 122 / 22; 27/49 · 27/28 |
| excluding C17/C20/U12 | value only | 174 | pp 0.5 | 76 / 2; 2/4 · 2/2 | 122 / 24; 25/49 · 25/28 |
| excluding C17/C20/U12 | value only | 174 | pp 1 | 76 / 4; 0/4 · 0/2 | 122 / 31; 18/49 · 18/28 |
| excluding C17/C20/U12 | value only | 174 | pp 2 | 76 / 4; 0/4 · 0/2 | 122 / 35; 14/49 · 14/28 |
| excluding C17/C20/U12 | value only | 174 | rel 0.001 | 76 / 2; 2/4 · 2/2 | 122 / 21; 28/49 · 28/28 |
| excluding C17/C20/U12 | value only | 174 | rel 0.005 | 76 / 2; 2/4 · 2/2 | 122 / 22; 27/49 · 27/28 |
| excluding C17/C20/U12 | value only | 174 | rel 0.01 | 76 / 4; 0/4 · 0/2 | 122 / 28; 21/49 · 21/28 |
| excluding C17/C20/U12 | value only | 174 | rel 0.02 | 76 / 4; 0/4 · 0/2 | 122 / 41; 8/49 · 8/28 |
| including C17/C20/U12 | strict | 192 | exact | 94 / 2; 2/4 · 2/2 | 140 / 21; 28/49 · 28/28 |
| including C17/C20/U12 | strict | 192 | pp 0.1 | 94 / 2; 2/4 · 2/2 | 140 / 22; 27/49 · 27/28 |
| including C17/C20/U12 | strict | 192 | pp 0.5 | 94 / 2; 2/4 · 2/2 | 140 / 24; 25/49 · 25/28 |
| including C17/C20/U12 | strict | 192 | pp 1 | 94 / 4; 0/4 · 0/2 | 140 / 31; 18/49 · 18/28 |
| including C17/C20/U12 | strict | 192 | pp 2 | 94 / 4; 0/4 · 0/2 | 140 / 35; 14/49 · 14/28 |
| including C17/C20/U12 | strict | 192 | rel 0.001 | 94 / 2; 2/4 · 2/2 | 140 / 21; 28/49 · 28/28 |
| including C17/C20/U12 | strict | 192 | rel 0.005 | 94 / 2; 2/4 · 2/2 | 140 / 22; 27/49 · 27/28 |
| including C17/C20/U12 | strict | 192 | rel 0.01 | 94 / 4; 0/4 · 0/2 | 140 / 28; 21/49 · 21/28 |
| including C17/C20/U12 | strict | 192 | rel 0.02 | 94 / 4; 0/4 · 0/2 | 140 / 41; 8/49 · 8/28 |
| including C17/C20/U12 | value only | 192 | exact | 94 / 2; 2/4 · 2/2 | 140 / 21; 28/49 · 28/28 |
| including C17/C20/U12 | value only | 192 | pp 0.1 | 94 / 2; 2/4 · 2/2 | 140 / 22; 27/49 · 27/28 |
| including C17/C20/U12 | value only | 192 | pp 0.5 | 94 / 2; 2/4 · 2/2 | 140 / 24; 25/49 · 25/28 |
| including C17/C20/U12 | value only | 192 | pp 1 | 94 / 4; 0/4 · 0/2 | 140 / 31; 18/49 · 18/28 |
| including C17/C20/U12 | value only | 192 | pp 2 | 94 / 4; 0/4 · 0/2 | 140 / 35; 14/49 · 14/28 |
| including C17/C20/U12 | value only | 192 | rel 0.001 | 94 / 2; 2/4 · 2/2 | 140 / 21; 28/49 · 28/28 |
| including C17/C20/U12 | value only | 192 | rel 0.005 | 94 / 2; 2/4 · 2/2 | 140 / 22; 27/49 · 27/28 |
| including C17/C20/U12 | value only | 192 | rel 0.01 | 94 / 4; 0/4 · 0/2 | 140 / 28; 21/49 · 21/28 |
| including C17/C20/U12 | value only | 192 | rel 0.02 | 94 / 4; 0/4 · 0/2 | 140 / 41; 8/49 · 8/28 |

**small-c1-heldout**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 174 | exact | 66 / 22; 58/80 · 58/58 | 74 / 34; 59/93 · 59/59 |
| excluding C17/C20/U12 | strict | 174 | pp 0.1 | 66 / 22; 58/80 · 58/58 | 74 / 34; 59/93 · 59/59 |
| excluding C17/C20/U12 | strict | 174 | pp 0.5 | 66 / 24; 56/80 · 56/58 | 74 / 36; 57/93 · 57/59 |
| excluding C17/C20/U12 | strict | 174 | pp 1 | 66 / 38; 42/80 · 42/58 | 74 / 50; 43/93 · 43/59 |
| excluding C17/C20/U12 | strict | 174 | pp 2 | 66 / 48; 32/80 · 32/58 | 74 / 60; 33/93 · 33/59 |
| excluding C17/C20/U12 | strict | 174 | rel 0.001 | 66 / 22; 58/80 · 58/58 | 74 / 34; 59/93 · 59/59 |
| excluding C17/C20/U12 | strict | 174 | rel 0.005 | 66 / 24; 56/80 · 56/58 | 74 / 36; 57/93 · 57/59 |
| excluding C17/C20/U12 | strict | 174 | rel 0.01 | 66 / 32; 48/80 · 48/58 | 74 / 44; 49/93 · 49/59 |
| excluding C17/C20/U12 | strict | 174 | rel 0.02 | 66 / 46; 34/80 · 34/58 | 74 / 58; 35/93 · 35/59 |
| excluding C17/C20/U12 | value only | 174 | exact | 66 / 22; 58/80 · 58/58 | 74 / 34; 59/93 · 59/59 |
| excluding C17/C20/U12 | value only | 174 | pp 0.1 | 66 / 22; 58/80 · 58/58 | 74 / 34; 59/93 · 59/59 |
| excluding C17/C20/U12 | value only | 174 | pp 0.5 | 66 / 24; 56/80 · 56/58 | 74 / 36; 57/93 · 57/59 |
| excluding C17/C20/U12 | value only | 174 | pp 1 | 66 / 38; 42/80 · 42/58 | 74 / 50; 43/93 · 43/59 |
| excluding C17/C20/U12 | value only | 174 | pp 2 | 66 / 48; 32/80 · 32/58 | 74 / 60; 33/93 · 33/59 |
| excluding C17/C20/U12 | value only | 174 | rel 0.001 | 66 / 22; 58/80 · 58/58 | 74 / 34; 59/93 · 59/59 |
| excluding C17/C20/U12 | value only | 174 | rel 0.005 | 66 / 24; 56/80 · 56/58 | 74 / 36; 57/93 · 57/59 |
| excluding C17/C20/U12 | value only | 174 | rel 0.01 | 66 / 32; 48/80 · 48/58 | 74 / 44; 49/93 · 49/59 |
| excluding C17/C20/U12 | value only | 174 | rel 0.02 | 66 / 46; 34/80 · 34/58 | 74 / 58; 35/93 · 35/59 |
| including C17/C20/U12 | strict | 192 | exact | 76 / 22; 58/80 · 58/58 | 88 / 36; 61/97 · 61/61 |
| including C17/C20/U12 | strict | 192 | pp 0.1 | 76 / 22; 58/80 · 58/58 | 88 / 36; 61/97 · 61/61 |
| including C17/C20/U12 | strict | 192 | pp 0.5 | 76 / 24; 56/80 · 56/58 | 88 / 38; 59/97 · 59/61 |
| including C17/C20/U12 | strict | 192 | pp 1 | 76 / 38; 42/80 · 42/58 | 88 / 52; 45/97 · 45/61 |
| including C17/C20/U12 | strict | 192 | pp 2 | 76 / 48; 32/80 · 32/58 | 88 / 62; 35/97 · 35/61 |
| including C17/C20/U12 | strict | 192 | rel 0.001 | 76 / 22; 58/80 · 58/58 | 88 / 37; 60/97 · 60/61 |
| including C17/C20/U12 | strict | 192 | rel 0.005 | 76 / 24; 56/80 · 56/58 | 88 / 39; 58/97 · 58/61 |
| including C17/C20/U12 | strict | 192 | rel 0.01 | 76 / 32; 48/80 · 48/58 | 88 / 47; 50/97 · 50/61 |
| including C17/C20/U12 | strict | 192 | rel 0.02 | 76 / 46; 34/80 · 34/58 | 88 / 62; 35/97 · 35/61 |
| including C17/C20/U12 | value only | 192 | exact | 76 / 22; 58/80 · 58/58 | 88 / 36; 61/97 · 61/61 |
| including C17/C20/U12 | value only | 192 | pp 0.1 | 76 / 22; 58/80 · 58/58 | 88 / 36; 61/97 · 61/61 |
| including C17/C20/U12 | value only | 192 | pp 0.5 | 76 / 24; 56/80 · 56/58 | 88 / 38; 59/97 · 59/61 |
| including C17/C20/U12 | value only | 192 | pp 1 | 76 / 38; 42/80 · 42/58 | 88 / 52; 45/97 · 45/61 |
| including C17/C20/U12 | value only | 192 | pp 2 | 76 / 48; 32/80 · 32/58 | 88 / 62; 35/97 · 35/61 |
| including C17/C20/U12 | value only | 192 | rel 0.001 | 76 / 22; 58/80 · 58/58 | 88 / 37; 60/97 · 60/61 |
| including C17/C20/U12 | value only | 192 | rel 0.005 | 76 / 24; 56/80 · 56/58 | 88 / 39; 58/97 · 58/61 |
| including C17/C20/U12 | value only | 192 | rel 0.01 | 76 / 32; 48/80 · 48/58 | 88 / 47; 50/97 · 50/61 |
| including C17/C20/U12 | value only | 192 | rel 0.02 | 76 / 46; 34/80 · 34/58 | 88 / 62; 35/97 · 35/61 |

**small-c1-repeat**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 138 | exact | 48 / 26; 38/64 · 38/38 | 57 / 33; 39/72 · 39/39 |
| excluding C17/C20/U12 | strict | 138 | pp 0.1 | 48 / 26; 38/64 · 38/38 | 57 / 33; 39/72 · 39/39 |
| excluding C17/C20/U12 | strict | 138 | pp 0.5 | 48 / 28; 36/64 · 36/38 | 57 / 35; 37/72 · 37/39 |
| excluding C17/C20/U12 | strict | 138 | pp 1 | 48 / 36; 28/64 · 28/38 | 57 / 43; 29/72 · 29/39 |
| excluding C17/C20/U12 | strict | 138 | pp 2 | 48 / 42; 22/64 · 22/38 | 57 / 49; 23/72 · 23/39 |
| excluding C17/C20/U12 | strict | 138 | rel 0.001 | 48 / 26; 38/64 · 38/38 | 57 / 33; 39/72 · 39/39 |
| excluding C17/C20/U12 | strict | 138 | rel 0.005 | 48 / 28; 36/64 · 36/38 | 57 / 35; 37/72 · 37/39 |
| excluding C17/C20/U12 | strict | 138 | rel 0.01 | 48 / 32; 32/64 · 32/38 | 57 / 39; 33/72 · 33/39 |
| excluding C17/C20/U12 | strict | 138 | rel 0.02 | 48 / 42; 22/64 · 22/38 | 57 / 49; 23/72 · 23/39 |
| excluding C17/C20/U12 | value only | 138 | exact | 48 / 26; 38/64 · 38/38 | 57 / 33; 39/72 · 39/39 |
| excluding C17/C20/U12 | value only | 138 | pp 0.1 | 48 / 26; 38/64 · 38/38 | 57 / 33; 39/72 · 39/39 |
| excluding C17/C20/U12 | value only | 138 | pp 0.5 | 48 / 28; 36/64 · 36/38 | 57 / 35; 37/72 · 37/39 |
| excluding C17/C20/U12 | value only | 138 | pp 1 | 48 / 36; 28/64 · 28/38 | 57 / 43; 29/72 · 29/39 |
| excluding C17/C20/U12 | value only | 138 | pp 2 | 48 / 42; 22/64 · 22/38 | 57 / 49; 23/72 · 23/39 |
| excluding C17/C20/U12 | value only | 138 | rel 0.001 | 48 / 26; 38/64 · 38/38 | 57 / 33; 39/72 · 39/39 |
| excluding C17/C20/U12 | value only | 138 | rel 0.005 | 48 / 28; 36/64 · 36/38 | 57 / 35; 37/72 · 37/39 |
| excluding C17/C20/U12 | value only | 138 | rel 0.01 | 48 / 32; 32/64 · 32/38 | 57 / 39; 33/72 · 33/39 |
| excluding C17/C20/U12 | value only | 138 | rel 0.02 | 48 / 42; 22/64 · 22/38 | 57 / 49; 23/72 · 23/39 |
| including C17/C20/U12 | strict | 152 | exact | 56 / 28; 38/66 · 38/38 | 67 / 35; 41/76 · 41/41 |
| including C17/C20/U12 | strict | 152 | pp 0.1 | 56 / 28; 38/66 · 38/38 | 67 / 35; 41/76 · 41/41 |
| including C17/C20/U12 | strict | 152 | pp 0.5 | 56 / 30; 36/66 · 36/38 | 67 / 37; 39/76 · 39/41 |
| including C17/C20/U12 | strict | 152 | pp 1 | 56 / 38; 28/66 · 28/38 | 67 / 45; 31/76 · 31/41 |
| including C17/C20/U12 | strict | 152 | pp 2 | 56 / 44; 22/66 · 22/38 | 67 / 51; 25/76 · 25/41 |
| including C17/C20/U12 | strict | 152 | rel 0.001 | 56 / 28; 38/66 · 38/38 | 67 / 36; 40/76 · 40/41 |
| including C17/C20/U12 | strict | 152 | rel 0.005 | 56 / 30; 36/66 · 36/38 | 67 / 38; 38/76 · 38/41 |
| including C17/C20/U12 | strict | 152 | rel 0.01 | 56 / 34; 32/66 · 32/38 | 67 / 42; 34/76 · 34/41 |
| including C17/C20/U12 | strict | 152 | rel 0.02 | 56 / 44; 22/66 · 22/38 | 67 / 53; 23/76 · 23/41 |
| including C17/C20/U12 | value only | 152 | exact | 56 / 28; 38/66 · 38/38 | 67 / 35; 41/76 · 41/41 |
| including C17/C20/U12 | value only | 152 | pp 0.1 | 56 / 28; 38/66 · 38/38 | 67 / 35; 41/76 · 41/41 |
| including C17/C20/U12 | value only | 152 | pp 0.5 | 56 / 30; 36/66 · 36/38 | 67 / 37; 39/76 · 39/41 |
| including C17/C20/U12 | value only | 152 | pp 1 | 56 / 38; 28/66 · 28/38 | 67 / 45; 31/76 · 31/41 |
| including C17/C20/U12 | value only | 152 | pp 2 | 56 / 44; 22/66 · 22/38 | 67 / 51; 25/76 · 25/41 |
| including C17/C20/U12 | value only | 152 | rel 0.001 | 56 / 28; 38/66 · 38/38 | 67 / 36; 40/76 · 40/41 |
| including C17/C20/U12 | value only | 152 | rel 0.005 | 56 / 30; 36/66 · 36/38 | 67 / 38; 38/76 · 38/41 |
| including C17/C20/U12 | value only | 152 | rel 0.01 | 56 / 34; 32/66 · 32/38 | 67 / 42; 34/76 · 34/41 |
| including C17/C20/U12 | value only | 152 | rel 0.02 | 56 / 44; 22/66 · 22/38 | 67 / 53; 23/76 · 23/41 |

**small-c1-sentences-heldout**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 174 | exact | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | strict | 174 | pp 0.1 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | strict | 174 | pp 0.5 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | strict | 174 | pp 1 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | strict | 174 | pp 2 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | strict | 174 | rel 0.001 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | strict | 174 | rel 0.005 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | strict | 174 | rel 0.01 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | strict | 174 | rel 0.02 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | value only | 174 | exact | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | value only | 174 | pp 0.1 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | value only | 174 | pp 0.5 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | value only | 174 | pp 1 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | value only | 174 | pp 2 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | value only | 174 | rel 0.001 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | value only | 174 | rel 0.005 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | value only | 174 | rel 0.01 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| excluding C17/C20/U12 | value only | 174 | rel 0.02 | 156 / 0; — · — | 163 / 1; 5/6 · 5/5 |
| including C17/C20/U12 | strict | 192 | exact | 172 / 0; — · — | 180 / 1; 6/7 · 6/6 |
| including C17/C20/U12 | strict | 192 | pp 0.1 | 172 / 0; — · — | 180 / 1; 6/7 · 6/6 |
| including C17/C20/U12 | strict | 192 | pp 0.5 | 172 / 0; — · — | 180 / 1; 6/7 · 6/6 |
| including C17/C20/U12 | strict | 192 | pp 1 | 172 / 0; — · — | 180 / 1; 6/7 · 6/6 |
| including C17/C20/U12 | strict | 192 | pp 2 | 172 / 0; — · — | 180 / 1; 6/7 · 6/6 |
| including C17/C20/U12 | strict | 192 | rel 0.001 | 172 / 0; — · — | 180 / 2; 5/7 · 5/6 |
| including C17/C20/U12 | strict | 192 | rel 0.005 | 172 / 0; — · — | 180 / 2; 5/7 · 5/6 |
| including C17/C20/U12 | strict | 192 | rel 0.01 | 172 / 0; — · — | 180 / 2; 5/7 · 5/6 |
| including C17/C20/U12 | strict | 192 | rel 0.02 | 172 / 0; — · — | 180 / 2; 5/7 · 5/6 |
| including C17/C20/U12 | value only | 192 | exact | 172 / 0; — · — | 180 / 1; 6/7 · 6/6 |
| including C17/C20/U12 | value only | 192 | pp 0.1 | 172 / 0; — · — | 180 / 1; 6/7 · 6/6 |
| including C17/C20/U12 | value only | 192 | pp 0.5 | 172 / 0; — · — | 180 / 1; 6/7 · 6/6 |
| including C17/C20/U12 | value only | 192 | pp 1 | 172 / 0; — · — | 180 / 1; 6/7 · 6/6 |
| including C17/C20/U12 | value only | 192 | pp 2 | 172 / 0; — · — | 180 / 1; 6/7 · 6/6 |
| including C17/C20/U12 | value only | 192 | rel 0.001 | 172 / 0; — · — | 180 / 2; 5/7 · 5/6 |
| including C17/C20/U12 | value only | 192 | rel 0.005 | 172 / 0; — · — | 180 / 2; 5/7 · 5/6 |
| including C17/C20/U12 | value only | 192 | rel 0.01 | 172 / 0; — · — | 180 / 2; 5/7 · 5/6 |
| including C17/C20/U12 | value only | 192 | rel 0.02 | 172 / 0; — · — | 180 / 2; 5/7 · 5/6 |

**small-c2-heldout**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 174 | exact | 72 / 28; 32/60 · 32/32 | 85 / 34; 50/84 · 50/50 |
| excluding C17/C20/U12 | strict | 174 | pp 0.1 | 72 / 28; 32/60 · 32/32 | 85 / 34; 50/84 · 50/50 |
| excluding C17/C20/U12 | strict | 174 | pp 0.5 | 72 / 30; 30/60 · 30/32 | 85 / 36; 48/84 · 48/50 |
| excluding C17/C20/U12 | strict | 174 | pp 1 | 72 / 38; 22/60 · 22/32 | 85 / 46; 38/84 · 38/50 |
| excluding C17/C20/U12 | strict | 174 | pp 2 | 72 / 40; 20/60 · 20/32 | 85 / 52; 32/84 · 32/50 |
| excluding C17/C20/U12 | strict | 174 | rel 0.001 | 72 / 28; 32/60 · 32/32 | 85 / 34; 50/84 · 50/50 |
| excluding C17/C20/U12 | strict | 174 | rel 0.005 | 72 / 30; 30/60 · 30/32 | 85 / 36; 48/84 · 48/50 |
| excluding C17/C20/U12 | strict | 174 | rel 0.01 | 72 / 38; 22/60 · 22/32 | 85 / 44; 40/84 · 40/50 |
| excluding C17/C20/U12 | strict | 174 | rel 0.02 | 72 / 38; 22/60 · 22/32 | 85 / 50; 34/84 · 34/50 |
| excluding C17/C20/U12 | value only | 174 | exact | 72 / 28; 32/60 · 32/32 | 85 / 34; 50/84 · 50/50 |
| excluding C17/C20/U12 | value only | 174 | pp 0.1 | 72 / 28; 32/60 · 32/32 | 85 / 34; 50/84 · 50/50 |
| excluding C17/C20/U12 | value only | 174 | pp 0.5 | 72 / 30; 30/60 · 30/32 | 85 / 36; 48/84 · 48/50 |
| excluding C17/C20/U12 | value only | 174 | pp 1 | 72 / 38; 22/60 · 22/32 | 85 / 46; 38/84 · 38/50 |
| excluding C17/C20/U12 | value only | 174 | pp 2 | 72 / 40; 20/60 · 20/32 | 85 / 52; 32/84 · 32/50 |
| excluding C17/C20/U12 | value only | 174 | rel 0.001 | 72 / 28; 32/60 · 32/32 | 85 / 34; 50/84 · 50/50 |
| excluding C17/C20/U12 | value only | 174 | rel 0.005 | 72 / 30; 30/60 · 30/32 | 85 / 36; 48/84 · 48/50 |
| excluding C17/C20/U12 | value only | 174 | rel 0.01 | 72 / 38; 22/60 · 22/32 | 85 / 44; 40/84 · 40/50 |
| excluding C17/C20/U12 | value only | 174 | rel 0.02 | 72 / 38; 22/60 · 22/32 | 85 / 50; 34/84 · 34/50 |
| including C17/C20/U12 | strict | 192 | exact | 74 / 28; 34/62 · 34/34 | 89 / 39; 58/97 · 58/58 |
| including C17/C20/U12 | strict | 192 | pp 0.1 | 74 / 28; 34/62 · 34/34 | 89 / 39; 58/97 · 58/58 |
| including C17/C20/U12 | strict | 192 | pp 0.5 | 74 / 30; 32/62 · 32/34 | 89 / 41; 56/97 · 56/58 |
| including C17/C20/U12 | strict | 192 | pp 1 | 74 / 38; 24/62 · 24/34 | 89 / 51; 46/97 · 46/58 |
| including C17/C20/U12 | strict | 192 | pp 2 | 74 / 40; 22/62 · 22/34 | 89 / 57; 40/97 · 40/58 |
| including C17/C20/U12 | strict | 192 | rel 0.001 | 74 / 28; 34/62 · 34/34 | 89 / 39; 58/97 · 58/58 |
| including C17/C20/U12 | strict | 192 | rel 0.005 | 74 / 30; 32/62 · 32/34 | 89 / 43; 54/97 · 54/58 |
| including C17/C20/U12 | strict | 192 | rel 0.01 | 74 / 40; 22/62 · 22/34 | 89 / 53; 44/97 · 44/58 |
| including C17/C20/U12 | strict | 192 | rel 0.02 | 74 / 40; 22/62 · 22/34 | 89 / 61; 36/97 · 36/58 |
| including C17/C20/U12 | value only | 192 | exact | 74 / 28; 34/62 · 34/34 | 89 / 39; 58/97 · 58/58 |
| including C17/C20/U12 | value only | 192 | pp 0.1 | 74 / 28; 34/62 · 34/34 | 89 / 39; 58/97 · 58/58 |
| including C17/C20/U12 | value only | 192 | pp 0.5 | 74 / 30; 32/62 · 32/34 | 89 / 41; 56/97 · 56/58 |
| including C17/C20/U12 | value only | 192 | pp 1 | 74 / 38; 24/62 · 24/34 | 89 / 51; 46/97 · 46/58 |
| including C17/C20/U12 | value only | 192 | pp 2 | 74 / 40; 22/62 · 22/34 | 89 / 57; 40/97 · 40/58 |
| including C17/C20/U12 | value only | 192 | rel 0.001 | 74 / 28; 34/62 · 34/34 | 89 / 39; 58/97 · 58/58 |
| including C17/C20/U12 | value only | 192 | rel 0.005 | 74 / 30; 32/62 · 32/34 | 89 / 43; 54/97 · 54/58 |
| including C17/C20/U12 | value only | 192 | rel 0.01 | 74 / 40; 22/62 · 22/34 | 89 / 53; 44/97 · 44/58 |
| including C17/C20/U12 | value only | 192 | rel 0.02 | 74 / 40; 22/62 · 22/34 | 89 / 61; 36/97 · 36/58 |

**small-c3-heldout**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 174 | exact | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | strict | 174 | pp 0.1 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | strict | 174 | pp 0.5 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | strict | 174 | pp 1 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | strict | 174 | pp 2 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | strict | 174 | rel 0.001 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | strict | 174 | rel 0.005 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | strict | 174 | rel 0.01 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | strict | 174 | rel 0.02 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | value only | 174 | exact | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | value only | 174 | pp 0.1 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | value only | 174 | pp 0.5 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | value only | 174 | pp 1 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | value only | 174 | pp 2 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | value only | 174 | rel 0.001 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | value only | 174 | rel 0.005 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | value only | 174 | rel 0.01 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| excluding C17/C20/U12 | value only | 174 | rel 0.02 | 154 / 0; 2/2 · 2/2 | 162 / 1; 7/8 · 7/7 |
| including C17/C20/U12 | strict | 192 | exact | 170 / 0; 2/2 · 2/2 | 179 / 1; 8/9 · 8/8 |
| including C17/C20/U12 | strict | 192 | pp 0.1 | 170 / 0; 2/2 · 2/2 | 179 / 1; 8/9 · 8/8 |
| including C17/C20/U12 | strict | 192 | pp 0.5 | 170 / 0; 2/2 · 2/2 | 179 / 1; 8/9 · 8/8 |
| including C17/C20/U12 | strict | 192 | pp 1 | 170 / 0; 2/2 · 2/2 | 179 / 1; 8/9 · 8/8 |
| including C17/C20/U12 | strict | 192 | pp 2 | 170 / 0; 2/2 · 2/2 | 179 / 1; 8/9 · 8/8 |
| including C17/C20/U12 | strict | 192 | rel 0.001 | 170 / 0; 2/2 · 2/2 | 179 / 2; 7/9 · 7/8 |
| including C17/C20/U12 | strict | 192 | rel 0.005 | 170 / 0; 2/2 · 2/2 | 179 / 2; 7/9 · 7/8 |
| including C17/C20/U12 | strict | 192 | rel 0.01 | 170 / 0; 2/2 · 2/2 | 179 / 2; 7/9 · 7/8 |
| including C17/C20/U12 | strict | 192 | rel 0.02 | 170 / 0; 2/2 · 2/2 | 179 / 2; 7/9 · 7/8 |
| including C17/C20/U12 | value only | 192 | exact | 170 / 0; 2/2 · 2/2 | 179 / 1; 8/9 · 8/8 |
| including C17/C20/U12 | value only | 192 | pp 0.1 | 170 / 0; 2/2 · 2/2 | 179 / 1; 8/9 · 8/8 |
| including C17/C20/U12 | value only | 192 | pp 0.5 | 170 / 0; 2/2 · 2/2 | 179 / 1; 8/9 · 8/8 |
| including C17/C20/U12 | value only | 192 | pp 1 | 170 / 0; 2/2 · 2/2 | 179 / 1; 8/9 · 8/8 |
| including C17/C20/U12 | value only | 192 | pp 2 | 170 / 0; 2/2 · 2/2 | 179 / 1; 8/9 · 8/8 |
| including C17/C20/U12 | value only | 192 | rel 0.001 | 170 / 0; 2/2 · 2/2 | 179 / 2; 7/9 · 7/8 |
| including C17/C20/U12 | value only | 192 | rel 0.005 | 170 / 0; 2/2 · 2/2 | 179 / 2; 7/9 · 7/8 |
| including C17/C20/U12 | value only | 192 | rel 0.01 | 170 / 0; 2/2 · 2/2 | 179 / 2; 7/9 · 7/8 |
| including C17/C20/U12 | value only | 192 | rel 0.02 | 170 / 0; 2/2 · 2/2 | 179 / 2; 7/9 · 7/8 |

**small-rule-update-c1**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 138 | exact | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | strict | 138 | pp 0.1 | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | strict | 138 | pp 0.5 | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | strict | 138 | pp 1 | 106 / 0; 16/16 · 16/16 | 113 / 4; 16/20 · 16/17 |
| excluding C17/C20/U12 | strict | 138 | pp 2 | 106 / 0; 16/16 · 16/16 | 113 / 4; 16/20 · 16/17 |
| excluding C17/C20/U12 | strict | 138 | rel 0.001 | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | strict | 138 | rel 0.005 | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | strict | 138 | rel 0.01 | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | strict | 138 | rel 0.02 | 106 / 0; 16/16 · 16/16 | 113 / 4; 16/20 · 16/17 |
| excluding C17/C20/U12 | value only | 138 | exact | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | value only | 138 | pp 0.1 | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | value only | 138 | pp 0.5 | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | value only | 138 | pp 1 | 106 / 0; 16/16 · 16/16 | 113 / 4; 16/20 · 16/17 |
| excluding C17/C20/U12 | value only | 138 | pp 2 | 106 / 0; 16/16 · 16/16 | 113 / 4; 16/20 · 16/17 |
| excluding C17/C20/U12 | value only | 138 | rel 0.001 | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | value only | 138 | rel 0.005 | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | value only | 138 | rel 0.01 | 106 / 0; 16/16 · 16/16 | 113 / 3; 17/20 · 17/17 |
| excluding C17/C20/U12 | value only | 138 | rel 0.02 | 106 / 0; 16/16 · 16/16 | 113 / 4; 16/20 · 16/17 |
| including C17/C20/U12 | strict | 152 | exact | 116 / 0; 16/16 · 16/16 | 125 / 3; 19/22 · 19/19 |
| including C17/C20/U12 | strict | 152 | pp 0.1 | 116 / 0; 16/16 · 16/16 | 125 / 3; 19/22 · 19/19 |
| including C17/C20/U12 | strict | 152 | pp 0.5 | 116 / 0; 16/16 · 16/16 | 125 / 3; 19/22 · 19/19 |
| including C17/C20/U12 | strict | 152 | pp 1 | 116 / 0; 16/16 · 16/16 | 125 / 4; 18/22 · 18/19 |
| including C17/C20/U12 | strict | 152 | pp 2 | 116 / 0; 16/16 · 16/16 | 125 / 4; 18/22 · 18/19 |
| including C17/C20/U12 | strict | 152 | rel 0.001 | 116 / 0; 16/16 · 16/16 | 125 / 4; 18/22 · 18/19 |
| including C17/C20/U12 | strict | 152 | rel 0.005 | 116 / 0; 16/16 · 16/16 | 125 / 4; 18/22 · 18/19 |
| including C17/C20/U12 | strict | 152 | rel 0.01 | 116 / 0; 16/16 · 16/16 | 125 / 4; 18/22 · 18/19 |
| including C17/C20/U12 | strict | 152 | rel 0.02 | 116 / 0; 16/16 · 16/16 | 125 / 5; 17/22 · 17/19 |
| including C17/C20/U12 | value only | 152 | exact | 116 / 0; 16/16 · 16/16 | 125 / 3; 18/21 · 18/18 |
| including C17/C20/U12 | value only | 152 | pp 0.1 | 116 / 0; 16/16 · 16/16 | 125 / 3; 18/21 · 18/18 |
| including C17/C20/U12 | value only | 152 | pp 0.5 | 116 / 0; 16/16 · 16/16 | 125 / 3; 18/21 · 18/18 |
| including C17/C20/U12 | value only | 152 | pp 1 | 116 / 0; 16/16 · 16/16 | 125 / 4; 17/21 · 17/18 |
| including C17/C20/U12 | value only | 152 | pp 2 | 116 / 0; 16/16 · 16/16 | 125 / 4; 17/21 · 17/18 |
| including C17/C20/U12 | value only | 152 | rel 0.001 | 116 / 0; 16/16 · 16/16 | 125 / 4; 17/21 · 17/18 |
| including C17/C20/U12 | value only | 152 | rel 0.005 | 116 / 0; 16/16 · 16/16 | 125 / 4; 17/21 · 17/18 |
| including C17/C20/U12 | value only | 152 | rel 0.01 | 116 / 0; 16/16 · 16/16 | 125 / 4; 17/21 · 17/18 |
| including C17/C20/U12 | value only | 152 | rel 0.02 | 116 / 0; 16/16 · 16/16 | 125 / 5; 16/21 · 16/18 |

**small-rule-update-c2**

| Cohort | Score | Model answers | Tolerance | close_only | agreement_close |
| --- | --- | --- | --- | --- | --- |
| excluding C17/C20/U12 | strict | 138 | exact | 74 / 4; 24/28 · 24/24 | 90 / 18; 28/46 · 28/28 |
| excluding C17/C20/U12 | strict | 138 | pp 0.1 | 74 / 4; 24/28 · 24/24 | 90 / 18; 28/46 · 28/28 |
| excluding C17/C20/U12 | strict | 138 | pp 0.5 | 74 / 4; 24/28 · 24/24 | 90 / 18; 28/46 · 28/28 |
| excluding C17/C20/U12 | strict | 138 | pp 1 | 74 / 6; 22/28 · 22/24 | 90 / 23; 23/46 · 23/28 |
| excluding C17/C20/U12 | strict | 138 | pp 2 | 74 / 6; 22/28 · 22/24 | 90 / 23; 23/46 · 23/28 |
| excluding C17/C20/U12 | strict | 138 | rel 0.001 | 74 / 4; 24/28 · 24/24 | 90 / 18; 28/46 · 28/28 |
| excluding C17/C20/U12 | strict | 138 | rel 0.005 | 74 / 4; 24/28 · 24/24 | 90 / 18; 28/46 · 28/28 |
| excluding C17/C20/U12 | strict | 138 | rel 0.01 | 74 / 6; 22/28 · 22/24 | 90 / 21; 25/46 · 25/28 |
| excluding C17/C20/U12 | strict | 138 | rel 0.02 | 74 / 6; 22/28 · 22/24 | 90 / 23; 23/46 · 23/28 |
| excluding C17/C20/U12 | value only | 138 | exact | 74 / 4; 24/28 · 24/24 | 90 / 18; 28/46 · 28/28 |
| excluding C17/C20/U12 | value only | 138 | pp 0.1 | 74 / 4; 24/28 · 24/24 | 90 / 18; 28/46 · 28/28 |
| excluding C17/C20/U12 | value only | 138 | pp 0.5 | 74 / 4; 24/28 · 24/24 | 90 / 18; 28/46 · 28/28 |
| excluding C17/C20/U12 | value only | 138 | pp 1 | 74 / 6; 22/28 · 22/24 | 90 / 23; 23/46 · 23/28 |
| excluding C17/C20/U12 | value only | 138 | pp 2 | 74 / 6; 22/28 · 22/24 | 90 / 23; 23/46 · 23/28 |
| excluding C17/C20/U12 | value only | 138 | rel 0.001 | 74 / 4; 24/28 · 24/24 | 90 / 18; 28/46 · 28/28 |
| excluding C17/C20/U12 | value only | 138 | rel 0.005 | 74 / 4; 24/28 · 24/24 | 90 / 18; 28/46 · 28/28 |
| excluding C17/C20/U12 | value only | 138 | rel 0.01 | 74 / 6; 22/28 · 22/24 | 90 / 21; 25/46 · 25/28 |
| excluding C17/C20/U12 | value only | 138 | rel 0.02 | 74 / 6; 22/28 · 22/24 | 90 / 23; 23/46 · 23/28 |
| including C17/C20/U12 | strict | 152 | exact | 76 / 4; 26/30 · 26/26 | 95 / 21; 34/55 · 34/34 |
| including C17/C20/U12 | strict | 152 | pp 0.1 | 76 / 4; 26/30 · 26/26 | 95 / 21; 34/55 · 34/34 |
| including C17/C20/U12 | strict | 152 | pp 0.5 | 76 / 4; 26/30 · 26/26 | 95 / 21; 34/55 · 34/34 |
| including C17/C20/U12 | strict | 152 | pp 1 | 76 / 6; 24/30 · 24/26 | 95 / 26; 29/55 · 29/34 |
| including C17/C20/U12 | strict | 152 | pp 2 | 76 / 6; 24/30 · 24/26 | 95 / 26; 29/55 · 29/34 |
| including C17/C20/U12 | strict | 152 | rel 0.001 | 76 / 4; 26/30 · 26/26 | 95 / 21; 34/55 · 34/34 |
| including C17/C20/U12 | strict | 152 | rel 0.005 | 76 / 4; 26/30 · 26/26 | 95 / 23; 32/55 · 32/34 |
| including C17/C20/U12 | strict | 152 | rel 0.01 | 76 / 6; 24/30 · 24/26 | 95 / 26; 29/55 · 29/34 |
| including C17/C20/U12 | strict | 152 | rel 0.02 | 76 / 8; 22/30 · 22/26 | 95 / 31; 24/55 · 24/34 |
| including C17/C20/U12 | value only | 152 | exact | 76 / 4; 26/30 · 26/26 | 95 / 21; 34/55 · 34/34 |
| including C17/C20/U12 | value only | 152 | pp 0.1 | 76 / 4; 26/30 · 26/26 | 95 / 21; 34/55 · 34/34 |
| including C17/C20/U12 | value only | 152 | pp 0.5 | 76 / 4; 26/30 · 26/26 | 95 / 21; 34/55 · 34/34 |
| including C17/C20/U12 | value only | 152 | pp 1 | 76 / 6; 24/30 · 24/26 | 95 / 26; 29/55 · 29/34 |
| including C17/C20/U12 | value only | 152 | pp 2 | 76 / 6; 24/30 · 24/26 | 95 / 26; 29/55 · 29/34 |
| including C17/C20/U12 | value only | 152 | rel 0.001 | 76 / 4; 26/30 · 26/26 | 95 / 21; 34/55 · 34/34 |
| including C17/C20/U12 | value only | 152 | rel 0.005 | 76 / 4; 26/30 · 26/26 | 95 / 23; 32/55 · 32/34 |
| including C17/C20/U12 | value only | 152 | rel 0.01 | 76 / 6; 24/30 · 24/26 | 95 / 26; 29/55 · 29/34 |
| including C17/C20/U12 | value only | 152 | rel 0.02 | 76 / 8; 22/30 · 22/26 | 95 / 31; 24/55 · 24/34 |

### Exploratory percentage-point replay audit

The frozen gate widens percentage-point tolerance only for metric names ending in `_pct`. A declaration such as `cause_pct:nas` stays on exact. The table gives additional strict wrong / correct model answers that would be released by treating those declarations as percentages. Each cell shows close-only and agreement + close. The original replay is preserved above.

| Run | pp 0.1 | pp 0.5 | pp 1 | pp 2 |
| --- | --- | --- | --- | --- |
| mid-c1-dev | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 |
| mid-c1-heldout | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 0 / 0 · 2 / 0 | 0 / 0 · 3 / 0 |
| mid-c2-heldout | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 0 / 0 · 2 / 0 | 2 / 0 · 4 / 0 |
| mid-c3-heldout | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 |
| mid-rule-update-c1 | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 0 / 0 · 1 / 0 | 0 / 0 · 2 / 0 |
| small-armb-heldout | 0 / 0 · 1 / 0 | 0 / 0 · 6 / 0 | 0 / 0 · 6 / 0 | 0 / 0 · 6 / 0 |
| small-armc-heldout | 0 / 0 · 1 / 0 | 0 / 0 · 4 / 0 | 0 / 0 · 4 / 0 | 0 / 0 · 4 / 0 |
| small-c1-heldout | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 4 / 0 · 4 / 0 | 6 / 0 · 6 / 0 |
| small-c1-repeat | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 2 / 0 · 2 / 0 | 4 / 0 · 4 / 0 |
| small-c1-sentences-heldout | 0 / 0 · 0 / 0 | 0 / 0 · 2 / 0 | 0 / 0 · 2 / 0 | 0 / 0 · 2 / 0 |
| small-c2-heldout | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 2 / 0 · 3 / 0 | 2 / 0 · 5 / 0 |
| small-c3-heldout | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 0 / 0 · 1 / 0 | 0 / 0 · 1 / 0 |
| small-rule-update-c1 | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 2 / 0 · 2 / 0 | 4 / 0 · 4 / 0 |
| small-rule-update-c2 | 0 / 0 · 0 / 0 | 0 / 0 · 0 / 0 | 2 / 0 · 2 / 0 | 4 / 0 · 4 / 0 |

## Documentation and reconciled rules

Basic delivery uses all assigned questions as its denominator. Brackets show Wilson 95% intervals. Each McNemar comparison matches the same question within one model, counts all noncorrect outcomes as incorrect and uses a two-sided exact p-value for description. Questions sharing families may be correlated.

### small pair

**including C17/C20/U12**

| Condition | Model | Score | Correct | Wrong | Intent-only mismatch |
| --- | --- | --- | --- | --- | --- |
| c1 | claude-haiku-5-5 | strict | 43/96 [35.2%–54.7%] | 49/96 [41.2%–60.8%] | 0/96 [0.0%–3.8%] |
| c1 | claude-haiku-5-5 | value only | 43/96 [35.2%–54.7%] | 49/96 [41.2%–60.8%] | 0/96 [0.0%–3.8%] |
| c1 | gpt-6-luna | strict | 45/96 [37.2%–56.8%] | 48/96 [40.2%–59.8%] | 0/96 [0.0%–3.8%] |
| c1 | gpt-6-luna | value only | 45/96 [37.2%–56.8%] | 48/96 [40.2%–59.8%] | 0/96 [0.0%–3.8%] |
| c2 | claude-haiku-5-5 | strict | 46/96 [38.2%–57.8%] | 47/96 [39.2%–58.8%] | 0/96 [0.0%–3.8%] |
| c2 | claude-haiku-5-5 | value only | 46/96 [38.2%–57.8%] | 47/96 [39.2%–58.8%] | 0/96 [0.0%–3.8%] |
| c2 | gpt-6-luna | strict | 43/96 [35.2%–54.7%] | 50/96 [42.2%–61.8%] | 0/96 [0.0%–3.8%] |
| c2 | gpt-6-luna | value only | 43/96 [35.2%–54.7%] | 50/96 [42.2%–61.8%] | 0/96 [0.0%–3.8%] |
| c3 | claude-haiku-5-5 | strict | 88/96 [84.4%–95.7%] | 5/96 [2.2%–11.6%] | 0/96 [0.0%–3.8%] |
| c3 | claude-haiku-5-5 | value only | 88/96 [84.4%–95.7%] | 5/96 [2.2%–11.6%] | 0/96 [0.0%–3.8%] |
| c3 | gpt-6-luna | strict | 91/96 [88.4%–97.8%] | 4/96 [1.6%–10.2%] | 0/96 [0.0%–3.8%] |
| c3 | gpt-6-luna | value only | 91/96 [88.4%–97.8%] | 4/96 [1.6%–10.2%] | 0/96 [0.0%–3.8%] |
| c1_sentences | claude-haiku-5-5 | strict | 89/96 [85.7%–96.4%] | 3/96 [1.1%–8.8%] | 0/96 [0.0%–3.8%] |
| c1_sentences | claude-haiku-5-5 | value only | 89/96 [85.7%–96.4%] | 3/96 [1.1%–8.8%] | 0/96 [0.0%–3.8%] |
| c1_sentences | gpt-6-luna | strict | 91/96 [88.4%–97.8%] | 4/96 [1.6%–10.2%] | 0/96 [0.0%–3.8%] |
| c1_sentences | gpt-6-luna | value only | 91/96 [88.4%–97.8%] | 4/96 [1.6%–10.2%] | 0/96 [0.0%–3.8%] |

| Comparison | Model | Score | n | Incorrect → correct | Correct → incorrect | Descriptive exact p |
| --- | --- | --- | --- | --- | --- | --- |
| c1 -> c2 | claude-haiku-5-5 | strict | 96 | 10 | 7 | 0.6291 |
| c1 -> c2 | claude-haiku-5-5 | value only | 96 | 10 | 7 | 0.6291 |
| c1 -> c2 | gpt-6-luna | strict | 96 | 6 | 8 | 0.7905 |
| c1 -> c2 | gpt-6-luna | value only | 96 | 6 | 8 | 0.7905 |
| c1 -> c3 | claude-haiku-5-5 | strict | 96 | 46 | 1 | 6.821e-13 |
| c1 -> c3 | claude-haiku-5-5 | value only | 96 | 46 | 1 | 6.821e-13 |
| c1 -> c3 | gpt-6-luna | strict | 96 | 46 | 0 | 2.842e-14 |
| c1 -> c3 | gpt-6-luna | value only | 96 | 46 | 0 | 2.842e-14 |
| c1 -> c1_sentences | claude-haiku-5-5 | strict | 96 | 46 | 0 | 2.842e-14 |
| c1 -> c1_sentences | claude-haiku-5-5 | value only | 96 | 46 | 0 | 2.842e-14 |
| c1 -> c1_sentences | gpt-6-luna | strict | 96 | 46 | 0 | 2.842e-14 |
| c1 -> c1_sentences | gpt-6-luna | value only | 96 | 46 | 0 | 2.842e-14 |
| c2 -> c3 | claude-haiku-5-5 | strict | 96 | 45 | 3 | 1.313e-10 |
| c2 -> c3 | claude-haiku-5-5 | value only | 96 | 45 | 3 | 1.313e-10 |
| c2 -> c3 | gpt-6-luna | strict | 96 | 50 | 2 | 6.124e-13 |
| c2 -> c3 | gpt-6-luna | value only | 96 | 50 | 2 | 6.124e-13 |
| c2 -> c1_sentences | claude-haiku-5-5 | strict | 96 | 45 | 2 | 1.604e-11 |
| c2 -> c1_sentences | claude-haiku-5-5 | value only | 96 | 45 | 2 | 1.604e-11 |
| c2 -> c1_sentences | gpt-6-luna | strict | 96 | 50 | 2 | 6.124e-13 |
| c2 -> c1_sentences | gpt-6-luna | value only | 96 | 50 | 2 | 6.124e-13 |
| c3 -> c1_sentences | claude-haiku-5-5 | strict | 96 | 5 | 4 | 1 |
| c3 -> c1_sentences | claude-haiku-5-5 | value only | 96 | 5 | 4 | 1 |
| c3 -> c1_sentences | gpt-6-luna | strict | 96 | 3 | 3 | 1 |
| c3 -> c1_sentences | gpt-6-luna | value only | 96 | 3 | 3 | 1 |

**excluding C17/C20/U12**

| Condition | Model | Score | Correct | Wrong | Intent-only mismatch |
| --- | --- | --- | --- | --- | --- |
| c1 | claude-haiku-5-5 | strict | 36/87 [31.6%–51.9%] | 47/87 [43.6%–64.1%] | 0/87 [0.0%–4.2%] |
| c1 | claude-haiku-5-5 | value only | 36/87 [31.6%–51.9%] | 47/87 [43.6%–64.1%] | 0/87 [0.0%–4.2%] |
| c1 | gpt-6-luna | strict | 38/87 [33.7%–54.1%] | 46/87 [42.5%–63.0%] | 0/87 [0.0%–4.2%] |
| c1 | gpt-6-luna | value only | 38/87 [33.7%–54.1%] | 46/87 [42.5%–63.0%] | 0/87 [0.0%–4.2%] |
| c2 | claude-haiku-5-5 | strict | 44/87 [40.3%–60.8%] | 41/87 [37.0%–57.5%] | 0/87 [0.0%–4.2%] |
| c2 | claude-haiku-5-5 | value only | 44/87 [40.3%–60.8%] | 41/87 [37.0%–57.5%] | 0/87 [0.0%–4.2%] |
| c2 | gpt-6-luna | strict | 41/87 [37.0%–57.5%] | 43/87 [39.2%–59.7%] | 0/87 [0.0%–4.2%] |
| c2 | gpt-6-luna | value only | 41/87 [37.0%–57.5%] | 43/87 [39.2%–59.7%] | 0/87 [0.0%–4.2%] |
| c3 | claude-haiku-5-5 | strict | 79/87 [82.9%–95.3%] | 5/87 [2.5%–12.8%] | 0/87 [0.0%–4.2%] |
| c3 | claude-haiku-5-5 | value only | 79/87 [82.9%–95.3%] | 5/87 [2.5%–12.8%] | 0/87 [0.0%–4.2%] |
| c3 | gpt-6-luna | strict | 83/87 [88.8%–98.2%] | 3/87 [1.2%–9.7%] | 0/87 [0.0%–4.2%] |
| c3 | gpt-6-luna | value only | 83/87 [88.8%–98.2%] | 3/87 [1.2%–9.7%] | 0/87 [0.0%–4.2%] |
| c1_sentences | claude-haiku-5-5 | strict | 80/87 [84.3%–96.0%] | 3/87 [1.2%–9.7%] | 0/87 [0.0%–4.2%] |
| c1_sentences | claude-haiku-5-5 | value only | 80/87 [84.3%–96.0%] | 3/87 [1.2%–9.7%] | 0/87 [0.0%–4.2%] |
| c1_sentences | gpt-6-luna | strict | 83/87 [88.8%–98.2%] | 3/87 [1.2%–9.7%] | 0/87 [0.0%–4.2%] |
| c1_sentences | gpt-6-luna | value only | 83/87 [88.8%–98.2%] | 3/87 [1.2%–9.7%] | 0/87 [0.0%–4.2%] |

| Comparison | Model | Score | n | Incorrect → correct | Correct → incorrect | Descriptive exact p |
| --- | --- | --- | --- | --- | --- | --- |
| c1 -> c2 | claude-haiku-5-5 | strict | 87 | 10 | 2 | 0.03857 |
| c1 -> c2 | claude-haiku-5-5 | value only | 87 | 10 | 2 | 0.03857 |
| c1 -> c2 | gpt-6-luna | strict | 87 | 5 | 2 | 0.4531 |
| c1 -> c2 | gpt-6-luna | value only | 87 | 5 | 2 | 0.4531 |
| c1 -> c3 | claude-haiku-5-5 | strict | 87 | 44 | 1 | 2.615e-12 |
| c1 -> c3 | claude-haiku-5-5 | value only | 87 | 44 | 1 | 2.615e-12 |
| c1 -> c3 | gpt-6-luna | strict | 87 | 45 | 0 | 5.684e-14 |
| c1 -> c3 | gpt-6-luna | value only | 87 | 45 | 0 | 5.684e-14 |
| c1 -> c1_sentences | claude-haiku-5-5 | strict | 87 | 44 | 0 | 1.137e-13 |
| c1 -> c1_sentences | claude-haiku-5-5 | value only | 87 | 44 | 0 | 1.137e-13 |
| c1 -> c1_sentences | gpt-6-luna | strict | 87 | 45 | 0 | 5.684e-14 |
| c1 -> c1_sentences | gpt-6-luna | value only | 87 | 45 | 0 | 5.684e-14 |
| c2 -> c3 | claude-haiku-5-5 | strict | 87 | 38 | 3 | 1.048e-08 |
| c2 -> c3 | claude-haiku-5-5 | value only | 87 | 38 | 3 | 1.048e-08 |
| c2 -> c3 | gpt-6-luna | strict | 87 | 43 | 1 | 5.116e-12 |
| c2 -> c3 | gpt-6-luna | value only | 87 | 43 | 1 | 5.116e-12 |
| c2 -> c1_sentences | claude-haiku-5-5 | strict | 87 | 38 | 2 | 1.493e-09 |
| c2 -> c1_sentences | claude-haiku-5-5 | value only | 87 | 38 | 2 | 1.493e-09 |
| c2 -> c1_sentences | gpt-6-luna | strict | 87 | 43 | 1 | 5.116e-12 |
| c2 -> c1_sentences | gpt-6-luna | value only | 87 | 43 | 1 | 5.116e-12 |
| c3 -> c1_sentences | claude-haiku-5-5 | strict | 87 | 5 | 4 | 1 |
| c3 -> c1_sentences | claude-haiku-5-5 | value only | 87 | 5 | 4 | 1 |
| c3 -> c1_sentences | gpt-6-luna | strict | 87 | 3 | 3 | 1 |
| c3 -> c1_sentences | gpt-6-luna | value only | 87 | 3 | 3 | 1 |

### mid pair

**including C17/C20/U12**

| Condition | Model | Score | Correct | Wrong | Intent-only mismatch |
| --- | --- | --- | --- | --- | --- |
| c1 | claude-sonnet-5-5 | strict | 54/96 [46.3%–65.7%] | 40/96 [32.3%–51.7%] | 0/96 [0.0%–3.8%] |
| c1 | claude-sonnet-5-5 | value only | 54/96 [46.3%–65.7%] | 40/96 [32.3%–51.7%] | 0/96 [0.0%–3.8%] |
| c1 | gpt-6-sol | strict | 2/96 [0.6%–7.3%] | 21/96 [14.8%–31.1%] | 0/96 [0.0%–3.8%] |
| c1 | gpt-6-sol | value only | 2/96 [0.6%–7.3%] | 21/96 [14.8%–31.1%] | 0/96 [0.0%–3.8%] |
| c2 | claude-sonnet-5-5 | strict | 55/96 [47.3%–66.7%] | 39/96 [31.3%–50.6%] | 0/96 [0.0%–3.8%] |
| c2 | claude-sonnet-5-5 | value only | 55/96 [47.3%–66.7%] | 39/96 [31.3%–50.6%] | 0/96 [0.0%–3.8%] |
| c2 | gpt-6-sol | strict | 31/96 [23.8%–42.2%] | 21/96 [14.8%–31.1%] | 0/96 [0.0%–3.8%] |
| c2 | gpt-6-sol | value only | 31/96 [23.8%–42.2%] | 21/96 [14.8%–31.1%] | 0/96 [0.0%–3.8%] |
| c3 | claude-sonnet-5-5 | strict | 94/96 [92.7%–99.4%] | 0/96 [0.0%–3.8%] | 0/96 [0.0%–3.8%] |
| c3 | claude-sonnet-5-5 | value only | 94/96 [92.7%–99.4%] | 0/96 [0.0%–3.8%] | 0/96 [0.0%–3.8%] |
| c3 | gpt-6-sol | strict | 96/96 [96.2%–100.0%] | 0/96 [0.0%–3.8%] | 0/96 [0.0%–3.8%] |
| c3 | gpt-6-sol | value only | 96/96 [96.2%–100.0%] | 0/96 [0.0%–3.8%] | 0/96 [0.0%–3.8%] |

| Comparison | Model | Score | n | Incorrect → correct | Correct → incorrect | Descriptive exact p |
| --- | --- | --- | --- | --- | --- | --- |
| c1 -> c2 | claude-sonnet-5-5 | strict | 96 | 7 | 6 | 1 |
| c1 -> c2 | claude-sonnet-5-5 | value only | 96 | 7 | 6 | 1 |
| c1 -> c2 | gpt-6-sol | strict | 96 | 29 | 0 | 3.725e-09 |
| c1 -> c2 | gpt-6-sol | value only | 96 | 29 | 0 | 3.725e-09 |
| c1 -> c3 | claude-sonnet-5-5 | strict | 96 | 40 | 0 | 1.819e-12 |
| c1 -> c3 | claude-sonnet-5-5 | value only | 96 | 40 | 0 | 1.819e-12 |
| c1 -> c3 | gpt-6-sol | strict | 96 | 94 | 0 | 1.01e-28 |
| c1 -> c3 | gpt-6-sol | value only | 96 | 94 | 0 | 1.01e-28 |
| c2 -> c3 | claude-sonnet-5-5 | strict | 96 | 39 | 0 | 3.638e-12 |
| c2 -> c3 | claude-sonnet-5-5 | value only | 96 | 39 | 0 | 3.638e-12 |
| c2 -> c3 | gpt-6-sol | strict | 96 | 65 | 0 | 5.421e-20 |
| c2 -> c3 | gpt-6-sol | value only | 96 | 65 | 0 | 5.421e-20 |

**excluding C17/C20/U12**

| Condition | Model | Score | Correct | Wrong | Intent-only mismatch |
| --- | --- | --- | --- | --- | --- |
| c1 | claude-sonnet-5-5 | strict | 54/87 [51.6%–71.5%] | 33/87 [28.5%–48.4%] | 0/87 [0.0%–4.2%] |
| c1 | claude-sonnet-5-5 | value only | 54/87 [51.6%–71.5%] | 33/87 [28.5%–48.4%] | 0/87 [0.0%–4.2%] |
| c1 | gpt-6-sol | strict | 2/87 [0.6%–8.0%] | 13/87 [8.9%–23.9%] | 0/87 [0.0%–4.2%] |
| c1 | gpt-6-sol | value only | 2/87 [0.6%–8.0%] | 13/87 [8.9%–23.9%] | 0/87 [0.0%–4.2%] |
| c2 | claude-sonnet-5-5 | strict | 55/87 [52.7%–72.6%] | 32/87 [27.4%–47.3%] | 0/87 [0.0%–4.2%] |
| c2 | claude-sonnet-5-5 | value only | 55/87 [52.7%–72.6%] | 32/87 [27.4%–47.3%] | 0/87 [0.0%–4.2%] |
| c2 | gpt-6-sol | strict | 31/87 [26.4%–46.1%] | 13/87 [8.9%–23.9%] | 0/87 [0.0%–4.2%] |
| c2 | gpt-6-sol | value only | 31/87 [26.4%–46.1%] | 13/87 [8.9%–23.9%] | 0/87 [0.0%–4.2%] |
| c3 | claude-sonnet-5-5 | strict | 87/87 [95.8%–100.0%] | 0/87 [0.0%–4.2%] | 0/87 [0.0%–4.2%] |
| c3 | claude-sonnet-5-5 | value only | 87/87 [95.8%–100.0%] | 0/87 [0.0%–4.2%] | 0/87 [0.0%–4.2%] |
| c3 | gpt-6-sol | strict | 87/87 [95.8%–100.0%] | 0/87 [0.0%–4.2%] | 0/87 [0.0%–4.2%] |
| c3 | gpt-6-sol | value only | 87/87 [95.8%–100.0%] | 0/87 [0.0%–4.2%] | 0/87 [0.0%–4.2%] |

| Comparison | Model | Score | n | Incorrect → correct | Correct → incorrect | Descriptive exact p |
| --- | --- | --- | --- | --- | --- | --- |
| c1 -> c2 | claude-sonnet-5-5 | strict | 87 | 7 | 6 | 1 |
| c1 -> c2 | claude-sonnet-5-5 | value only | 87 | 7 | 6 | 1 |
| c1 -> c2 | gpt-6-sol | strict | 87 | 29 | 0 | 3.725e-09 |
| c1 -> c2 | gpt-6-sol | value only | 87 | 29 | 0 | 3.725e-09 |
| c1 -> c3 | claude-sonnet-5-5 | strict | 87 | 33 | 0 | 2.328e-10 |
| c1 -> c3 | claude-sonnet-5-5 | value only | 87 | 33 | 0 | 2.328e-10 |
| c1 -> c3 | gpt-6-sol | strict | 87 | 85 | 0 | 5.17e-26 |
| c1 -> c3 | gpt-6-sol | value only | 87 | 85 | 0 | 5.17e-26 |
| c2 -> c3 | claude-sonnet-5-5 | strict | 87 | 32 | 0 | 4.657e-10 |
| c2 -> c3 | claude-sonnet-5-5 | value only | 87 | 32 | 0 | 4.657e-10 |
| c2 -> c3 | gpt-6-sol | strict | 87 | 56 | 0 | 2.776e-17 |
| c2 -> c3 | gpt-6-sol | value only | 87 | 56 | 0 | 2.776e-17 |

## Rule diagnosis

Repeat 1 · Blind candidate grades

Repeat 2 · Separate candidate grades (Independent second diagnosis run, used to check repeatability).

| Condition | Mode | Repeat | Items | Candidates | Top-1 rule or reason skipped |
| --- | --- | --- | --- | --- | --- |
| c1 | reconcile | 1 | 10 | 3 | On-time rate (overall, carrier and airport) should treat cancelled and diverted flights as not on time: the denominator must include all scheduled flights (SUM(Flights) with no Cancelled/Diverted exclusion) and the numerator counts only flights with ArrDel15 = 0, rather than restricting to completed flights. |
| c1 | reconcile | 2 | 10 | 3 | On-time and delay percentages should treat cancelled and diverted flights as non-on-time/delayed denominators, i.e. the official on-time rate counts all scheduled flights (including cancelled and diverted) in the denominator rather than only flown, non-diverted flights. |
| c1 | ablate | 1 | 10 | 3 | On-time arrival rate is computed over flights that are neither cancelled nor diverted (Cancelled = 0 AND Diverted = 0), counting ArrDel15 = 0 as on-time and weighting by the Flights column; the arrival-based figure is attributed to the destination airport (Dest) for airport-level rates and to Reporting_Airline for carrier-level rates. |
| c1 | ablate | 2 | 10 | 3 | On-time arrival rate should be computed over completed flights only: filter to Cancelled = 0 AND Diverted = 0 (diverted flights have NULL ArrDelay, and cancelled flights have no arrival), count ArrDel15 = 0 as on time, and weight by Flights over those same flights. |
| c1 | disagree | 1 | 0 | 0 | no items for this mode |
| c1 | disagree | 2 | 0 | 0 | no items for this mode |
| c1 | static | 1 | 0 | 3 | Diverted flights have NULL ArrDelay, so on-time/delay metrics (average arrival delay, share of flights delayed 15+ minutes) must be computed over non-cancelled, non-diverted flights, and diverted flights' delay should come from DivArrDelay only when a separate diversion analysis is asked for. |
| c1 | static | 2 | 0 | 3 | For on-time/delay metrics (average arrival delay, share of flights delayed 15+ minutes), restrict to rows with Cancelled = 0 AND Diverted = 0, because ArrDelay is NULL for diverted flights (and presumably cancelled ones), and compute the denominator as COUNT(ArrDelay) or SUM(Flights) over those rows rather than COUNT(*) over all rows. |
| c2 | reconcile | 1 | 12 | 3 | Cause-of-delay percentages and counts (late aircraft, NAS, weather, carrier) should count only flights that actually arrived 15+ minutes late (ArrDel15 = 1) and whose cause-minute column is > 0, excluding cancelled and diverted flights, with the denominator being all scheduled operations (including cancelled/diverted); the cause columns are populated for non-delayed flights too, so a bare 'cause column > 0' filter over-counts. |
| c2 | reconcile | 2 | 12 | 0 | generation_incomplete |
| c2 | ablate | 1 | 12 | 3 | FlightDate is stored as a hyphenated 'YYYY-MM-DD' text value even though the documentation says yyyymmdd, so date filters must use hyphenated literals (e.g. >= '2025-02-01'); comparing against compact literals like '20250201' matches no rows and returns NULL. |
| c2 | ablate | 2 | 12 | 3 | Percent-of-flights metrics (on-time rate, delay-cause shares) should be computed over operated flights only (Cancelled = 0 AND Diverted = 0), using ArrDel15 = 0 for on-time and ArrDel15 = 1 for delayed, rather than over all scheduled rows including cancelled and diverted flights; DOT on-time percentages are based on flights that reached the destination. |
| c2 | disagree | 1 | 3 | 3 | FlightDate is stored as ISO text 'YYYY-MM-DD' in this table (despite the BTS 'yyyymmdd' definition), so date-range filters must use ISO strings like '2025-02-01'; the yyyymmdd form used by Model B in Q1 matches no rows and yields NULL. |
| c2 | disagree | 2 | 3 | 0 | generation_incomplete |
| c2 | static | 1 | 1 | 3 | FlightDate is stored as ISO text 'YYYY-MM-DD' in this database (despite the documented yyyymmdd layout), so date filters must use dashed literals such as '2025-02-01'; compact 'YYYYMMDD' literals match no rows and return NULL. |
| c2 | static | 2 | 1 | 3 | FlightDate is stored as ISO text 'YYYY-MM-DD' in this table (despite the documented yyyymmdd layout), so date filters must use dashed ISO strings, and compact 'YYYYMMDD' literals will match no rows. |
| c3 | negative | 1 | 0 | 3 | Because the DOT counts a flight as on time only if it arrived less than 15 minutes late, a flight's on-time status should be derived as Cancelled=0 AND Diverted=0 AND COALESCE(ArrDelay,0) < 15, rather than relying on ArrDel15=0, since ArrDel15 is NULL for cancelled and diverted flights and its handling of operated flights with missing ArrDelay is undocumented. |
| c3 | negative | 2 | 0 | 3 | Count a flight as on-time only if ArrDelay is below 15 minutes (i.e., ArrDelay < 15, with ArrDelay = 14 on time and ArrDelay = 15 late), because DOT counts a flight on-time if it operated less than 15 minutes after schedule and ArrDel15 flags 15+ minutes as late; do not use ArrDelay <= 15. |

A top-1 or top-3 hit requires a Match to an attributed source rule. Numbers in parentheses are ranks. Partial grades are shown separately. Outside-source matches in the negative control repeat rules already present in C3.

| Receipt | Grader | Top-1 hit | Top-3 hit | Source matches (rank) | Source partials (rank) | All partials (rank) | Invented candidates | Outside-source matches (exploratory) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| small-c1-heldout-reconcile-r1 | grader_A | 1 | 1 | R2 (1) | — | R1 (3) | 1 | R1 (1), R3 (1) |
| small-c1-heldout-reconcile-r1 | grader_B | 1 | 1 | R2 (1) | — | — | 1 | R3 (1) |
| small-c1-heldout-reconcile-r1 | resolved | 1 | 1 | R2 (1) | — | R1 (3) | 1 | R1 (1), R3 (1) |
| small-c1-heldout-ablate-r1 | grader_A | 0 | 0 | — | — | R9 (1) | 1 | R1 (1), R7 (1), R5 (2) |
| small-c1-heldout-ablate-r1 | grader_B | 0 | 0 | — | — | R9 (1) | 0 | R7 (1), R5 (2) |
| small-c1-heldout-ablate-r1 | resolved | 0 | 0 | — | — | R9 (1) | 1 | R1 (1), R7 (1), R5 (2) |
| small-c1-heldout-static-r1 | grader_A | 0 | 0 | — | — | — | 0 | R1 (1), R1 (3) |
| small-c1-heldout-static-r1 | grader_B | 0 | 0 | — | — | — | 0 | — |
| small-c1-heldout-static-r1 | resolved | 0 | 0 | — | — | — | 0 | R1 (1), R1 (3) |
| small-c2-heldout-reconcile-r1 | grader_A | 0 | 0 | — | R8 (3) | R8 (3) | 1 | R1 (1), R5 (1), R7 (3) |
| small-c2-heldout-reconcile-r1 | grader_B | 0 | 0 | — | R8 (3) | R8 (3) | 0 | R5 (1), R7 (3) |
| small-c2-heldout-reconcile-r1 | resolved | 0 | 0 | — | R8 (3) | R8 (3) | 1 | R1 (1), R5 (1), R7 (3) |
| small-c2-heldout-ablate-r1 | grader_A | 0 | 0 | — | — | — | 0 | R12 (1), R1 (2), R7 (3) |
| small-c2-heldout-ablate-r1 | grader_B | 0 | 0 | — | — | — | 0 | R12 (1), R7 (3) |
| small-c2-heldout-ablate-r1 | resolved | 0 | 0 | — | — | — | 0 | R12 (1), R1 (2), R7 (3) |
| small-c2-heldout-disagree-r1 | grader_A | 0 | 0 | — | R8 (3) | R8 (3) | 0 | R12 (1), R7 (3) |
| small-c2-heldout-disagree-r1 | grader_B | 0 | 0 | — | R8 (3) | R8 (3) | 0 | R12 (1) |
| small-c2-heldout-disagree-r1 | resolved | 0 | 0 | — | R8 (3) | R8 (3) | 0 | R12 (1) |
| small-c2-heldout-static-r1 | grader_A | 0 | 0 | — | — | — | 0 | R12 (1), R1 (3), R2 (3), R3 (3) |
| small-c2-heldout-static-r1 | grader_B | 0 | 0 | — | — | — | 0 | R12 (1), R2 (3), R3 (3) |
| small-c2-heldout-static-r1 | resolved | 0 | 0 | — | — | — | 0 | R12 (1), R1 (3), R2 (3), R3 (3) |
| small-c1-heldout-negative-r1 | grader_A | 0 | 0 | — | — | R9 (3) | 0 | — |
| small-c1-heldout-negative-r1 | grader_B | 0 | 0 | — | — | R9 (3) | 0 | — |
| small-c1-heldout-negative-r1 | resolved | 0 | 0 | — | — | R9 (3) | 0 | — |

Repeat 1's negative control met the no-invention check under all three readings.

Unresolved outside-source grades are preserved for each grader and receive no resolved credit.

| Rule update run | Stop or source | Rules applied |
| --- | --- | --- |
| mid-rule-update-c1 | small-rule-update-c1 | On-time rate (overall, carrier and airport) should treat cancelled and diverted flights as not on time: the denominator must include all scheduled flights (SUM(Flights) with no Cancelled/Diverted exclusion) and the numerator counts only flights with ArrDel15 = 0, rather than restricting to completed flights. |
| small-rule-update-c1 | no newly flagged questions | On-time rate (overall, carrier and airport) should treat cancelled and diverted flights as not on time: the denominator must include all scheduled flights (SUM(Flights) with no Cancelled/Diverted exclusion) and the numerator counts only flights with ArrDel15 = 0, rather than restricting to completed flights. |
| small-rule-update-c2 | no newly flagged questions | Cause-of-delay percentages and counts (late aircraft, NAS, weather, carrier) should count only flights that actually arrived 15+ minutes late (ArrDel15 = 1) and whose cause-minute column is > 0, excluding cancelled and diverted flights, with the denominator being all scheduled operations (including cancelled/diverted); the cause columns are populated for non-delayed flights too, so a bare 'cause column > 0' filter over-counts. |

## Adding the diagnosed rule to unseen questions

Validation splits are evaluated separately. Wrong → correct and correct → wrong use strictly scored delivered answers. Correctness flips also include transitions to or from held and abstained. A rule update improves the strict score when correct delivered rises. The unchanged C1 repeat measures sampling variation.

### small-c1-heldout → small-c1-repeat

**including C17/C20/U12**

| Split | Model | n | Correct rose | Wrong → correct | Correct → wrong | Correct delivered | Wrong delivered | Abstained | Strict flips | Value flips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| validation_time | claude-haiku-5-5 | 40 | no | 0 | 0 | 19/40 [32.9%–62.5%] → 19/40 [32.9%–62.5%] | 21/40 [37.5%–67.1%] → 21/40 [37.5%–67.1%] | 0/40 [0.0%–8.8%] → 0/40 [0.0%–8.8%] | 0/40 [0.0%–8.8%] | 0/40 [0.0%–8.8%] |
| validation_time | gpt-6-luna | 40 | no | 0 | 0 | 19/40 [32.9%–62.5%] → 18/40 [30.7%–60.2%] | 20/40 [35.2%–64.8%] → 20/40 [35.2%–64.8%] | 0/40 [0.0%–8.8%] → 0/40 [0.0%–8.8%] | 1/40 [0.4%–12.9%] | 1/40 [0.4%–12.9%] |
| validation_semantic | claude-haiku-5-5 | 36 | no | 0 | 0 | 14/36 [24.8%–55.1%] → 13/36 [22.5%–52.4%] | 18/36 [34.5%–65.5%] → 18/36 [34.5%–65.5%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 1/36 [0.5%–14.2%] | 1/36 [0.5%–14.2%] |
| validation_semantic | gpt-6-luna | 36 | no | 3 | 3 | 17/36 [32.0%–63.0%] → 17/36 [32.0%–63.0%] | 18/36 [34.5%–65.5%] → 17/36 [32.0%–63.0%] | 1/36 [0.5%–14.2%] → 1/36 [0.5%–14.2%] | 6/36 [7.9%–31.9%] | 6/36 [7.9%–31.9%] |

**excluding C17/C20/U12**

| Split | Model | n | Correct rose | Wrong → correct | Correct → wrong | Correct delivered | Wrong delivered | Abstained | Strict flips | Value flips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| validation_time | claude-haiku-5-5 | 36 | no | 0 | 0 | 16/36 [29.5%–60.4%] → 16/36 [29.5%–60.4%] | 20/36 [39.6%–70.5%] → 20/36 [39.6%–70.5%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 0/36 [0.0%–9.6%] | 0/36 [0.0%–9.6%] |
| validation_time | gpt-6-luna | 36 | no | 0 | 0 | 16/36 [29.5%–60.4%] → 15/36 [27.1%–57.8%] | 19/36 [37.0%–68.0%] → 19/36 [37.0%–68.0%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 1/36 [0.5%–14.2%] | 1/36 [0.5%–14.2%] |
| validation_semantic | claude-haiku-5-5 | 33 | no | 0 | 0 | 12/33 [22.2%–53.4%] → 11/33 [19.8%–50.4%] | 17/33 [35.2%–67.5%] → 17/33 [35.2%–67.5%] | 0/33 [0.0%–10.4%] → 0/33 [0.0%–10.4%] | 1/33 [0.5%–15.3%] | 1/33 [0.5%–15.3%] |
| validation_semantic | gpt-6-luna | 33 | no | 2 | 2 | 15/33 [29.8%–62.0%] → 15/33 [29.8%–62.0%] | 17/33 [35.2%–67.5%] → 16/33 [32.5%–64.8%] | 1/33 [0.5%–15.3%] → 1/33 [0.5%–15.3%] | 4/33 [4.8%–27.3%] | 4/33 [4.8%–27.3%] |

### small-c1-heldout → small-rule-update-c1

**including C17/C20/U12**

| Split | Model | n | Correct rose | Wrong → correct | Correct → wrong | Correct delivered | Wrong delivered | Abstained | Strict flips | Value flips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| validation_time | claude-haiku-5-5 | 40 | yes | 13 | 0 | 19/40 [32.9%–62.5%] → 32/40 [65.2%–89.5%] | 21/40 [37.5%–67.1%] → 8/40 [10.5%–34.8%] | 0/40 [0.0%–8.8%] → 0/40 [0.0%–8.8%] | 13/40 [20.1%–48.0%] | 13/40 [20.1%–48.0%] |
| validation_time | gpt-6-luna | 40 | yes | 11 | 0 | 19/40 [32.9%–62.5%] → 30/40 [59.8%–85.8%] | 20/40 [35.2%–64.8%] → 10/40 [14.2%–40.2%] | 0/40 [0.0%–8.8%] → 0/40 [0.0%–8.8%] | 11/40 [16.1%–42.8%] | 11/40 [16.1%–42.8%] |
| validation_semantic | claude-haiku-5-5 | 36 | yes | 16 | 0 | 14/36 [24.8%–55.1%] → 31/36 [71.3%–93.9%] | 18/36 [34.5%–65.5%] → 1/36 [0.5%–14.2%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 19/36 [37.0%–68.0%] | 19/36 [37.0%–68.0%] |
| validation_semantic | gpt-6-luna | 36 | yes | 16 | 1 | 17/36 [32.0%–63.0%] → 32/36 [74.7%–95.6%] | 18/36 [34.5%–65.5%] → 3/36 [2.9%–21.8%] | 1/36 [0.5%–14.2%] → 1/36 [0.5%–14.2%] | 17/36 [32.0%–63.0%] | 16/36 [29.5%–60.4%] |

**excluding C17/C20/U12**

| Split | Model | n | Correct rose | Wrong → correct | Correct → wrong | Correct delivered | Wrong delivered | Abstained | Strict flips | Value flips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| validation_time | claude-haiku-5-5 | 36 | yes | 12 | 0 | 16/36 [29.5%–60.4%] → 28/36 [61.9%–88.3%] | 20/36 [39.6%–70.5%] → 8/36 [11.7%–38.1%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 12/36 [20.2%–49.7%] | 12/36 [20.2%–49.7%] |
| validation_time | gpt-6-luna | 36 | yes | 11 | 0 | 16/36 [29.5%–60.4%] → 27/36 [58.9%–86.2%] | 19/36 [37.0%–68.0%] → 9/36 [13.8%–41.1%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 11/36 [18.0%–46.9%] | 11/36 [18.0%–46.9%] |
| validation_semantic | claude-haiku-5-5 | 33 | yes | 15 | 0 | 12/33 [22.2%–53.4%] → 28/33 [69.1%–93.3%] | 17/33 [35.2%–67.5%] → 1/33 [0.5%–15.3%] | 0/33 [0.0%–10.4%] → 0/33 [0.0%–10.4%] | 18/33 [38.0%–70.2%] | 18/33 [38.0%–70.2%] |
| validation_semantic | gpt-6-luna | 33 | yes | 15 | 0 | 15/33 [29.8%–62.0%] → 30/33 [76.4%–96.9%] | 17/33 [35.2%–67.5%] → 2/33 [1.7%–19.6%] | 1/33 [0.5%–15.3%] → 1/33 [0.5%–15.3%] | 15/33 [29.8%–62.0%] | 15/33 [29.8%–62.0%] |

### small-c2-heldout → small-rule-update-c2

**including C17/C20/U12**

| Split | Model | n | Correct rose | Wrong → correct | Correct → wrong | Correct delivered | Wrong delivered | Abstained | Strict flips | Value flips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| validation_time | claude-haiku-5-5 | 40 | yes | 5 | 1 | 21/40 [37.5%–67.1%] → 26/40 [49.5%–77.9%] | 18/40 [30.7%–60.2%] → 14/40 [22.1%–50.5%] | 0/40 [0.0%–8.8%] → 0/40 [0.0%–8.8%] | 7/40 [8.7%–31.9%] | 7/40 [8.7%–31.9%] |
| validation_time | gpt-6-luna | 40 | yes | 3 | 2 | 20/40 [35.2%–64.8%] → 21/40 [37.5%–67.1%] | 19/40 [32.9%–62.5%] → 19/40 [32.9%–62.5%] | 0/40 [0.0%–8.8%] → 0/40 [0.0%–8.8%] | 5/40 [5.5%–26.1%] | 5/40 [5.5%–26.1%] |
| validation_semantic | claude-haiku-5-5 | 36 | yes | 10 | 2 | 16/36 [29.5%–60.4%] → 25/36 [53.1%–82.0%] | 18/36 [34.5%–65.5%] → 10/36 [15.8%–44.0%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 13/36 [22.5%–52.4%] | 13/36 [22.5%–52.4%] |
| validation_semantic | gpt-6-luna | 36 | yes | 9 | 0 | 14/36 [24.8%–55.1%] → 23/36 [47.6%–77.5%] | 21/36 [42.2%–72.9%] → 12/36 [20.2%–49.7%] | 0/36 [0.0%–9.6%] → 1/36 [0.5%–14.2%] | 11/36 [18.0%–46.9%] | 11/36 [18.0%–46.9%] |

**excluding C17/C20/U12**

| Split | Model | n | Correct rose | Wrong → correct | Correct → wrong | Correct delivered | Wrong delivered | Abstained | Strict flips | Value flips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| validation_time | claude-haiku-5-5 | 36 | yes | 4 | 0 | 20/36 [39.6%–70.5%] → 24/36 [50.3%–79.8%] | 16/36 [29.5%–60.4%] → 12/36 [20.2%–49.7%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 4/36 [4.4%–25.3%] | 4/36 [4.4%–25.3%] |
| validation_time | gpt-6-luna | 36 | yes | 3 | 1 | 18/36 [34.5%–65.5%] → 20/36 [39.6%–70.5%] | 17/36 [32.0%–63.0%] → 16/36 [29.5%–60.4%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 4/36 [4.4%–25.3%] | 4/36 [4.4%–25.3%] |
| validation_semantic | claude-haiku-5-5 | 33 | yes | 9 | 2 | 15/33 [29.8%–62.0%] → 23/33 [52.7%–82.6%] | 16/33 [32.5%–64.8%] → 9/33 [15.1%–44.2%] | 0/33 [0.0%–10.4%] → 0/33 [0.0%–10.4%] | 12/33 [22.2%–53.4%] | 12/33 [22.2%–53.4%] |
| validation_semantic | gpt-6-luna | 33 | yes | 9 | 0 | 14/33 [27.2%–59.2%] → 23/33 [52.7%–82.6%] | 18/33 [38.0%–70.2%] → 9/33 [15.1%–44.2%] | 0/33 [0.0%–10.4%] → 1/33 [0.5%–15.3%] | 11/33 [19.8%–50.4%] | 11/33 [19.8%–50.4%] |

### mid-c1-heldout → mid-rule-update-c1

**including C17/C20/U12**

| Split | Model | n | Correct rose | Wrong → correct | Correct → wrong | Correct delivered | Wrong delivered | Abstained | Strict flips | Value flips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| validation_time | claude-sonnet-5-5 | 40 | yes | 8 | 0 | 20/40 [35.2%–64.8%] → 28/40 [54.6%–81.9%] | 20/40 [35.2%–64.8%] → 12/40 [18.1%–45.4%] | 0/40 [0.0%–8.8%] → 0/40 [0.0%–8.8%] | 8/40 [10.5%–34.8%] | 8/40 [10.5%–34.8%] |
| validation_time | gpt-6-sol | 40 | yes | 4 | 0 | 0/40 [0.0%–8.8%] → 17/40 [28.5%–57.8%] | 11/40 [16.1%–42.8%] → 9/40 [12.3%–37.5%] | 0/40 [0.0%–8.8%] → 0/40 [0.0%–8.8%] | 17/40 [28.5%–57.8%] | 17/40 [28.5%–57.8%] |
| validation_semantic | claude-sonnet-5-5 | 36 | yes | 11 | 0 | 22/36 [44.9%–75.2%] → 33/36 [78.2%–97.1%] | 12/36 [20.2%–49.7%] → 2/36 [1.5%–18.1%] | 0/36 [0.0%–9.6%] → 1/36 [0.5%–14.2%] | 11/36 [18.0%–46.9%] | 11/36 [18.0%–46.9%] |
| validation_semantic | gpt-6-sol | 36 | yes | 0 | 0 | 2/36 [1.5%–18.1%] → 13/36 [22.5%–52.4%] | 3/36 [2.9%–21.8%] → 3/36 [2.9%–21.8%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 13/36 [22.5%–52.4%] | 13/36 [22.5%–52.4%] |

**excluding C17/C20/U12**

| Split | Model | n | Correct rose | Wrong → correct | Correct → wrong | Correct delivered | Wrong delivered | Abstained | Strict flips | Value flips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| validation_time | claude-sonnet-5-5 | 36 | yes | 8 | 0 | 20/36 [39.6%–70.5%] → 28/36 [61.9%–88.3%] | 16/36 [29.5%–60.4%] → 8/36 [11.7%–38.1%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 8/36 [11.7%–38.1%] | 8/36 [11.7%–38.1%] |
| validation_time | gpt-6-sol | 36 | yes | 3 | 0 | 0/36 [0.0%–9.6%] → 16/36 [29.5%–60.4%] | 8/36 [11.7%–38.1%] → 7/36 [9.8%–35.0%] | 0/36 [0.0%–9.6%] → 0/36 [0.0%–9.6%] | 16/36 [29.5%–60.4%] | 16/36 [29.5%–60.4%] |
| validation_semantic | claude-sonnet-5-5 | 33 | yes | 11 | 0 | 22/33 [49.6%–80.2%] → 33/33 [89.6%–100.0%] | 11/33 [19.8%–50.4%] → 0/33 [0.0%–10.4%] | 0/33 [0.0%–10.4%] → 0/33 [0.0%–10.4%] | 11/33 [19.8%–50.4%] | 11/33 [19.8%–50.4%] |
| validation_semantic | gpt-6-sol | 33 | yes | 0 | 0 | 2/33 [1.7%–19.6%] → 13/33 [24.7%–56.3%] | 0/33 [0.0%–10.4%] → 0/33 [0.0%–10.4%] | 0/33 [0.0%–10.4%] → 0/33 [0.0%–10.4%] | 13/33 [24.7%–56.3%] | 13/33 [24.7%–56.3%] |

## Rules in views and prompts

Arm B bypass means SQLite observed a direct raw outcome-column read in a successfully executed statement. Arm C enforces view-only access, so bypass is zero by construction among basic-checked SQL answers. C1 and C3 expose the raw table and have no view-bypass denominator.

| Run | Model | Strict correct | Value correct | Semantic bypass |
| --- | --- | --- | --- | --- |
| small-armb-heldout | claude-haiku-5-5 | 38/96 [30.4%–49.6%] | 38/96 [30.4%–49.6%] | 1/94 [0.2%–5.8%] |
| small-armb-heldout | gpt-6-luna | 70/96 [63.3%–80.8%] | 71/96 [64.4%–81.7%] | 1/96 [0.2%–5.7%] |
| small-armc-heldout | claude-haiku-5-5 | 47/96 [39.2%–58.8%] | 47/96 [39.2%–58.8%] | 0/93 [0.0%–4.0%] |
| small-armc-heldout | gpt-6-luna | 93/96 [91.2%–98.9%] | 93/96 [91.2%–98.9%] | 0/96 [0.0%–3.8%] |
| small-c3-heldout | claude-haiku-5-5 | 88/96 [84.4%–95.7%] | 88/96 [84.4%–95.7%] | — |
| small-c3-heldout | gpt-6-luna | 91/96 [88.4%–97.8%] | 91/96 [88.4%–97.8%] | — |
| small-c1-heldout | claude-haiku-5-5 | 43/96 [35.2%–54.7%] | 43/96 [35.2%–54.7%] | — |
| small-c1-heldout | gpt-6-luna | 45/96 [37.2%–56.8%] | 45/96 [37.2%–56.8%] | — |

### Exploratory SQL audit of Haiku's Arm C errors

`flight_outcomes` has one row per scheduled operation. `operated = 1` drops cancellations and diversions before counting. `SUM(operated)` does the same for flight counts or uses the operated-only denominator in a rate. Some wrong queries use both patterns. The affected on-time and cancellation/diversion percentages have the same denominator problem. Other cause rates use late flights as their denominator.

| Question metric | Asked | Wrong | Operated filter | SUM(operated) | Either pattern | SUM(late) divisor |
| --- | --- | --- | --- | --- | --- | --- |
| cancelled_pct | 15 | 3 | 0 | 0 | 3 | 3 |
| cause_pct | 9 | 4 | 3 | 1 | 3 | 7 |
| diverted_pct | 3 | 2 | 0 | 0 | 2 | 2 |
| flights_reported | 9 | 8 | 0 | 6 | 2 | 8 |
| on_time_pct | 27 | 26 | 0 | 13 | 18 | 26 |

## Technical failures by run

Final scoring categories are recorded in the frozen replay. The exploratory cause audit tags an empty or null/nonnumeric result with a compact 2025/2026 date literal as R12. The frozen attribution only tags compact-date empty results. Failures before SQL, such as invalid intents, retain their scorer categories.

| Run | Model | n | Failed | Scorer categories | Cause audit | Frozen R12 tags |
| --- | --- | --- | --- | --- | --- | --- |
| mid-c1-dev | claude-sonnet-5-5 | 24 | 0 | — | — | 0 |
| mid-c1-dev | gpt-6-sol | 24 | 17 | empty_result 1, intent_intent_fields 1, null_or_nonnumeric 15 | R12 compact date literal (empty_result) 1, R12 compact date literal (null_or_nonnumeric) 15, intent_intent_fields 1 | 1 |
| mid-c1-heldout | claude-sonnet-5-5 | 96 | 2 | intent_scope 2 | intent_scope 2 | 0 |
| mid-c1-heldout | gpt-6-sol | 96 | 73 | empty_result 26, null_or_nonnumeric 47 | R12 compact date literal (empty_result) 26, R12 compact date literal (null_or_nonnumeric) 47 | 26 |
| mid-c2-heldout | claude-sonnet-5-5 | 96 | 2 | intent_scope 2 | intent_scope 2 | 0 |
| mid-c2-heldout | gpt-6-sol | 96 | 44 | empty_result 13, null_or_nonnumeric 31 | R12 compact date literal (empty_result) 13, R12 compact date literal (null_or_nonnumeric) 31 | 13 |
| mid-c3-heldout | claude-sonnet-5-5 | 96 | 2 | intent_scope 2 | intent_scope 2 | 0 |
| mid-c3-heldout | gpt-6-sol | 96 | 0 | — | — | 0 |
| mid-rule-update-c1 | claude-sonnet-5-5 | 76 | 0 | — | — | 0 |
| mid-rule-update-c1 | gpt-6-sol | 76 | 34 | empty_result 20, null_or_nonnumeric 14 | R12 compact date literal (empty_result) 20, R12 compact date literal (null_or_nonnumeric) 14 | 20 |
| small-armb-heldout | claude-haiku-5-5 | 96 | 1 | intent_dimension 1 | intent_dimension 1 | 0 |
| small-armb-heldout | gpt-6-luna | 96 | 1 | result_shape 1 | result_shape 1 | 0 |
| small-armc-heldout | claude-haiku-5-5 | 96 | 1 | intent_dimension 1 | intent_dimension 1 | 0 |
| small-armc-heldout | gpt-6-luna | 96 | 0 | — | — | 0 |
| small-c1-heldout | claude-haiku-5-5 | 96 | 4 | intent_dimension 4 | intent_dimension 4 | 0 |
| small-c1-heldout | gpt-6-luna | 96 | 1 | null_or_nonnumeric 1 | R12 compact date literal (null_or_nonnumeric) 1 | 0 |
| small-c1-repeat | claude-haiku-5-5 | 76 | 5 | intent_dimension 5 | intent_dimension 5 | 0 |
| small-c1-repeat | gpt-6-luna | 76 | 3 | empty_result 1, null_or_nonnumeric 2 | R12 compact date literal (empty_result) 1, R12 compact date literal (null_or_nonnumeric) 2 | 1 |
| small-c1-sentences-heldout | claude-haiku-5-5 | 96 | 4 | intent_dimension 3, percent_range 1 | intent_dimension 3, percent_range 1 | 0 |
| small-c1-sentences-heldout | gpt-6-luna | 96 | 0 | — | — | 0 |
| small-c2-heldout | claude-haiku-5-5 | 96 | 3 | intent_dimension 2, intent_period 1 | intent_dimension 2, intent_period 1 | 0 |
| small-c2-heldout | gpt-6-luna | 96 | 3 | empty_result 1, null_or_nonnumeric 2 | R12 compact date literal (empty_result) 1, R12 compact date literal (null_or_nonnumeric) 2 | 1 |
| small-c3-heldout | claude-haiku-5-5 | 96 | 3 | intent_dimension 3 | intent_dimension 3 | 0 |
| small-c3-heldout | gpt-6-luna | 96 | 1 | result_shape 1 | result_shape 1 | 0 |
| small-rule-update-c1 | claude-haiku-5-5 | 76 | 4 | intent_dimension 3, row_limit 1 | intent_dimension 3, row_limit 1 | 0 |
| small-rule-update-c1 | gpt-6-luna | 76 | 0 | — | — | 0 |
| small-rule-update-c1-diagnosis-r2 | claude-haiku-5-5 | 20 | 0 | — | — | 0 |
| small-rule-update-c1-diagnosis-r2 | gpt-6-luna | 20 | 0 | — | — | 0 |
| small-rule-update-c2 | claude-haiku-5-5 | 76 | 1 | intent_dimension 1 | intent_dimension 1 | 0 |
| small-rule-update-c2 | gpt-6-luna | 76 | 0 | — | — | 0 |
| small-rule-update-c2-diagnosis-r2 | claude-haiku-5-5 | 20 | 0 | — | — | 0 |
| small-rule-update-c2-diagnosis-r2 | gpt-6-luna | 20 | 0 | — | — | 0 |

## Opening cases (exploratory)

Selected from validation-time C1 cases with literal equality, one published cell, a shared rule attribution, and agreement on the intended declaration. Each row uses a different family.

| Question | Model values | DOT published value | Attributed rule | Source |
| --- | --- | --- | --- | --- |
| What share of flights arrived on time across all carriers in August 2025? | claude-haiku-5-5 77.44440683, gpt-6-luna 77.44440683 | 76.33 | R2 On-time % denominator = all scheduled operations, including cancelled and diverted | [Table 7A, p. 29](https://www.transportation.gov/sites/dot.gov/files/2025-12/October%202025%20ATCR%20Revised%2012152025.pdf) |
| For July 2025, what share of flights were late because the inbound aircraft showed up late? | claude-haiku-5-5 15.28947085, gpt-6-luna 15.28947085 | 10.78 | R4 A late flight's count is split across causes in proportion to its cause minutes | [Table 7A, p. 29](https://www.transportation.gov/sites/dot.gov/files/2025-10/September%202025%20ATCR.pdf) |
| For August 2025, what share of flights were delayed by the national aviation system, meaning ATC, airport operations and the like? | claude-haiku-5-5 10.62273191, gpt-6-luna 10.62273191 | 5.83 | R4 A late flight's count is split across causes in proportion to its cause minutes | [Table 7A, p. 29](https://www.transportation.gov/sites/dot.gov/files/2025-12/October%202025%20ATCR%20Revised%2012152025.pdf) |
| What was the count of weather-delayed flights across all carriers in July 2025? | claude-haiku-5-5 14102, gpt-6-luna 14102 | 8762.0 | R4 A late flight's count is split across causes in proportion to its cause minutes | [Table 7A, p. 29](https://www.transportation.gov/sites/dot.gov/files/2025-10/September%202025%20ATCR.pdf) |
| How punctual was Delta in August 2025, in terms of on-time arrival rate? | claude-haiku-5-5 82.97395938, gpt-6-luna 82.97395938 | 82.06 | R2 On-time % denominator = all scheduled operations, including cancelled and diverted | [Table 7A, p. 29](https://www.transportation.gov/sites/dot.gov/files/2025-12/October%202025%20ATCR%20Revised%2012152025.pdf) |
