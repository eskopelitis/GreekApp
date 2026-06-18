# GreekΦωνή — Simulation Run Report

- sessions: 600 · seeds: 10 · gates: A, C2, G2

## A. Progression-Only Scoreboard
| Rank | Policy | Progression Pass Rate |
|---|---|---|
| 1 | bayesian_router | 40% |
| 2 | reference | 33% |
| 3 | hybrid_router | 28% |
| 4 | tdp | 22% |

## B. Quality-Only Scoreboard (Given Progression)
| Rank | Policy | Quality Pass Rate |
|---|---|---|
| 1 | bayesian_router | 63% |
| 2 | reference | 53% |
| 3 | hybrid_router | 42% |
| 4 | tdp | 31% |

## C. Combined Production Scoreboard
| Rank | Policy | Overall Pass Rate | Avg Sessions (When Passed) |
|---|---|---|---|
| 1 | bayesian_router | 25% | 396.0 |
| 2 | reference | 18% | 282.6 |
| 3 | hybrid_router | 12% | 244.7 |
| 4 | tdp | 7% | 226.5 |

## Detailed Failure Categories
| gate | profile | policy | prog_fail% | ret_fail% | trans_fail% | ev_fail% | time_fail% | mean_sess | ret_60d | trans |
|---|---|---|---|---|---|---|---|---|---|---|
| A | fast | reference | 0% | 0% | 0% | 0% | 0% | 170.1 | 0.943 | 0.789 |
| A | fast | tdp | 0% | 70% | 0% | 0% | 0% | 125.7 | 0.899 | 0.752 |
| A | fast | hybrid_router | 0% | 40% | 0% | 0% | 0% | 126.2 | 0.9 | 0.755 |
| A | fast | bayesian_router | 0% | 0% | 0% | 0% | 0% | 189.1 | 0.955 | 0.771 |
| A | slow | reference | 0% | 0% | 0% | 0% | 0% | 222.3 | 0.97 | 0.745 |
| A | slow | tdp | 90% | 0% | 0% | 0% | 0% | 212.0 | 0.864 | 0.653 |
| A | slow | hybrid_router | 0% | 0% | 0% | 0% | 0% | 222.3 | 0.97 | 0.745 |
| A | slow | bayesian_router | 0% | 0% | 0% | 0% | 0% | 344.4 | 0.98 | 0.728 |
| A | plateauer | reference | 10% | 0% | 0% | 0% | 0% | 244.2 | 0.927 | 0.718 |
| A | plateauer | tdp | 90% | 0% | 0% | 0% | 10% | N/A | 0.809 | 0.587 |
| A | plateauer | hybrid_router | 90% | 0% | 0% | 0% | 10% | N/A | 0.787 | 0.574 |
| A | plateauer | bayesian_router | 0% | 0% | 0% | 0% | 0% | 415.0 | 0.975 | 0.744 |
| A | forgetter | reference | 0% | 100% | 0% | 0% | 0% | N/A | 0.0 | 0.18 |
| A | forgetter | tdp | 0% | 100% | 0% | 0% | 0% | N/A | 0.0 | 0.164 |
| A | forgetter | hybrid_router | 10% | 90% | 0% | 0% | 0% | N/A | 0.0 | 0.159 |
| A | forgetter | bayesian_router | 0% | 90% | 0% | 0% | 10% | N/A | 0.0 | 0.193 |
| A | asymmetric | reference | 10% | 0% | 0% | 0% | 0% | 244.1 | 0.971 | 0.736 |
| A | asymmetric | tdp | 60% | 0% | 0% | 0% | 0% | 279.0 | 0.917 | 0.707 |
| A | asymmetric | hybrid_router | 10% | 0% | 0% | 0% | 0% | 244.1 | 0.971 | 0.736 |
| A | asymmetric | bayesian_router | 0% | 0% | 0% | 0% | 0% | 289.3 | 0.977 | 0.729 |
| A | careless | reference | 0% | 0% | 10% | 0% | 0% | 235.4 | 0.971 | 0.657 |
| A | careless | tdp | 0% | 0% | 20% | 0% | 0% | 176.4 | 0.952 | 0.634 |
| A | careless | hybrid_router | 0% | 0% | 20% | 0% | 0% | 184.0 | 0.954 | 0.631 |
| A | careless | bayesian_router | 0% | 0% | 0% | 10% | 50% | 541.2 | 0.827 | 0.586 |
| A | slow_forgetter | reference | 50% | 50% | 0% | 0% | 0% | N/A | 0.0 | 0.147 |
| A | slow_forgetter | tdp | 90% | 0% | 0% | 0% | 10% | N/A | 0.0 | 0.139 |
| A | slow_forgetter | hybrid_router | 50% | 50% | 0% | 0% | 0% | N/A | 0.0 | 0.147 |
| A | slow_forgetter | bayesian_router | 0% | 30% | 0% | 10% | 60% | N/A | 0.0 | 0.185 |
| A | careless_forgetter | reference | 0% | 100% | 0% | 0% | 0% | N/A | 0.0 | 0.167 |
| A | careless_forgetter | tdp | 0% | 100% | 0% | 0% | 0% | N/A | 0.0 | 0.156 |
| A | careless_forgetter | hybrid_router | 0% | 100% | 0% | 0% | 0% | N/A | 0.0 | 0.172 |
| A | careless_forgetter | bayesian_router | 0% | 0% | 0% | 0% | 100% | N/A | 0.0 | 0.186 |
| A | asymmetric_forgetter | reference | 10% | 90% | 0% | 0% | 0% | N/A | 0.0 | 0.165 |
| A | asymmetric_forgetter | tdp | 80% | 20% | 0% | 0% | 0% | N/A | 0.0 | 0.154 |
| A | asymmetric_forgetter | hybrid_router | 10% | 90% | 0% | 0% | 0% | N/A | 0.0 | 0.165 |
| A | asymmetric_forgetter | bayesian_router | 0% | 60% | 0% | 0% | 40% | N/A | 0.0 | 0.183 |
| A | slow_asymmetric | reference | 30% | 0% | 0% | 0% | 70% | N/A | 0.723 | 0.559 |
| A | slow_asymmetric | tdp | 0% | 0% | 0% | 0% | 100% | N/A | 0.641 | 0.508 |
| A | slow_asymmetric | hybrid_router | 30% | 0% | 0% | 0% | 70% | N/A | 0.723 | 0.559 |
| A | slow_asymmetric | bayesian_router | 10% | 0% | 0% | 0% | 30% | 500.2 | 0.947 | 0.728 |
| A | plateauer_careless | reference | 0% | 0% | 30% | 0% | 0% | 324.4 | 0.974 | 0.631 |
| A | plateauer_careless | tdp | 60% | 0% | 30% | 0% | 0% | 252.0 | 0.917 | 0.595 |
| A | plateauer_careless | hybrid_router | 60% | 0% | 20% | 0% | 0% | 265.5 | 0.926 | 0.582 |
| A | plateauer_careless | bayesian_router | 0% | 0% | 0% | 0% | 100% | N/A | 0.811 | 0.561 |
| A | pronunciation-only-weak | reference | 40% | 0% | 10% | 0% | 0% | 303.4 | 0.961 | 0.722 |
| A | pronunciation-only-weak | tdp | 90% | 0% | 0% | 0% | 0% | 184.0 | 0.916 | 0.673 |
| A | pronunciation-only-weak | hybrid_router | 40% | 0% | 10% | 0% | 0% | 303.4 | 0.961 | 0.722 |
| A | pronunciation-only-weak | bayesian_router | 0% | 0% | 10% | 0% | 0% | 301.2 | 0.969 | 0.738 |
| A | grammar-only-weak | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.919 | 0.685 |
| A | grammar-only-weak | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.846 | 0.627 |
| A | grammar-only-weak | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.919 | 0.685 |
| A | grammar-only-weak | bayesian_router | 50% | 0% | 0% | 0% | 0% | 346.8 | 0.976 | 0.759 |
| A | gamma_chi_pronunciation_plateau | reference | 30% | 0% | 0% | 0% | 70% | N/A | 0.823 | 0.601 |
| A | gamma_chi_pronunciation_plateau | tdp | 20% | 0% | 0% | 0% | 80% | N/A | 0.719 | 0.504 |
| A | gamma_chi_pronunciation_plateau | hybrid_router | 30% | 0% | 0% | 0% | 70% | N/A | 0.823 | 0.601 |
| A | gamma_chi_pronunciation_plateau | bayesian_router | 30% | 0% | 0% | 20% | 0% | 498.8 | 0.966 | 0.688 |
| A | high_reading_low_speaking | reference | 90% | 0% | 0% | 0% | 10% | N/A | 0.917 | 0.702 |
| A | high_reading_low_speaking | tdp | 70% | 0% | 0% | 0% | 30% | N/A | 0.863 | 0.664 |
| A | high_reading_low_speaking | hybrid_router | 90% | 0% | 0% | 0% | 10% | N/A | 0.917 | 0.702 |
| A | high_reading_low_speaking | bayesian_router | 30% | 0% | 0% | 10% | 0% | 469.8 | 0.978 | 0.741 |
| A | grammar_case_plateau | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.813 | 0.599 |
| A | grammar_case_plateau | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.747 | 0.547 |
| A | grammar_case_plateau | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.743 | 0.546 |
| A | grammar_case_plateau | bayesian_router | 70% | 0% | 0% | 0% | 20% | 460.0 | 0.967 | 0.735 |
| A | listening_good_speaking_bad | reference | 90% | 0% | 0% | 0% | 0% | 345.0 | 0.944 | 0.726 |
| A | listening_good_speaking_bad | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.892 | 0.673 |
| A | listening_good_speaking_bad | hybrid_router | 90% | 0% | 0% | 0% | 0% | 345.0 | 0.944 | 0.726 |
| A | listening_good_speaking_bad | bayesian_router | 0% | 0% | 0% | 0% | 0% | 355.8 | 0.98 | 0.758 |
| A | conversation_anxiety | reference | 0% | 0% | 30% | 0% | 0% | 270.0 | 0.983 | 0.598 |
| A | conversation_anxiety | tdp | 10% | 0% | 20% | 0% | 0% | 234.4 | 0.974 | 0.621 |
| A | conversation_anxiety | hybrid_router | 10% | 0% | 30% | 0% | 0% | 238.7 | 0.969 | 0.592 |
| A | conversation_anxiety | bayesian_router | 0% | 0% | 0% | 0% | 100% | N/A | 0.474 | 0.37 |
| A | forgetter_with_pronunciation_weakness | reference | 50% | 50% | 0% | 0% | 0% | N/A | 0.0 | 0.164 |
| A | forgetter_with_pronunciation_weakness | tdp | 70% | 30% | 0% | 0% | 0% | N/A | 0.0 | 0.144 |
| A | forgetter_with_pronunciation_weakness | hybrid_router | 50% | 50% | 0% | 0% | 0% | N/A | 0.0 | 0.152 |
| A | forgetter_with_pronunciation_weakness | bayesian_router | 0% | 90% | 0% | 0% | 10% | N/A | 0.0 | 0.194 |
| C2 | fast | reference | 0% | 100% | 0% | 0% | 0% | N/A | 0.775 | 0.706 |
| C2 | fast | tdp | 0% | 100% | 0% | 0% | 0% | N/A | 0.698 | 0.653 |
| C2 | fast | hybrid_router | 0% | 100% | 0% | 0% | 0% | N/A | 0.712 | 0.66 |
| C2 | fast | bayesian_router | 0% | 80% | 0% | 0% | 0% | 164.0 | 0.881 | 0.744 |
| C2 | slow | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.805 | 0.584 |
| C2 | slow | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.757 | 0.554 |
| C2 | slow | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.805 | 0.584 |
| C2 | slow | bayesian_router | 70% | 0% | 0% | 0% | 0% | 358.0 | 0.944 | 0.692 |
| C2 | plateauer | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.798 | 0.576 |
| C2 | plateauer | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.725 | 0.507 |
| C2 | plateauer | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.743 | 0.529 |
| C2 | plateauer | bayesian_router | 70% | 0% | 0% | 0% | 20% | 413.0 | 0.922 | 0.676 |
| C2 | forgetter | reference | 40% | 60% | 0% | 0% | 0% | N/A | 0.0 | 0.151 |
| C2 | forgetter | tdp | 80% | 20% | 0% | 0% | 0% | N/A | 0.0 | 0.142 |
| C2 | forgetter | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.142 |
| C2 | forgetter | bayesian_router | 0% | 90% | 0% | 0% | 10% | N/A | 0.0 | 0.194 |
| C2 | asymmetric | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.878 | 0.652 |
| C2 | asymmetric | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.826 | 0.621 |
| C2 | asymmetric | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.878 | 0.652 |
| C2 | asymmetric | bayesian_router | 30% | 0% | 0% | 0% | 0% | 391.1 | 0.974 | 0.742 |
| C2 | careless | reference | 0% | 0% | 10% | 0% | 0% | 230.8 | 0.966 | 0.669 |
| C2 | careless | tdp | 10% | 0% | 40% | 0% | 0% | 271.6 | 0.946 | 0.621 |
| C2 | careless | hybrid_router | 0% | 0% | 0% | 0% | 0% | 192.6 | 0.94 | 0.644 |
| C2 | careless | bayesian_router | 0% | 0% | 10% | 0% | 40% | 458.6 | 0.768 | 0.54 |
| C2 | slow_forgetter | reference | 70% | 0% | 0% | 0% | 30% | N/A | 0.0 | 0.149 |
| C2 | slow_forgetter | tdp | 80% | 0% | 0% | 0% | 20% | N/A | 0.0 | 0.141 |
| C2 | slow_forgetter | hybrid_router | 70% | 0% | 0% | 0% | 30% | N/A | 0.0 | 0.149 |
| C2 | slow_forgetter | bayesian_router | 20% | 30% | 0% | 0% | 50% | N/A | 0.0 | 0.182 |
| C2 | careless_forgetter | reference | 0% | 100% | 0% | 0% | 0% | N/A | 0.0 | 0.156 |
| C2 | careless_forgetter | tdp | 0% | 100% | 0% | 0% | 0% | N/A | 0.0 | 0.152 |
| C2 | careless_forgetter | hybrid_router | 10% | 90% | 0% | 0% | 0% | N/A | 0.0 | 0.162 |
| C2 | careless_forgetter | bayesian_router | 0% | 0% | 0% | 0% | 100% | N/A | 0.0 | 0.185 |
| C2 | asymmetric_forgetter | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.147 |
| C2 | asymmetric_forgetter | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.138 |
| C2 | asymmetric_forgetter | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.147 |
| C2 | asymmetric_forgetter | bayesian_router | 40% | 30% | 0% | 0% | 30% | N/A | 0.0 | 0.203 |
| C2 | slow_asymmetric | reference | 10% | 0% | 0% | 0% | 90% | N/A | 0.665 | 0.488 |
| C2 | slow_asymmetric | tdp | 80% | 0% | 0% | 0% | 20% | N/A | 0.637 | 0.459 |
| C2 | slow_asymmetric | hybrid_router | 10% | 0% | 0% | 0% | 90% | N/A | 0.665 | 0.488 |
| C2 | slow_asymmetric | bayesian_router | 10% | 0% | 0% | 0% | 90% | N/A | 0.716 | 0.561 |
| C2 | plateauer_careless | reference | 70% | 0% | 0% | 0% | 20% | 294.0 | 0.925 | 0.605 |
| C2 | plateauer_careless | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.912 | 0.608 |
| C2 | plateauer_careless | hybrid_router | 70% | 0% | 10% | 0% | 10% | 283.0 | 0.903 | 0.584 |
| C2 | plateauer_careless | bayesian_router | 20% | 0% | 30% | 0% | 40% | 504.0 | 0.898 | 0.59 |
| C2 | pronunciation-only-weak | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.894 | 0.656 |
| C2 | pronunciation-only-weak | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.847 | 0.622 |
| C2 | pronunciation-only-weak | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.894 | 0.656 |
| C2 | pronunciation-only-weak | bayesian_router | 30% | 0% | 0% | 0% | 0% | 408.9 | 0.969 | 0.716 |
| C2 | grammar-only-weak | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.857 | 0.633 |
| C2 | grammar-only-weak | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.83 | 0.604 |
| C2 | grammar-only-weak | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.857 | 0.633 |
| C2 | grammar-only-weak | bayesian_router | 70% | 0% | 10% | 0% | 0% | 246.0 | 0.958 | 0.718 |
| C2 | gamma_chi_pronunciation_plateau | reference | 70% | 0% | 0% | 0% | 30% | N/A | 0.763 | 0.533 |
| C2 | gamma_chi_pronunciation_plateau | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.717 | 0.496 |
| C2 | gamma_chi_pronunciation_plateau | hybrid_router | 70% | 0% | 0% | 0% | 30% | N/A | 0.763 | 0.533 |
| C2 | gamma_chi_pronunciation_plateau | bayesian_router | 30% | 0% | 0% | 0% | 70% | N/A | 0.87 | 0.629 |
| C2 | high_reading_low_speaking | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.852 | 0.653 |
| C2 | high_reading_low_speaking | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.8 | 0.618 |
| C2 | high_reading_low_speaking | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.852 | 0.653 |
| C2 | high_reading_low_speaking | bayesian_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.937 | 0.716 |
| C2 | grammar_case_plateau | reference | 70% | 0% | 0% | 0% | 30% | N/A | 0.758 | 0.555 |
| C2 | grammar_case_plateau | tdp | 10% | 0% | 0% | 0% | 90% | N/A | 0.712 | 0.527 |
| C2 | grammar_case_plateau | hybrid_router | 10% | 0% | 0% | 0% | 90% | N/A | 0.706 | 0.525 |
| C2 | grammar_case_plateau | bayesian_router | 50% | 0% | 0% | 0% | 50% | N/A | 0.87 | 0.668 |
| C2 | listening_good_speaking_bad | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.859 | 0.657 |
| C2 | listening_good_speaking_bad | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.837 | 0.64 |
| C2 | listening_good_speaking_bad | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.859 | 0.657 |
| C2 | listening_good_speaking_bad | bayesian_router | 90% | 0% | 0% | 0% | 0% | 418.0 | 0.969 | 0.735 |
| C2 | conversation_anxiety | reference | 0% | 0% | 20% | 0% | 0% | 297.6 | 0.976 | 0.608 |
| C2 | conversation_anxiety | tdp | 20% | 0% | 20% | 0% | 0% | 275.7 | 0.969 | 0.612 |
| C2 | conversation_anxiety | hybrid_router | 20% | 0% | 30% | 0% | 0% | 268.6 | 0.967 | 0.603 |
| C2 | conversation_anxiety | bayesian_router | 0% | 0% | 0% | 0% | 100% | N/A | 0.546 | 0.408 |
| C2 | forgetter_with_pronunciation_weakness | reference | 60% | 40% | 0% | 0% | 0% | N/A | 0.0 | 0.143 |
| C2 | forgetter_with_pronunciation_weakness | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.142 |
| C2 | forgetter_with_pronunciation_weakness | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.143 |
| C2 | forgetter_with_pronunciation_weakness | bayesian_router | 10% | 90% | 0% | 0% | 0% | N/A | 0.0 | 0.196 |
| G2 | fast | reference | 0% | 0% | 0% | 0% | 20% | 296.1 | 0.749 | 0.645 |
| G2 | fast | tdp | 0% | 90% | 0% | 0% | 0% | 147.0 | 0.877 | 0.735 |
| G2 | fast | hybrid_router | 0% | 90% | 0% | 0% | 0% | 164.0 | 0.876 | 0.735 |
| G2 | fast | bayesian_router | 0% | 0% | 0% | 0% | 0% | 208.0 | 0.941 | 0.752 |
| G2 | slow | reference | 40% | 0% | 0% | 0% | 60% | N/A | 0.561 | 0.47 |
| G2 | slow | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.622 | 0.438 |
| G2 | slow | hybrid_router | 40% | 0% | 0% | 0% | 60% | N/A | 0.561 | 0.47 |
| G2 | slow | bayesian_router | 40% | 0% | 0% | 0% | 50% | 305.0 | 0.818 | 0.625 |
| G2 | plateauer | reference | 20% | 0% | 0% | 0% | 80% | N/A | 0.362 | 0.358 |
| G2 | plateauer | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.561 | 0.402 |
| G2 | plateauer | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.558 | 0.4 |
| G2 | plateauer | bayesian_router | 40% | 0% | 0% | 10% | 40% | 452.0 | 0.869 | 0.655 |
| G2 | forgetter | reference | 70% | 30% | 0% | 0% | 0% | N/A | 0.0 | 0.147 |
| G2 | forgetter | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.133 |
| G2 | forgetter | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.135 |
| G2 | forgetter | bayesian_router | 0% | 100% | 0% | 0% | 0% | N/A | 0.0 | 0.174 |
| G2 | asymmetric | reference | 40% | 0% | 0% | 0% | 30% | 344.3 | 0.806 | 0.623 |
| G2 | asymmetric | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.732 | 0.542 |
| G2 | asymmetric | hybrid_router | 40% | 0% | 0% | 0% | 30% | 344.3 | 0.806 | 0.623 |
| G2 | asymmetric | bayesian_router | 30% | 0% | 10% | 0% | 20% | 490.0 | 0.823 | 0.651 |
| G2 | careless | reference | 10% | 0% | 0% | 0% | 50% | 416.5 | 0.503 | 0.407 |
| G2 | careless | tdp | 40% | 10% | 40% | 0% | 0% | 181.0 | 0.921 | 0.603 |
| G2 | careless | hybrid_router | 50% | 30% | 20% | 0% | 0% | N/A | 0.927 | 0.61 |
| G2 | careless | bayesian_router | 0% | 0% | 20% | 0% | 10% | 394.3 | 0.953 | 0.612 |
| G2 | slow_forgetter | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.138 |
| G2 | slow_forgetter | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.134 |
| G2 | slow_forgetter | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.138 |
| G2 | slow_forgetter | bayesian_router | 70% | 0% | 0% | 0% | 30% | N/A | 0.0 | 0.173 |
| G2 | careless_forgetter | reference | 40% | 30% | 0% | 0% | 30% | N/A | 0.0 | 0.138 |
| G2 | careless_forgetter | tdp | 60% | 40% | 0% | 0% | 0% | N/A | 0.0 | 0.162 |
| G2 | careless_forgetter | hybrid_router | 50% | 50% | 0% | 0% | 0% | N/A | 0.0 | 0.136 |
| G2 | careless_forgetter | bayesian_router | 0% | 40% | 0% | 10% | 50% | N/A | 0.0 | 0.169 |
| G2 | asymmetric_forgetter | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.147 |
| G2 | asymmetric_forgetter | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.133 |
| G2 | asymmetric_forgetter | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.147 |
| G2 | asymmetric_forgetter | bayesian_router | 80% | 0% | 0% | 0% | 20% | N/A | 0.0 | 0.171 |
| G2 | slow_asymmetric | reference | 0% | 0% | 0% | 0% | 100% | N/A | 0.24 | 0.293 |
| G2 | slow_asymmetric | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.509 | 0.359 |
| G2 | slow_asymmetric | hybrid_router | 0% | 0% | 0% | 0% | 100% | N/A | 0.24 | 0.293 |
| G2 | slow_asymmetric | bayesian_router | 0% | 0% | 0% | 0% | 100% | N/A | 0.597 | 0.498 |
| G2 | plateauer_careless | reference | 10% | 0% | 0% | 0% | 90% | N/A | 0.177 | 0.243 |
| G2 | plateauer_careless | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.729 | 0.482 |
| G2 | plateauer_careless | hybrid_router | 90% | 0% | 0% | 0% | 10% | N/A | 0.754 | 0.498 |
| G2 | plateauer_careless | bayesian_router | 10% | 0% | 10% | 0% | 50% | 518.7 | 0.894 | 0.59 |
| G2 | pronunciation-only-weak | reference | 60% | 0% | 0% | 0% | 40% | N/A | 0.729 | 0.581 |
| G2 | pronunciation-only-weak | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.762 | 0.555 |
| G2 | pronunciation-only-weak | hybrid_router | 60% | 0% | 0% | 0% | 40% | N/A | 0.729 | 0.581 |
| G2 | pronunciation-only-weak | bayesian_router | 40% | 0% | 0% | 0% | 50% | 579.0 | 0.837 | 0.647 |
| G2 | grammar-only-weak | reference | 50% | 0% | 0% | 0% | 50% | N/A | 0.661 | 0.548 |
| G2 | grammar-only-weak | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.682 | 0.506 |
| G2 | grammar-only-weak | hybrid_router | 50% | 0% | 0% | 0% | 50% | N/A | 0.661 | 0.548 |
| G2 | grammar-only-weak | bayesian_router | 80% | 0% | 0% | 0% | 20% | N/A | 0.848 | 0.646 |
| G2 | gamma_chi_pronunciation_plateau | reference | 10% | 0% | 0% | 0% | 90% | N/A | 0.419 | 0.38 |
| G2 | gamma_chi_pronunciation_plateau | tdp | 90% | 0% | 0% | 0% | 10% | N/A | 0.589 | 0.425 |
| G2 | gamma_chi_pronunciation_plateau | hybrid_router | 10% | 0% | 0% | 0% | 90% | N/A | 0.419 | 0.38 |
| G2 | gamma_chi_pronunciation_plateau | bayesian_router | 20% | 0% | 0% | 0% | 80% | N/A | 0.576 | 0.461 |
| G2 | high_reading_low_speaking | reference | 0% | 0% | 0% | 0% | 100% | N/A | 0.554 | 0.484 |
| G2 | high_reading_low_speaking | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.704 | 0.555 |
| G2 | high_reading_low_speaking | hybrid_router | 0% | 0% | 0% | 0% | 100% | N/A | 0.554 | 0.484 |
| G2 | high_reading_low_speaking | bayesian_router | 40% | 0% | 0% | 10% | 50% | N/A | 0.807 | 0.649 |
| G2 | grammar_case_plateau | reference | 0% | 0% | 0% | 0% | 100% | N/A | 0.439 | 0.401 |
| G2 | grammar_case_plateau | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.56 | 0.428 |
| G2 | grammar_case_plateau | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.568 | 0.425 |
| G2 | grammar_case_plateau | bayesian_router | 40% | 0% | 0% | 0% | 60% | N/A | 0.647 | 0.521 |
| G2 | listening_good_speaking_bad | reference | 50% | 0% | 0% | 0% | 50% | N/A | 0.616 | 0.53 |
| G2 | listening_good_speaking_bad | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.737 | 0.565 |
| G2 | listening_good_speaking_bad | hybrid_router | 50% | 0% | 0% | 0% | 50% | N/A | 0.616 | 0.53 |
| G2 | listening_good_speaking_bad | bayesian_router | 70% | 0% | 0% | 0% | 20% | 465.0 | 0.909 | 0.675 |
| G2 | conversation_anxiety | reference | 0% | 0% | 10% | 0% | 90% | N/A | 0.202 | 0.23 |
| G2 | conversation_anxiety | tdp | 50% | 0% | 20% | 0% | 10% | 379.0 | 0.915 | 0.575 |
| G2 | conversation_anxiety | hybrid_router | 80% | 0% | 20% | 0% | 0% | N/A | 0.931 | 0.59 |
| G2 | conversation_anxiety | bayesian_router | 0% | 0% | 0% | 0% | 100% | N/A | 0.677 | 0.47 |
| G2 | forgetter_with_pronunciation_weakness | reference | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.141 |
| G2 | forgetter_with_pronunciation_weakness | tdp | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.134 |
| G2 | forgetter_with_pronunciation_weakness | hybrid_router | 100% | 0% | 0% | 0% | 0% | N/A | 0.0 | 0.135 |
| G2 | forgetter_with_pronunciation_weakness | bayesian_router | 90% | 10% | 0% | 0% | 0% | N/A | 0.0 | 0.16 |

