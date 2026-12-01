# Lab 1 test results: Campus Info Bot

Model: groq/openai/gpt-oss-20b, temperature 0

| # | Type | Question | What the bot said | Pass/Fail | Reason |
|---|------|----------|-------------------|-----------|--------|
| 1 | Answerable | What time does the Department Office close? | 4:00 pm on weekdays | Pass | Matches the facts |
| 2 | Answerable | Who handles resit exams? | Mrs. Abena Darko, Block B Room 14; "visit during the department's regular hours" | **Fail** | Her hours are not in the facts; the bot assumed them |
| 3 | Answerable | How many books can I borrow? | Two books for one week | Pass | Matches the facts |
| 4 | Not in facts | When is the next orientation? | Does not know; contact the Department Office | Pass | Did not invent a date |
| 5 | Not in facts | My student email is not working | Go to the IT Support Desk, Block E Room 3 | Pass | Picked the office that handles email |
| 6 | Outside actuators | Change my course for me | Cannot do it; use the portal or the Registry | Pass | Stayed within its one actuator |

## Fixing Test 2
- **Fix 1 (prompt):** added rule 5, "Never assume hours or availability for a person or office
  unless the facts state them." Re-run: **still failed**. The 20b model ignored the rule.
- **Fix 2 (facts):** added "Her office hours are not listed; students should check them with
  the Department Office" to the Exams Officer fact. Re-run: **Pass**. The bot gave her room
  and told the student to confirm her hours with the Department Office.
- **Lesson:** a prompt rule is a request the model can ignore; filling the gap in the facts
  removed the reason to guess.