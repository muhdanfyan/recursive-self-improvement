# RSI Session Log — {{DATE}}

## Metadata
- **Session ID:** `rsi-{{DATE}}-{{SEQ}}`
- **Layer:** [ Micro | Meso | Macro ]
- **Trigger:** [ Realtime | Cron | Manual ]
- **Duration:** {{DURATION}}

---

## Ringkasan
- Tasks processed: {{TOTAL_TASKS}}
- Success: {{SUCCESS}} ({{SUCCESS_PCT}}%)
- Failed: {{FAILED}} ({{FAILED_PCT}}%)
- Error rate: {{ERROR_RATE}}%
- Improvements applied: {{IMPROVEMENTS_COUNT}}

---

## Error Patterns
| # | Pattern | Count | Severity | Resolved? |
|---|---------|-------|----------|-----------|
| 1 | {{PATTERN_NAME}} | {{COUNT}} | {{SEVERITY}} | {{RESOLVED}} |
| 2 | {{PATTERN_NAME}} | {{COUNT}} | {{SEVERITY}} | {{RESOLVED}} |

## Detailed Error Breakdown
### Pattern 1: {{PATTERN_NAME}}
- **Type:** {{ERROR_TYPE}}
- **Message:** {{ERROR_MESSAGE}}
- **Frequency:** {{FREQUENCY}} kali
- **Context:** {{CONTEXT}}
- **Root Cause:** {{ROOT_CAUSE}}
- **Fix Applied:** {{FIX_DESCRIPTION}}

### Pattern 2: {{PATTERN_NAME}}
- ...

---

## Improvements Applied
| # | Patch ID | Target | Change | Gate Result |
|---|----------|--------|--------|-------------|
| 1 | `{{PATCH_ID}}` | {{TARGET}} | {{CHANGE}} | {{PASS/FAIL/SAME}} |
| 2 | ... | ... | ... | ... |

### Patch Detail: {{PATCH_ID}}
- **Target file:** {{FILE_PATH}}
- **Change type:** [ prompt | code | knowledge | config | strategy ]
- **Description:** {{PATCH_DESCRIPTION}}
- **Diff:**
```diff
{{DIFF_CONTENT}}
```
- **Expected impact:** {{EXPECTED_IMPACT}}
- **Actual impact:** {{ACTUAL_IMPACT}}

---

## Metrics Comparison
| Metric | Before | After | Delta | Status |
|--------|--------|-------|-------|--------|
| Error rate | {{BEFORE_PCT}} | {{AFTER_PCT}} | {{DELTA}} | ✅/⚠️/❌ |
| Success rate | {{BEFORE_PCT}} | {{AFTER_PCT}} | {{DELTA}} | ✅/⚠️/❌ |
| Avg response time | {{BEFORE_MS}}ms | {{AFTER_MS}}ms | {{DELTA}}ms | ✅/⚠️/❌ |

---

## Gate Stats
- PASS: {{GATES_PASSED}}
- FAIL: {{GATES_FAILED}}
- SAME: {{GATES_SKIPPED}}
- Total: {{GATES_TOTAL}}

---

## Knowledge Base
- Entries added: {{KB_ADDED}}
- Total entries: {{KB_TOTAL}}
- Key lessons learned:
  1. {{LESSON_1}}
  2. {{LESSON_2}}

---

## Notes & Observations
{{NOTES}}

---

## Next Steps
- [ ] {{NEXT_STEP_1}}
- [ ] {{NEXT_STEP_2}}
- [ ] Review keseluruhan di siklus {{NEXT_LAYER}}