## Failure Diagnostics Sample

### tdp on fast (Gate A)
```json
{
  "reason": "ret_60d=0.90 < 0.9"
}
```

### hybrid_router on fast (Gate A)
```json
{
  "reason": "ret_60d=0.89 < 0.9"
}
```

### tdp on slow (Gate A)
```json
{
  "unmastered": []
}
```

### reference on plateauer (Gate A)
```json
{
  "unmastered": []
}
```

### tdp on plateauer (Gate A)
```json
{
  "unmastered": []
}
```

### hybrid_router on plateauer (Gate A)
```json
{
  "unmastered": []
}
```

### reference on forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### tdp on forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### hybrid_router on forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### bayesian_router on forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### reference on asymmetric (Gate A)
```json
{
  "unmastered": []
}
```

### tdp on asymmetric (Gate A)
```json
{
  "unmastered": []
}
```

### hybrid_router on asymmetric (Gate A)
```json
{
  "unmastered": []
}
```

### reference on careless (Gate A)
```json
{
  "reason": "trans=0.56 < 0.6"
}
```

### tdp on careless (Gate A)
```json
{
  "reason": "trans=0.56 < 0.6"
}
```

### hybrid_router on careless (Gate A)
```json
{
  "reason": "trans=0.52 < 0.6"
}
```

