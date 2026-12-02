# Results for `claude-haiku-5-5`

| Pair | Strategy | Gold type | Predicted type | Type | Claim | Expl. (1-5) | JSON format |
|---|---|---|---|---|---|---|---|
| jadhavar-pair1 | S1 zero-shot | replication_failure | contradictory_results | ✗ | yes | 4 | ok |
| jadhavar-pair1 | S2 few-shot | replication_failure | replication_failure | ✓ | yes | 4 | ok |
| jadhavar-pair1 | S3 structured | replication_failure | replication_failure | ✓ | yes | 4 | error: final keys nested inside 'analysis' |
| jadhavar-pair2 | S1 zero-shot | methodological_disagreement | contradictory_results | ~ | yes | 4 | ok |
| jadhavar-pair2 | S2 few-shot | methodological_disagreement | methodological_disagreement | ✓ | yes | 5 | ok |
| jadhavar-pair2 | S3 structured | methodological_disagreement | methodological_disagreement | ✓ | yes | 4 | ok |
| jadhavar-pair3 | S1 zero-shot | definition_scope_mismatch | contradictory_results | ✗ | yes | 3 | ok |
| jadhavar-pair3 | S2 few-shot | definition_scope_mismatch | contradictory_results | ✗ | partial | 3 | ok |
| jadhavar-pair3 | S3 structured | definition_scope_mismatch | replication_failure | ✗ | yes | 2 | ok |

| Strategy | Type accuracy (partial = 0.5) | Claim match | Mean explanation |
|---|---|---|---|
| S1 zero-shot | 0.5/3 | 3.0/3 | 3.67 |
| S2 few-shot | 2.0/3 | 2.5/3 | 4.00 |
| S3 structured | 2.0/3 | 3.0/3 | 3.33 |
