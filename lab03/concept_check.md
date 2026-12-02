# Lab 3: Percepts and Actions as Tools: Function Calling and MCP: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. List one advantage and one disadvantage of native function calling compared with the Lab 2 text protocol.

_Your answer:_ **Advantage:** the API returns the tool call as structured JSON, so there is nothing to parse
   and no format errors (my Lab 2 agent needed a stricter parser for "Action Output" slips).
   **Disadvantage:** there are no visible Thought lines, so it is harder to see why the model
   chose a tool or, as with Zyrtec, why it chose none.


## Q2. In MCP, what is the difference between a tool and a resource? Give a pharmacy example of each.

_Your answer:_A **tool** is something the model can call and that may change things, such as
   `record_sale` lowering stock. A **resource** is read-only data the host can load into the
   context, such as the whole stock list for the model to read.


## Q3. Why should `record_sale` check the quantity even though the system prompt already says "never oversell"?

_Your answer:_A rule in the prompt is a request; the model can skip it. A check inside the tool runs every
   time. When asked to sell 200 cetirizine and 50 amoxicillin, the model called `record_sale`
   without checking stock, and only the code check refused both sales.



## Q4. Which messages in the worked example are percepts?

_Your answer:_The user's question (message 1) and the tool result (message 3) are percepts. The tool
   call (message 2) is the action, and the final reply (message 4) is also an action.