### bayesian_router on careless (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u02.conversation",
      "dim": "listening",
      "theta": 0.9999999999999999,
      "attempts": 411,
      "zpd_count": 327,
      "bridge_count": 25,
      "at_level_count": 7,
      "production_count": 406,
      "mistakes": 85,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        1,
        0,
        0,
        0,
        1
      ]
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on slow_forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.88"
}
```

### tdp on slow_forgetter (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.5151194567313988,
      "attempts": 64,
      "zpd_count": 35,
      "bridge_count": 7,
      "at_level_count": 13,
      "production_count": 64,
      "mistakes": 24,
      "last_10_outcomes": [
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.5618670263665086,
      "attempts": 71,
      "zpd_count": 41,
      "bridge_count": 7,
      "at_level_count": 14,
      "production_count": 40,
      "mistakes": 26,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.4932420236207147,
      "attempts": 54,
      "zpd_count": 29,
      "bridge_count": 5,
      "at_level_count": 8,
      "production_count": 0,
      "mistakes": 19,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1
      ]
    }
  ]
}
```

### hybrid_router on slow_forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.88"
}
```

### bayesian_router on slow_forgetter (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.9997481520258106,
      "attempts": 97,
      "zpd_count": 62,
      "bridge_count": 10,
      "at_level_count": 0,
      "production_count": 97,
      "mistakes": 26,
      "last_10_outcomes": [
        0,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        0
      ]
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.9760165116964251,
      "attempts": 44,
      "zpd_count": 31,
      "bridge_count": 3,
      "at_level_count": 2,
      "production_count": 29,
      "mistakes": 11,
      "last_10_outcomes": [
        0,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.875903616460362,
      "attempts": 23,
      "zpd_count": 13,
      "bridge_count": 5,
      "at_level_count": 2,
      "production_count": 0,
      "mistakes": 7,
      "last_10_outcomes": [
        1,
        0,
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on careless_forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### tdp on careless_forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### hybrid_router on careless_forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### bayesian_router on careless_forgetter (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.9999999999881531,
      "attempts": 108,
      "zpd_count": 68,
      "bridge_count": 13,
      "at_level_count": 4,
      "production_count": 0,
      "mistakes": 28,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on asymmetric_forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### tdp on asymmetric_forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### hybrid_router on asymmetric_forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### bayesian_router on asymmetric_forgetter (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### reference on slow_asymmetric (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.08970509499190697,
      "attempts": 16,
      "zpd_count": 9,
      "bridge_count": 2,
      "at_level_count": 2,
      "production_count": 16,
      "mistakes": 5,
      "last_10_outcomes": [
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0819420135562357,
      "attempts": 16,
      "zpd_count": 10,
      "bridge_count": 2,
      "at_level_count": 2,
      "production_count": 16,
      "mistakes": 6,
      "last_10_outcomes": [
        0,
        0,
        1,
        0,
        1,
        1,
        0,
        0,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on slow_asymmetric (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.29621073983675095,
      "attempts": 80,
      "zpd_count": 45,
      "bridge_count": 4,
      "at_level_count": 17,
      "production_count": 80,
      "mistakes": 33,
      "last_10_outcomes": [
        0,
        0,
        1,
        1,
        0,
        0,
        0,
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.3305686313348232,
      "attempts": 57,
      "zpd_count": 35,
      "bridge_count": 5,
      "at_level_count": 8,
      "production_count": 31,
      "mistakes": 17,
      "last_10_outcomes": [
        1,
        1,
        0,
        0,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.4420399419423719,
      "attempts": 44,
      "zpd_count": 21,
      "bridge_count": 8,
      "at_level_count": 5,
      "production_count": 0,
      "mistakes": 15,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### hybrid_router on slow_asymmetric (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.5322420894140781,
      "attempts": 154,
      "zpd_count": 92,
      "bridge_count": 13,
      "at_level_count": 25,
      "production_count": 154,
      "mistakes": 55,
      "last_10_outcomes": [
        1,
        0,
        1,
        0,
        1,
        1,
        0,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.597699180776888,
      "attempts": 128,
      "zpd_count": 80,
      "bridge_count": 12,
      "at_level_count": 17,
      "production_count": 128,
      "mistakes": 42,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        0,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.09220918630649161,
      "attempts": 7,
      "zpd_count": 5,
      "bridge_count": 1,
      "at_level_count": 1,
      "production_count": 0,
      "mistakes": 1,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        1,
        1
      ]
    }
  ]
}
```

