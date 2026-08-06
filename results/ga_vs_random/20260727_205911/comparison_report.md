==================================================
GA VS RANDOM TRADE ORDER COMPARISON
==================================================

## 1. EXPERIMENT CONFIGURATION

- Timestamp: 2026-07-27T21:13:19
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
- Random baseline seed: 2026
- Number of frozen market events: 6
- Scenario reused: False
- Trade sets identical: True
- Frozen market scenario fingerprint: 1f882bfcc001aca07a99706e06331bf9c854d6a23986fa9a463871a68cf15a9f

## 2. FAIRNESS VALIDATION

| Check | Result | Detail |
|---|---|---|
| Same market scenario | PASS | GA and random baseline scenario fingerprints match. |
| Same trade set | PASS | GA and random baseline evaluated the identical set of trade IDs. |
| Random baseline used GAEngine | PASS | src.comparison.random_baseline does not import or reference GAEngine. |
| Random baseline used FitnessEvaluator | PASS | src.comparison.random_baseline evaluates the random ordering via FitnessEvaluator. |
| Random baseline used the same frozen market events | PASS | Both sides evaluated under 6 frozen market event(s). |

## 3. GA RESULT

**Optimized order:**

[T000016, T000039, T000017, T000024, T000045, T000035, T000007, T000014, T000040, T000019, T000006, T000004, T000001, T000011, T000034, T000027, T000010, T000028, T000032, T000041, T000033, T000044, T000049, T000022, T000002, T000047, T000020, T000023, T000013, T000015, T000031, T000003, T000005, T000048, T000029, T000025, T000008, T000012, T000043, T000037, T000038, T000050, T000021, T000009, T000036, T000018, T000026, T000046, T000042, T000030]

**Fitness:** 99.8200

**GA score components:**

| Score Component | Value |
|---|---|
| settlement_score | 100.0000 |
| liquidity_score | 100.0000 |
| risk_score | 100.0000 |
| penalty_score | 100.0000 |
| borrowing_score | 100.0000 |
| dependency_score | 94.0000 |

**SettlementMetrics (GA):**

| Field | Value |
|---|---|
| total_trades | 50 |
| settled_trades | 50 |
| failed_trades | 0 |
| delayed_trades | 0 |
| settlement_rate | 100.0000 |
| failure_rate | 0.0000 |
| delay_rate | 0.0000 |
| initial_cash | 35,000,000.0000 |
| available_cash | 28,843,408.8775 |
| cash_inflow | 110,707,906.7793 |
| cash_outflow | 77,216,344.5687 |
| net_cash_flow | 33,491,562.2106 |
| peak_cash_usage | 1,469,501.5346 |
| cash_buffer | 27,373,907.3429 |
| borrowed_cash | 0.0000 |
| borrowing_cost | 0.0000 |
| liquidity_shortages | 0 |
| liquidity_ratio | 19.6280 |
| dependency_blocks | 4 |
| unresolved_dependency_blocks | 0 |
| missed_deadlines | 0 |
| total_penalty | 0.0000 |
| borrowing_events | False |
| market_events | 6 |
| market_stress_events | 2 |
| custodian_outages | 1 |
| liquidity_injections | 1 |
| market_recoveries | 1 |
| processed_market_events | 6 |
| disruptive_market_events | 4 |

**GA Liquidity Assessment**

- Risk level: LOW
- Recommendation: Current liquidity position is acceptable.
- Reasons:
- No liquidity shortages.
- No borrowing required.
- Liquidity ratio within acceptable limits.


**GA Risk Assessment**

- Risk level: MEDIUM
- Recommendation: Increase operational monitoring.
- Reasons:
- 2 market stress event(s).


## 4. RANDOM BASELINE RESULT

**Random seed:** 2026

**Random order:**

[T000038, T000024, T000030, T000025, T000023, T000014, T000017, T000043, T000031, T000005, T000028, T000020, T000002, T000047, T000018, T000003, T000049, T000019, T000012, T000009, T000013, T000045, T000011, T000026, T000035, T000022, T000034, T000044, T000004, T000046, T000010, T000050, T000006, T000001, T000016, T000029, T000032, T000041, T000037, T000027, T000036, T000040, T000039, T000015, T000007, T000042, T000048, T000033, T000021, T000008]

**Fitness:** 99.5500

**Random score components:**

| Score Component | Value |
|---|---|
| settlement_score | 100.0000 |
| liquidity_score | 100.0000 |
| risk_score | 100.0000 |
| penalty_score | 100.0000 |
| borrowing_score | 100.0000 |
| dependency_score | 85.0000 |

**SettlementMetrics (Random):**

| Field | Value |
|---|---|
| total_trades | 50 |
| settled_trades | 50 |
| failed_trades | 0 |
| delayed_trades | 0 |
| settlement_rate | 100.0000 |
| failure_rate | 0.0000 |
| delay_rate | 0.0000 |
| initial_cash | 35,000,000.0000 |
| available_cash | 28,843,408.8775 |
| cash_inflow | 110,707,906.7793 |
| cash_outflow | 77,216,344.5687 |
| net_cash_flow | 33,491,562.2106 |
| peak_cash_usage | 16,781,528.3156 |
| cash_buffer | 12,061,880.5619 |
| borrowed_cash | 0.0000 |
| borrowing_cost | 0.0000 |
| liquidity_shortages | 0 |
| liquidity_ratio | 1.7188 |
| dependency_blocks | 10 |
| unresolved_dependency_blocks | 0 |
| missed_deadlines | 0 |
| total_penalty | 0.0000 |
| borrowing_events | False |
| market_events | 6 |
| market_stress_events | 2 |
| custodian_outages | 1 |
| liquidity_injections | 1 |
| market_recoveries | 1 |
| processed_market_events | 6 |
| disruptive_market_events | 4 |

