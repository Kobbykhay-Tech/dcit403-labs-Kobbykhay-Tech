# Lab 1: Agents Then and Now: PEAS and Your First LLM Call: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Give the PEAS description of a self-checkout machine at a supermarket.

_Your answer:_**PEAS for a self-checkout machine**
   - Performance: every item charged correctly, quick checkout, no theft, few staff calls
   - Environment: customers, barcoded products, the bagging area, payment methods, nearby staff
   - Actuators: the display screen, sounds, receipt printer, payment prompts, staff alert light
   - Sensors: barcode reader, scale in the bagging area, touchscreen, card and MoMo reader



## Q2. Is the Campus Info Bot's environment episodic or sequential? Justify your answer using what the bot needs to remember.

_Your answer:_**Sequential.** In my conversation, "Is it open on Sunday?" only made sense because the bot
   remembered "it" was the Programming Lab from the turn before.



## Q3. Which part of an LLM agent plays the role of the percept sequence?

_Your answer:_The **conversation list** passed to the model on every turn, which holds every message so far.



## Q4. An agent gives a wrong office location because its facts block was out of date. Was it irrational? Explain.

_Your answer:_**Not irrational.** It chose the best answer from what it knew; its facts were out of date.
   Rationality is judged on available knowledge, not on facts the agent was never given.