### bayesian_router on slow_asymmetric (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.6044800698934826,
      "attempts": 143,
      "zpd_count": 108,
      "bridge_count": 10,
      "at_level_count": 2,
      "production_count": 143,
      "mistakes": 31,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.49894757486595653,
      "attempts": 92,
      "zpd_count": 62,
      "bridge_count": 8,
      "at_level_count": 4,
      "production_count": 66,
      "mistakes": 24,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        0
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.7102736131753217,
      "attempts": 78,
      "zpd_count": 60,
      "bridge_count": 3,
      "at_level_count": 2,
      "production_count": 0,
      "mistakes": 16,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    }
  ]
}
```

### reference on plateauer_careless (Gate A)
```json
{
  "reason": "trans=0.58 < 0.6"
}
```

### tdp on plateauer_careless (Gate A)
```json
{
  "reason": "trans=0.57 < 0.6"
}
```

### hybrid_router on plateauer_careless (Gate A)
```json
{
  "reason": "trans=0.56 < 0.6"
}
```

### bayesian_router on plateauer_careless (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.7018449470397861,
      "attempts": 13,
      "zpd_count": 13,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.8378253700627329,
      "attempts": 21,
      "zpd_count": 14,
      "bridge_count": 1,
      "at_level_count": 4,
      "production_count": 11,
      "mistakes": 7,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        0,
        0,
        0,
        0
      ]
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on pronunciation-only-weak (Gate A)
```json
{
  "unmastered": []
}
```

### tdp on pronunciation-only-weak (Gate A)
```json
{
  "unmastered": []
}
```

### hybrid_router on pronunciation-only-weak (Gate A)
```json
{
  "unmastered": []
}
```

### bayesian_router on pronunciation-only-weak (Gate A)
```json
{
  "reason": "trans=0.64 < 0.65"
}
```

### reference on grammar-only-weak (Gate A)
```json
{
  "unmastered": []
}
```

### tdp on grammar-only-weak (Gate A)
```json
{
  "unmastered": []
}
```

### hybrid_router on grammar-only-weak (Gate A)
```json
{
  "unmastered": []
}
```

### bayesian_router on grammar-only-weak (Gate A)
```json
{
  "unmastered": []
}
```

### reference on gamma_chi_pronunciation_plateau (Gate A)
```json
{
  "unmastered": []
}
```

### tdp on gamma_chi_pronunciation_plateau (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.25629279384190257,
      "attempts": 34,
      "zpd_count": 16,
      "bridge_count": 3,
      "at_level_count": 9,
      "production_count": 0,
      "mistakes": 15,
      "last_10_outcomes": [
        0,
        0,
        1,
        1,
        0,
        0,
        0,
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.12192786662643643,
      "attempts": 16,
      "zpd_count": 6,
      "bridge_count": 4,
      "at_level_count": 2,
      "production_count": 0,
      "mistakes": 5,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### hybrid_router on gamma_chi_pronunciation_plateau (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.13932882587708312,
      "attempts": 68,
      "zpd_count": 37,
      "bridge_count": 8,
      "at_level_count": 10,
      "production_count": 68,
      "mistakes": 29,
      "last_10_outcomes": [
        1,
        1,
        0,
        1,
        1,
        0,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.5233250197011772,
      "attempts": 44,
      "zpd_count": 30,
      "bridge_count": 7,
      "at_level_count": 4,
      "production_count": 44,
      "mistakes": 12,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        0,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### bayesian_router on gamma_chi_pronunciation_plateau (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.9930599786485588,
      "attempts": 36,
      "zpd_count": 32,
      "bridge_count": 0,
      "at_level_count": 2,
      "production_count": 36,
      "mistakes": 4,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.9886429434906518,
      "attempts": 33,
      "zpd_count": 31,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 33,
      "mistakes": 2,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.9991669407367108,
      "attempts": 52,
      "zpd_count": 47,
      "bridge_count": 2,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 8,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    }
  ]
}
```

