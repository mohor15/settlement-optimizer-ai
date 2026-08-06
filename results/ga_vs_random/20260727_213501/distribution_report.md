==================================================
GA VS RANDOM DISTRIBUTION COMPARISON
==================================================

## EXPERIMENT CONFIGURATION

- Timestamp: 2026-07-27T21:57:57
- Number of trades: 50
- GA configuration:
  - population_size: 10
  - generations: 5
  - elitism_count: 2
  - tournament_size: 3
  - crossover_rate: 0.9
  - mutation_rate: 0.1
  - random_seed: 42
  - verbose: True
  - report_interval: 1
- Number of random baselines: 30
- Base random seed: 2026
- Number of frozen market events: 6
- Scenario reused (by GA workflow): False
- Frozen market scenario fingerprint: 1f882bfcc001aca07a99706e06331bf9c854d6a23986fa9a463871a68cf15a9f

## FAIRNESS VALIDATION

| Check | Result | Detail |
|---|---|---|
| Identical frozen market scenario | PASS | All 30 random run(s) share the GA's frozen scenario fingerprint. |
| Identical trade set | PASS | All 30 random run(s) evaluated the identical set of trade IDs as the GA. |
| Identical simulation config | PASS | Every random run was evaluated with the exact same SimulationConfig the GA used (unmutated across runs). |
| Identical optimisation targets | PASS | Every random run was evaluated with the exact same optimization_targets the GA used. |
| Same metrics pipeline | PASS | Every random run produced its metrics via SettlementSimulator -> MetricsEngine.compute() (the same SettlementMetrics pipeline the GA uses), through FitnessEvaluator.evaluate(). |
| Same FitnessEvaluator | PASS | src.comparison.random_baseline evaluates every random ordering via FitnessEvaluator. |
| No GAEngine | PASS | src.comparison.random_baseline does not import or reference GAEngine for any random run. |

**All fairness checks passed: True**

## SUMMARY STATISTICS

| Metric | GA | Random Mean | Random Median | Random Std | Random Min | Random Max | GA Percentile | GA Better Count | Effect Size |
|---|---|---|---|---|---|---|---|---|---|
| fitness | 99.8200 | 99.4059 | 99.5500 | 0.6419 | 96.4479 | 99.7750 | 100.0% | 30/30 | 0.6451 |
| peak_cash_usage | 1,469,501.5346 | 18,076,717.2866 | 16,973,188.0614 | 9,805,431.8240 | 1,238,973.3400 | 35,000,000.0000 | 96.7% | 29/30 | 1.6937 |
| cash_buffer | 27,373,907.3429 | 10,821,665.8176 | 11,870,220.8161 | 9,709,183.6026 | -5,534,696.0892 | 27,604,435.5375 | 96.7% | 29/30 | 1.7048 |
| liquidity_ratio | 19.6280 | 3.2504 | 1.6994 | 4.8410 | 0.8419 | 23.2801 | 96.7% | 29/30 | 3.3831 |
| dependency_blocks | 4.0000 | 9.5667 | 10.0000 | 1.7555 | 5.0000 | 12.0000 | 100.0% | 30/30 | 3.1711 |
| borrowed_cash | 0.0000 | 141,900.2549 | 0.0000 | 557,227.9806 | 0.0000 | 2,651,763.3519 | 6.7% | 2/30 | 0.2547 |
| total_penalty | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0% | 0/30 | N/A |

Effect size is a signed z-score, `(GA - random_mean) / random_std`, flipped in sign for lower-is-better metrics so that **positive always means GA performed better than the random-baseline mean**. `N/A` where random_std is zero/undefined or the GA value is not finite.

## RANKED TABLE

