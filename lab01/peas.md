# PEAS analysis: Campus Info Bot

| | Description |
|---|---|
| **Performance** | Gives correct office locations, hours and contacts using only its facts list; admits when it does not know and points the student to the Department Office; never claims to have registered, booked or changed anything; replies in no more than three sentences |
| **Environment** | First-year students chatting in a terminal; a fixed list of department facts; the Department Office, which handles anything the bot cannot |
| **Actuators** | A written reply to the student, including a referral to the right office |
| **Sensors** | Messages typed by the student and the earlier turns of the same conversation |

## Environment properties

| Property | Choice | Justification |
|---|---|---|
| Observability | Partially observable | The bot sees only what students type, not their records, timetable or programme |
| Determinism | Stochastic | Students phrase the same question in many different, unpredictable ways |
| Episodes | Sequential | A follow-up such as "where is it?" needs the previous message to make sense |
| Change | Static | The facts list stays the same while the bot is answering |
| Values | Discrete | The conversation moves in separate text turns |
| Agents | Single-agent | Students ask questions but do not compete with the bot or try to defeat it |