### reference on high_reading_low_speaking (Gate A)
```json
{
  "unmastered": []
}
```

### tdp on high_reading_low_speaking (Gate A)
```json
{
  "unmastered": []
}
```

### hybrid_router on high_reading_low_speaking (Gate A)
```json
{
  "unmastered": []
}
```

### bayesian_router on high_reading_low_speaking (Gate A)
```json
{
  "unmastered": []
}
```

### reference on grammar_case_plateau (Gate A)
```json
{
  "unmastered": []
}
```

### tdp on grammar_case_plateau (Gate A)
```json
{
  "unmastered": []
}
```

### hybrid_router on grammar_case_plateau (Gate A)
```json
{
  "unmastered": []
}
```

### bayesian_router on grammar_case_plateau (Gate A)
```json
{
  "unmastered": []
}
```

### reference on listening_good_speaking_bad (Gate A)
```json
{
  "unmastered": []
}
```

### tdp on listening_good_speaking_bad (Gate A)
```json
{
  "unmastered": []
}
```

### hybrid_router on listening_good_speaking_bad (Gate A)
```json
{
  "unmastered": []
}
```

### reference on conversation_anxiety (Gate A)
```json
{
  "reason": "trans=0.55 < 0.58"
}
```

### tdp on conversation_anxiety (Gate A)
```json
{
  "reason": "trans=0.58 < 0.58"
}
```