| Rank | Type | Fitness | Trade Ordering |
|---|---|---|---|
| 1 | GA | 99.8200 | [T000016, T000039, T000017, T000024, T000045, T000035, ...] |
| 2 | RANDOM (run 15, seed=2040) | 99.7750 | [T000018, T000007, T000020, T000019, T000008, T000010, ...] |
| 3 | RANDOM (run 6, seed=2031) | 99.6400 | [T000047, T000046, T000003, T000023, T000037, T000034, ...] |
| 4 | RANDOM (run 7, seed=2032) | 99.6400 | [T000017, T000001, T000034, T000031, T000041, T000018, ...] |
| 5 | RANDOM (run 14, seed=2039) | 99.6400 | [T000003, T000050, T000005, T000046, T000004, T000006, ...] |
| 6 | RANDOM (run 22, seed=2047) | 99.6400 | [T000021, T000025, T000048, T000039, T000002, T000040, ...] |
| 7 | RANDOM (run 25, seed=2050) | 99.6400 | [T000003, T000001, T000050, T000006, T000015, T000020, ...] |
| 8 | RANDOM (run 26, seed=2051) | 99.6400 | [T000039, T000005, T000004, T000048, T000025, T000017, ...] |
| 9 | RANDOM (run 27, seed=2052) | 99.6400 | [T000010, T000041, T000006, T000048, T000024, T000046, ...] |
| 10 | RANDOM (run 10, seed=2035) | 99.5950 | [T000026, T000015, T000033, T000027, T000035, T000028, ...] |
| 11 | RANDOM (run 12, seed=2037) | 99.5950 | [T000048, T000049, T000002, T000032, T000045, T000001, ...] |
| 12 | RANDOM (run 16, seed=2041) | 99.5950 | [T000044, T000005, T000033, T000002, T000001, T000037, ...] |
| 13 | RANDOM (run 28, seed=2053) | 99.5950 | [T000018, T000039, T000049, T000011, T000020, T000024, ...] |
| 14 | RANDOM (run 29, seed=2054) | 99.5950 | [T000004, T000031, T000033, T000041, T000026, T000029, ...] |
| 15 | RANDOM (run 1, seed=2026) | 99.5500 | [T000038, T000024, T000030, T000025, T000023, T000014, ...] |
| 16 | RANDOM (run 8, seed=2033) | 99.5500 | [T000010, T000046, T000023, T000048, T000019, T000030, ...] |
| 17 | RANDOM (run 11, seed=2036) | 99.5500 | [T000012, T000044, T000021, T000010, T000015, T000020, ...] |
| 18 | RANDOM (run 19, seed=2044) | 99.5500 | [T000024, T000018, T000010, T000047, T000003, T000042, ...] |
| 19 | RANDOM (run 2, seed=2027) | 99.5050 | [T000032, T000034, T000029, T000037, T000003, T000047, ...] |
| 20 | RANDOM (run 3, seed=2028) | 99.5050 | [T000009, T000027, T000028, T000032, T000021, T000047, ...] |
| 21 | RANDOM (run 5, seed=2030) | 99.5050 | [T000026, T000048, T000002, T000003, T000038, T000046, ...] |
| 22 | RANDOM (run 13, seed=2038) | 99.5050 | [T000026, T000038, T000045, T000044, T000030, T000027, ...] |
| 23 | RANDOM (run 17, seed=2042) | 99.5050 | [T000044, T000011, T000037, T000041, T000012, T000024, ...] |
| 24 | RANDOM (run 18, seed=2043) | 99.5050 | [T000013, T000019, T000029, T000001, T000038, T000014, ...] |
| 25 | RANDOM (run 20, seed=2045) | 99.5050 | [T000040, T000045, T000011, T000001, T000025, T000003, ...] |
| 26 | RANDOM (run 30, seed=2055) | 99.5050 | [T000034, T000015, T000020, T000008, T000048, T000032, ...] |
| 27 | RANDOM (run 4, seed=2029) | 99.4600 | [T000025, T000020, T000014, T000003, T000035, T000022, ...] |
| 28 | RANDOM (run 21, seed=2046) | 99.4600 | [T000038, T000014, T000039, T000010, T000005, T000050, ...] |
| 29 | RANDOM (run 23, seed=2048) | 99.4600 | [T000046, T000021, T000018, T000031, T000047, T000012, ...] |
| 30 | RANDOM (run 9, seed=2034) | 97.8794 | [T000006, T000042, T000045, T000019, T000010, T000041, ...] |
| 31 | RANDOM (run 24, seed=2049) | 96.4479 | [T000021, T000004, T000025, T000030, T000024, T000020, ...] |

Trade orderings above are truncated to the first 6 trade IDs for readability; full orderings are available in experiment.log.

## FITNESS: GA VS RANDOM DISTRIBUTION

- GA fitness = 99.82
- Random mean = 99.4059
- Difference (GA - random mean) = +0.41
- Effect size = 0.6451
- GA better than 30/30 random orderings (100%)

## INTERPRETATION

- Did GA outperform the average random ordering? YES
- Did GA outperform the best random ordering? YES
- How many random orderings did GA outperform? 30/30 (100%)

- The GA consistently achieved higher fitness than every one of the 30 random orderings under the same frozen market scenario.
- The GA reduced peak cash usage compared with most random orderings (97% of 30).
- The GA improved the cash buffer compared with most random orderings (97% of 30).
- The GA improved the liquidity ratio compared with most random orderings (97% of 30).
- The GA consistently reduced dependency blocking compared with every one of the 30 random orderings under the same frozen market scenario.
- The GA reduced borrowing compared with some random orderings (7% of 30).
- The GA did not reduced penalties compared with any of the 30 random orderings under the same frozen market scenario (total_penalty).