**Random Liquidity Assessment**

- Risk level: LOW
- Recommendation: Current liquidity position is acceptable.
- Reasons:
- No liquidity shortages.
- No borrowing required.
- Liquidity ratio within acceptable limits.


**Random Risk Assessment**

- Risk level: MEDIUM
- Recommendation: Increase operational monitoring.
- Reasons:
- 2 market stress event(s).


## 5. COMPARISON TABLE

| Metric | GA | Random | Difference | % Change | Better/Worse/Equal |
|---|---|---|---|---|---|
| fitness | 99.8200 | 99.5500 | -0.2700 | -0.2705% | Better |
| settlement_score | 100.0000 | 100.0000 | 0.0000 | 0.0000% | Equal |
| liquidity_score | 100.0000 | 100.0000 | 0.0000 | 0.0000% | Equal |
| risk_score | 100.0000 | 100.0000 | 0.0000 | 0.0000% | Equal |
| penalty_score | 100.0000 | 100.0000 | 0.0000 | 0.0000% | Equal |
| borrowing_score | 100.0000 | 100.0000 | 0.0000 | 0.0000% | Equal |
| dependency_score | 94.0000 | 85.0000 | -9.0000 | -9.5745% | Better |
| total_trades | 50 | 50 | 0.0000 | 0.0000% | Neutral |
| settled_trades | 50 | 50 | 0.0000 | 0.0000% | Equal |
| failed_trades | 0 | 0 | 0.0000 | N/A | Equal |
| delayed_trades | 0 | 0 | 0.0000 | N/A | Equal |
| settlement_rate | 100.0000 | 100.0000 | 0.0000 | 0.0000% | Equal |
| failure_rate | 0.0000 | 0.0000 | 0.0000 | N/A | Equal |
| delay_rate | 0.0000 | 0.0000 | 0.0000 | N/A | Equal |
| initial_cash | 35,000,000.0000 | 35,000,000.0000 | 0.0000 | 0.0000% | Neutral |
| available_cash | 28,843,408.8775 | 28,843,408.8775 | 0.0000 | 0.0000% | Neutral |
| cash_inflow | 110,707,906.7793 | 110,707,906.7793 | 0.0000 | 0.0000% | Neutral |
| cash_outflow | 77,216,344.5687 | 77,216,344.5687 | 0.0000 | 0.0000% | Neutral |
| net_cash_flow | 33,491,562.2106 | 33,491,562.2106 | 0.0000 | 0.0000% | Neutral |
| peak_cash_usage | 1,469,501.5346 | 16,781,528.3156 | 15,312,026.7810 | 1,041.9878% | Better |
| cash_buffer | 27,373,907.3429 | 12,061,880.5619 | -15,312,026.7810 | -55.9366% | Better |
| borrowed_cash | 0.0000 | 0.0000 | 0.0000 | N/A | Equal |
| borrowing_cost | 0.0000 | 0.0000 | 0.0000 | N/A | Equal |
| liquidity_shortages | 0 | 0 | 0.0000 | N/A | Equal |
| liquidity_ratio | 19.6280 | 1.7188 | -17.9093 | -91.2433% | Better |
| dependency_blocks | 4 | 10 | 6.0000 | 150.0000% | Better |
| unresolved_dependency_blocks | 0 | 0 | 0.0000 | N/A | Equal |
| missed_deadlines | 0 | 0 | 0.0000 | N/A | Equal |
| total_penalty | 0.0000 | 0.0000 | 0.0000 | N/A | Equal |
| borrowing_events | False | False | 0.0000 | N/A | Equal |
| market_events | 6 | 6 | 0.0000 | 0.0000% | Neutral |
| market_stress_events | 2 | 2 | 0.0000 | 0.0000% | Neutral |
| custodian_outages | 1 | 1 | 0.0000 | 0.0000% | Neutral |
| liquidity_injections | 1 | 1 | 0.0000 | 0.0000% | Neutral |
| market_recoveries | 1 | 1 | 0.0000 | 0.0000% | Neutral |
| processed_market_events | 6 | 6 | 0.0000 | 0.0000% | Neutral |
| disruptive_market_events | 4 | 4 | 0.0000 | 0.0000% | Neutral |

## 6. INTERPRETATION

- Did GA improve overall fitness? YES
- Did GA improve settlement success? NO CHANGE
- Did GA reduce dependency blocking? YES
- Did GA reduce peak cash usage? YES
- Did GA improve cash buffer? YES
- Did GA improve liquidity ratio? YES
- Did GA reduce borrowing? NO CHANGE
- Did GA reduce penalties? NO CHANGE

GA outperformed the random ordering on 4 metric(s); the random ordering outperformed GA on 0 metric(s); 26 metric(s) were equal or scenario-descriptive (not directionally comparable).

Fitness: GA scored 99.82 vs random 99.55 (GA higher).

## 7. FINAL CONCLUSION

The GA-optimized ordering was evaluated against a random ordering under the exact same frozen market scenario. The comparison therefore isolates the effect of trade ordering from market-event randomness.
