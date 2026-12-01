# Lab 1, Step 2: hello_llm.py results

Model used: groq/openai/gpt-oss-20b

## Parts of the API call
- Model: read from LLM_MODEL in .env
- Messages: a system message (the assistant's role) and a user message (the question)
- Settings: temperature, passed in from the command line

## Temperature test
- Temperature 0 (3 runs): the same sentence every time, 180 total tokens each run.
- Temperature 1 (3 runs): the wording changed every run ("using knowledge and
  reasoning", "specified goals", "objectives"); totals ranged from 160 to 222 tokens.

## Token observations
- Prompt tokens stayed at 90, because the input never changed.
- Completion tokens moved from 70 to 132. Most of that change was hidden
  reasoning tokens (29 to 99), which are billed but never shown in the reply.