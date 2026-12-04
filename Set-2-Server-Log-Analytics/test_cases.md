# Test cases

| Case | Expected result |
|---|---|
| Valid INFO/WARN line | Parsed and yielded |
| Valid ERROR line | Included in hourly and service summaries |
| Missing separators | Reported as malformed; processing continues |
| Non-numeric response time | Reported as malformed; processing continues |
| Negative response time | Reported as malformed; processing continues |
| Empty input | Generator yields no records; report code should handle no maximum separately |