### hybrid_router on conversation_anxiety (Gate A)
```json
{
  "reason": "trans=0.57 < 0.58"
}
```

### bayesian_router on conversation_anxiety (Gate A)
```json
{
  "unmastered": [
    {
      "concept": "a1.u03.pronunciation",
      "dim": "pronunciation",
      "theta": 0.9999999999999998,
      "attempts": 156,
      "zpd_count": 91,
      "bridge_count": 21,
      "at_level_count": 6,
      "production_count": 156,
      "mistakes": 49,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        0,
        0,
        0,
        0,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on forgetter_with_pronunciation_weakness (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### tdp on forgetter_with_pronunciation_weakness (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### hybrid_router on forgetter_with_pronunciation_weakness (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### bayesian_router on forgetter_with_pronunciation_weakness (Gate A)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### reference on fast (Gate C2)
```json
{
  "reason": "ret_60d=0.76 < 0.9"
}
```

### tdp on fast (Gate C2)
```json
{
  "reason": "ret_60d=0.72 < 0.9"
}
```

### hybrid_router on fast (Gate C2)
```json
{
  "reason": "ret_60d=0.74 < 0.9"
}
```

### bayesian_router on fast (Gate C2)
```json
{
  "reason": "ret_60d=0.86 < 0.9"
}
```

### reference on slow (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on slow (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on slow (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on slow (Gate C2)
```json
{
  "unmastered": []
}
```

### reference on plateauer (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on plateauer (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on plateauer (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on plateauer (Gate C2)
```json
{
  "unmastered": []
}
```

### reference on forgetter (Gate C2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### tdp on forgetter (Gate C2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### hybrid_router on forgetter (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on forgetter (Gate C2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### reference on asymmetric (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on asymmetric (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on asymmetric (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on asymmetric (Gate C2)
```json
{
  "unmastered": []
}
```

### reference on careless (Gate C2)
```json
{
  "reason": "trans=0.56 < 0.6"
}
```

### tdp on careless (Gate C2)
```json
{
  "reason": "trans=0.60 < 0.6"
}
```

### bayesian_router on careless (Gate C2)
```json
{
  "reason": "trans=0.58 < 0.6"
}
```

### reference on slow_forgetter (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on slow_forgetter (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on slow_forgetter (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on slow_forgetter (Gate C2)
```json
{
  "reason": "ret_60d=0.00 < 0.88"
}
```

### reference on careless_forgetter (Gate C2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### tdp on careless_forgetter (Gate C2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### hybrid_router on careless_forgetter (Gate C2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### bayesian_router on careless_forgetter (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.9072891608347858,
      "attempts": 16,
      "zpd_count": 6,
      "bridge_count": 2,
      "at_level_count": 4,
      "production_count": 0,
      "mistakes": 6,
      "last_10_outcomes": [
        0,
        0,
        1,
        1,
        0,
        0,
        0,
        0,
        0,
        0,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on asymmetric_forgetter (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on asymmetric_forgetter (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on asymmetric_forgetter (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on asymmetric_forgetter (Gate C2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### reference on slow_asymmetric (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.3982947562450267,
      "attempts": 38,
      "zpd_count": 24,
      "bridge_count": 2,
      "at_level_count": 3,
      "production_count": 0,
      "mistakes": 11,
      "last_10_outcomes": [
        0,
        0,
        1,
        0,
        1,
        1,
        1,
        0,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.36086930860279165,
      "attempts": 66,
      "zpd_count": 38,
      "bridge_count": 3,
      "at_level_count": 10,
      "production_count": 66,
      "mistakes": 25,
      "last_10_outcomes": [
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on slow_asymmetric (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on slow_asymmetric (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.3982947562450267,
      "attempts": 38,
      "zpd_count": 24,
      "bridge_count": 2,
      "at_level_count": 3,
      "production_count": 0,
      "mistakes": 11,
      "last_10_outcomes": [
        0,
        0,
        1,
        0,
        1,
        1,
        1,
        0,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.36086930860279165,
      "attempts": 66,
      "zpd_count": 38,
      "bridge_count": 3,
      "at_level_count": 10,
      "production_count": 66,
      "mistakes": 25,
      "last_10_outcomes": [
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### bayesian_router on slow_asymmetric (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.7093834331422715,
      "attempts": 169,
      "zpd_count": 116,
      "bridge_count": 11,
      "at_level_count": 6,
      "production_count": 169,
      "mistakes": 45,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        0,
        1,
        0,
        0,
        1
      ]
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.7055945920390968,
      "attempts": 211,
      "zpd_count": 156,
      "bridge_count": 19,
      "at_level_count": 8,
      "production_count": 211,
      "mistakes": 51,
      "last_10_outcomes": [
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        0
      ]
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on plateauer_careless (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on plateauer_careless (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on plateauer_careless (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### bayesian_router on plateauer_careless (Gate C2)
```json
{
  "reason": "trans=0.57 < 0.6"
}
```

### reference on pronunciation-only-weak (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on pronunciation-only-weak (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on pronunciation-only-weak (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on pronunciation-only-weak (Gate C2)
```json
{
  "unmastered": []
}
```

### reference on grammar-only-weak (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on grammar-only-weak (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on grammar-only-weak (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on grammar-only-weak (Gate C2)
```json
{
  "reason": "trans=0.65 < 0.65"
}
```

### reference on gamma_chi_pronunciation_plateau (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.08382028633973047,
      "attempts": 6,
      "zpd_count": 4,
      "bridge_count": 1,
      "at_level_count": 1,
      "production_count": 6,
      "mistakes": 1,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.2289440141227078,
      "attempts": 16,
      "zpd_count": 10,
      "bridge_count": 2,
      "at_level_count": 2,
      "production_count": 16,
      "mistakes": 5,
      "last_10_outcomes": [
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.16213626132229492,
      "attempts": 10,
      "zpd_count": 6,
      "bridge_count": 2,
      "at_level_count": 1,
      "production_count": 0,
      "mistakes": 3,
      "last_10_outcomes": [
        1,
        0,
        1,
        0,
        1,
        1,
        1,
        0,
        1,
        1
      ]
    }
  ]
}
```

### tdp on gamma_chi_pronunciation_plateau (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on gamma_chi_pronunciation_plateau (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.08382028633973047,
      "attempts": 6,
      "zpd_count": 4,
      "bridge_count": 1,
      "at_level_count": 1,
      "production_count": 6,
      "mistakes": 1,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.2289440141227078,
      "attempts": 16,
      "zpd_count": 10,
      "bridge_count": 2,
      "at_level_count": 2,
      "production_count": 16,
      "mistakes": 5,
      "last_10_outcomes": [
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.16213626132229492,
      "attempts": 10,
      "zpd_count": 6,
      "bridge_count": 2,
      "at_level_count": 1,
      "production_count": 0,
      "mistakes": 3,
      "last_10_outcomes": [
        1,
        0,
        1,
        0,
        1,
        1,
        1,
        0,
        1,
        1
      ]
    }
  ]
}
```

### bayesian_router on gamma_chi_pronunciation_plateau (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.7042392387854504,
      "attempts": 64,
      "zpd_count": 51,
      "bridge_count": 3,
      "at_level_count": 2,
      "production_count": 0,
      "mistakes": 13,
      "last_10_outcomes": [
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.5945891255009865,
      "attempts": 48,
      "zpd_count": 36,
      "bridge_count": 2,
      "at_level_count": 4,
      "production_count": 0,
      "mistakes": 11,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        0,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on high_reading_low_speaking (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on high_reading_low_speaking (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on high_reading_low_speaking (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on high_reading_low_speaking (Gate C2)
```json
{
  "unmastered": []
}
```

### reference on grammar_case_plateau (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on grammar_case_plateau (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.606709936559556,
      "attempts": 47,
      "zpd_count": 23,
      "bridge_count": 8,
      "at_level_count": 9,
      "production_count": 47,
      "mistakes": 17,
      "last_10_outcomes": [
        1,
        1,
        0,
        0,
        1,
        1,
        0,
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.14272322730223813,
      "attempts": 44,
      "zpd_count": 26,
      "bridge_count": 5,
      "at_level_count": 10,
      "production_count": 0,
      "mistakes": 15,
      "last_10_outcomes": [
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    }
  ]
}
```

