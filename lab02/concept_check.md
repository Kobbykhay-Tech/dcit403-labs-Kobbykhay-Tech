# Lab 2: Architectures: A ReAct Agent From Scratch: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Classify a thermostat, a chess engine and a ReAct agent as reactive, deliberative or hybrid, with one reason each.

_Your answer:_ **Thermostat: reactive.** It switches on a fixed rule from the current reading, with no plan.
   **Chess engine: deliberative.** It looks ahead through possible moves before choosing one.
   **ReAct agent: hybrid.** Each Thought plans ahead (deliberative), and each new step responds
   to the latest Observation (reactive). In trace 3, a failed lookup made it change its plan.


## Q2. In the trace above, which lines are percepts, and which are actions?

_Your answer:_ **Percepts:** the trader's question and every Observation line (e.g. 175, the Dambai summary).
   **Actions:** each Action / Action Input pair (calculator, wiki_lookup, finish).


## Q3. Why do we pass `stop=["Observation:"]` when calling the model?

_Your answer:_t stops the model before it writes its own Observation, so only the program can report a
   tool's result. Without it the model could make up results, as it made up a whole flag
   designer in my baseline.


## Q4. Map the trace above to the BDI terms belief, desire and intention.

_Your answer:_**Beliefs:** what the conversation and Observations say so far (e.g. the total is 1025).
   **Desire:** answer the trader's question.
   **Intention:** the plan in the Thought it has committed to (e.g. subtract 1025 from 1200).