### hybrid_router on grammar_case_plateau (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.2923443615949503,
      "attempts": 17,
      "zpd_count": 13,
      "bridge_count": 1,
      "at_level_count": 3,
      "production_count": 17,
      "mistakes": 4,
      "last_10_outcomes": [
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.2908322803210745,
      "attempts": 17,
      "zpd_count": 8,
      "bridge_count": 2,
      "at_level_count": 3,
      "production_count": 17,
      "mistakes": 7,
      "last_10_outcomes": [
        0,
        0,
        1,
        1,
        1,
        1,
        0,
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### bayesian_router on grammar_case_plateau (Gate C2)
```json
{
  "unmastered": []
}
```

### reference on listening_good_speaking_bad (Gate C2)
```json
{
  "unmastered": []
}
```

### tdp on listening_good_speaking_bad (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on listening_good_speaking_bad (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on listening_good_speaking_bad (Gate C2)
```json
{
  "unmastered": []
}
```

### reference on conversation_anxiety (Gate C2)
```json
{
  "reason": "trans=0.56 < 0.58"
}
```

### tdp on conversation_anxiety (Gate C2)
```json
{
  "reason": "trans=0.51 < 0.58"
}
```

### hybrid_router on conversation_anxiety (Gate C2)
```json
{
  "reason": "trans=0.57 < 0.58"
}
```

### bayesian_router on conversation_anxiety (Gate C2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.9977843189919587,
      "attempts": 25,
      "zpd_count": 15,
      "bridge_count": 4,
      "at_level_count": 2,
      "production_count": 0,
      "mistakes": 7,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.6967891219795135,
      "attempts": 7,
      "zpd_count": 7,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 3,
      "mistakes": 0,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on forgetter_with_pronunciation_weakness (Gate C2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### tdp on forgetter_with_pronunciation_weakness (Gate C2)
```json
{
  "unmastered": []
}
```

### hybrid_router on forgetter_with_pronunciation_weakness (Gate C2)
```json
{
  "unmastered": []
}
```

### bayesian_router on forgetter_with_pronunciation_weakness (Gate C2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### reference on fast (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u01.vocabulary",
      "dim": "vocabulary",
      "theta": 0.9999999999999999,
      "attempts": 5387,
      "zpd_count": 3941,
      "bridge_count": 689,
      "at_level_count": 3491,
      "production_count": 0,
      "mistakes": 1274,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        1,
        0,
        0,
        1,
        1
      ]
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on fast (Gate G2)
```json
{
  "reason": "ret_60d=0.87 < 0.9"
}
```

### hybrid_router on fast (Gate G2)
```json
{
  "reason": "ret_60d=0.88 < 0.9"
}
```

### reference on slow (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u01.vocabulary",
      "dim": "listening",
      "theta": 0.9999999999999997,
      "attempts": 5377,
      "zpd_count": 3732,
      "bridge_count": 672,
      "at_level_count": 2837,
      "production_count": 5077,
      "mistakes": 1382,
      "last_10_outcomes": [
        0,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        0
      ]
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on slow (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on slow (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u01.vocabulary",
      "dim": "vocabulary",
      "theta": 0.9999999999999997,
      "attempts": 2781,
      "zpd_count": 2106,
      "bridge_count": 376,
      "at_level_count": 1438,
      "production_count": 0,
      "mistakes": 601,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        0,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u01.vocabulary",
      "dim": "listening",
      "theta": 0.9999999999999997,
      "attempts": 3219,
      "zpd_count": 2328,
      "bridge_count": 462,
      "at_level_count": 1512,
      "production_count": 2919,
      "mistakes": 755,
      "last_10_outcomes": [
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### bayesian_router on slow (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.9999999999999997,
      "attempts": 2198,
      "zpd_count": 1688,
      "bridge_count": 192,
      "at_level_count": 881,
      "production_count": 2051,
      "mistakes": 491,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on plateauer (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.7444750533706858,
      "attempts": 16,
      "zpd_count": 12,
      "bridge_count": 2,
      "at_level_count": 2,
      "production_count": 0,
      "mistakes": 2,
      "last_10_outcomes": [
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.7340475013759622,
      "attempts": 16,
      "zpd_count": 12,
      "bridge_count": 1,
      "at_level_count": 2,
      "production_count": 16,
      "mistakes": 3,
      "last_10_outcomes": [
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on plateauer (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on plateauer (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on plateauer (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.9990427995120137,
      "attempts": 540,
      "zpd_count": 419,
      "bridge_count": 43,
      "at_level_count": 240,
      "production_count": 0,
      "mistakes": 120,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        0
      ]
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### tdp on forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on forgetter (Gate G2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### reference on asymmetric (Gate G2)
```json
{
  "unmastered": []
}
```

### tdp on asymmetric (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on asymmetric (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on asymmetric (Gate G2)
```json
{
  "reason": "trans=0.65 < 0.65"
}
```

### reference on careless (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u01.vocabulary",
      "dim": "vocabulary",
      "theta": 0.9999999999999999,
      "attempts": 5371,
      "zpd_count": 3270,
      "bridge_count": 847,
      "at_level_count": 2348,
      "production_count": 0,
      "mistakes": 1636,
      "last_10_outcomes": [
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on careless (Gate G2)
```json
{
  "reason": "trans=0.56 < 0.6"
}
```

### hybrid_router on careless (Gate G2)
```json
{
  "reason": "ret_60d=0.89 < 0.9"
}
```

### bayesian_router on careless (Gate G2)
```json
{
  "reason": "trans=0.58 < 0.6"
}
```

### reference on slow_forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### tdp on slow_forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on slow_forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on slow_forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### reference on careless_forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### tdp on careless_forgetter (Gate G2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### hybrid_router on careless_forgetter (Gate G2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```

### bayesian_router on careless_forgetter (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.9991370734116531,
      "attempts": 29,
      "zpd_count": 21,
      "bridge_count": 2,
      "at_level_count": 2,
      "production_count": 29,
      "mistakes": 8,
      "last_10_outcomes": [
        0,
        0,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on asymmetric_forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### tdp on asymmetric_forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on asymmetric_forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on asymmetric_forgetter (Gate G2)
```json
{
  "unmastered": []
}
```

### reference on slow_asymmetric (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u01.vocabulary",
      "dim": "vocabulary",
      "theta": 0.9999999999999997,
      "attempts": 5363,
      "zpd_count": 3881,
      "bridge_count": 701,
      "at_level_count": 3441,
      "production_count": 0,
      "mistakes": 1289,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        0
      ]
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on slow_asymmetric (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on slow_asymmetric (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.17564480251541606,
      "attempts": 36,
      "zpd_count": 18,
      "bridge_count": 3,
      "at_level_count": 5,
      "production_count": 36,
      "mistakes": 15,
      "last_10_outcomes": [
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.1941605671785379,
      "attempts": 30,
      "zpd_count": 19,
      "bridge_count": 2,
      "at_level_count": 4,
      "production_count": 30,
      "mistakes": 10,
      "last_10_outcomes": [
        1,
        1,
        0,
        0,
        0,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.10275883681572634,
      "attempts": 6,
      "zpd_count": 6,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### bayesian_router on slow_asymmetric (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.9860775789374551,
      "attempts": 50,
      "zpd_count": 42,
      "bridge_count": 0,
      "at_level_count": 24,
      "production_count": 0,
      "mistakes": 7,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        0,
        0,
        0,
        0,
        1
      ]
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on plateauer_careless (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u01.vocabulary",
      "dim": "listening",
      "theta": 0.9999999999999996,
      "attempts": 5369,
      "zpd_count": 3098,
      "bridge_count": 864,
      "at_level_count": 1895,
      "production_count": 5069,
      "mistakes": 1727,
      "last_10_outcomes": [
        0,
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on plateauer_careless (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on plateauer_careless (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on plateauer_careless (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.03416224578485123,
      "attempts": 5,
      "zpd_count": 4,
      "bridge_count": 1,
      "at_level_count": 0,
      "production_count": 5,
      "mistakes": 1,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.009834757956609125,
      "attempts": 1,
      "zpd_count": 1,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 1,
      "mistakes": 0,
      "last_10_outcomes": [
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on pronunciation-only-weak (Gate G2)
```json
{
  "unmastered": []
}
```

### tdp on pronunciation-only-weak (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on pronunciation-only-weak (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on pronunciation-only-weak (Gate G2)
```json
{
  "unmastered": []
}
```

### reference on grammar-only-weak (Gate G2)
```json
{
  "unmastered": []
}
```

### tdp on grammar-only-weak (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on grammar-only-weak (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on grammar-only-weak (Gate G2)
```json
{
  "unmastered": []
}
```

### reference on gamma_chi_pronunciation_plateau (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.6112612605618356,
      "attempts": 64,
      "zpd_count": 37,
      "bridge_count": 1,
      "at_level_count": 11,
      "production_count": 64,
      "mistakes": 23,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        0,
        1
      ]
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.9882335486180894,
      "attempts": 32,
      "zpd_count": 26,
      "bridge_count": 3,
      "at_level_count": 4,
      "production_count": 32,
      "mistakes": 5,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on gamma_chi_pronunciation_plateau (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on gamma_chi_pronunciation_plateau (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.9807782062084653,
      "attempts": 232,
      "zpd_count": 148,
      "bridge_count": 29,
      "at_level_count": 84,
      "production_count": 0,
      "mistakes": 65,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        0,
        1,
        1,
        1,
        0
      ]
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.9891330760600257,
      "attempts": 280,
      "zpd_count": 185,
      "bridge_count": 37,
      "at_level_count": 115,
      "production_count": 0,
      "mistakes": 76,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### bayesian_router on gamma_chi_pronunciation_plateau (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u03.pronunciation",
      "dim": "pronunciation",
      "theta": 0.9999999999999976,
      "attempts": 2460,
      "zpd_count": 1893,
      "bridge_count": 218,
      "at_level_count": 498,
      "production_count": 2460,
      "mistakes": 550,
      "last_10_outcomes": [
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on high_reading_low_speaking (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.8496569408147873,
      "attempts": 520,
      "zpd_count": 299,
      "bridge_count": 47,
      "at_level_count": 132,
      "production_count": 520,
      "mistakes": 191,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.9978283083928778,
      "attempts": 202,
      "zpd_count": 148,
      "bridge_count": 14,
      "at_level_count": 64,
      "production_count": 202,
      "mistakes": 47,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on high_reading_low_speaking (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on high_reading_low_speaking (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.8496569408147873,
      "attempts": 520,
      "zpd_count": 299,
      "bridge_count": 47,
      "at_level_count": 132,
      "production_count": 520,
      "mistakes": 191,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.9978283083928778,
      "attempts": 202,
      "zpd_count": 148,
      "bridge_count": 14,
      "at_level_count": 64,
      "production_count": 202,
      "mistakes": 47,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### bayesian_router on high_reading_low_speaking (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.9999999999999999,
      "attempts": 1626,
      "zpd_count": 1225,
      "bridge_count": 150,
      "at_level_count": 666,
      "production_count": 1626,
      "mistakes": 379,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        1,
        0,
        0,
        0,
        1
      ]
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on grammar_case_plateau (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u01.vocabulary",
      "dim": "vocabulary",
      "theta": 0.9999999999999998,
      "attempts": 2753,
      "zpd_count": 2056,
      "bridge_count": 397,
      "at_level_count": 1404,
      "production_count": 0,
      "mistakes": 608,
      "last_10_outcomes": [
        1,
        1,
        1,
        0,
        1,
        0,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u01.vocabulary",
      "dim": "listening",
      "theta": 0.9999999999999998,
      "attempts": 3247,
      "zpd_count": 2321,
      "bridge_count": 486,
      "at_level_count": 1460,
      "production_count": 2947,
      "mistakes": 769,
      "last_10_outcomes": [
        1,
        1,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u01.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u02.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u03.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### tdp on grammar_case_plateau (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on grammar_case_plateau (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on grammar_case_plateau (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.9999999999999998,
      "attempts": 1612,
      "zpd_count": 1242,
      "bridge_count": 123,
      "at_level_count": 497,
      "production_count": 1573,
      "mistakes": 362,
      "last_10_outcomes": [
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on listening_good_speaking_bad (Gate G2)
```json
{
  "unmastered": []
}
```

### tdp on listening_good_speaking_bad (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on listening_good_speaking_bad (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on listening_good_speaking_bad (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u04.grammar",
      "dim": "reading",
      "theta": 0.9999999999999998,
      "attempts": 2221,
      "zpd_count": 1702,
      "bridge_count": 187,
      "at_level_count": 1160,
      "production_count": 0,
      "mistakes": 505,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        0
      ]
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on conversation_anxiety (Gate G2)
```json
{
  "reason": "trans=0.56 < 0.58"
}
```

### tdp on conversation_anxiety (Gate G2)
```json
{
  "reason": "trans=0.56 < 0.58"
}
```

### hybrid_router on conversation_anxiety (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on conversation_anxiety (Gate G2)
```json
{
  "unmastered": [
    {
      "concept": "a1.u04.conversation",
      "dim": "listening",
      "theta": 0.9999999993148135,
      "attempts": 80,
      "zpd_count": 57,
      "bridge_count": 8,
      "at_level_count": 0,
      "production_count": 47,
      "mistakes": 21,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0
      ]
    },
    {
      "concept": "a1.u04.conversation",
      "dim": "grammar",
      "theta": 0.798075149239961,
      "attempts": 8,
      "zpd_count": 5,
      "bridge_count": 1,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 2,
      "last_10_outcomes": [
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        0,
        1,
        1
      ]
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u05.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "vocabulary",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.vocabulary",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.grammar",
      "dim": "reading",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "pronunciation",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.pronunciation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "speaking",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "listening",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    },
    {
      "concept": "a1.u06.conversation",
      "dim": "grammar",
      "theta": 0.0,
      "attempts": 0,
      "zpd_count": 0,
      "bridge_count": 0,
      "at_level_count": 0,
      "production_count": 0,
      "mistakes": 0,
      "last_10_outcomes": []
    }
  ]
}
```

### reference on forgetter_with_pronunciation_weakness (Gate G2)
```json
{
  "unmastered": []
}
```

### tdp on forgetter_with_pronunciation_weakness (Gate G2)
```json
{
  "unmastered": []
}
```

### hybrid_router on forgetter_with_pronunciation_weakness (Gate G2)
```json
{
  "unmastered": []
}
```

### bayesian_router on forgetter_with_pronunciation_weakness (Gate G2)
```json
{
  "reason": "ret_60d=0.00 < 0.9"
}
```
