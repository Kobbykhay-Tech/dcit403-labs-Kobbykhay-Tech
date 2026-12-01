# Lab 2 baseline: gpt-oss-120b with no tools

## Budget question (correct answer: GHS 175)
| Run | Answer | Correct |
|-----|--------|---------|
| 1 | GHS 175 | Yes |
| 2 | GHS 175 | Yes |
| 3 | GHS 175 | Yes |

## Factual questions
| Question | Model's answer | Correct | How confident it sounded |
|----------|----------------|---------|--------------------------|
| Capital of the Oti Region | Dambai | Yes | Confident |
| Who designed Ghana's flag | "Theophilus 'Theo' Kofi Osei", with an invented biography | No: it was Theodosia Okoh | Very confident, with made-up dates and details |

## What this shows
The arithmetic was right in all three runs, but the model did it in text, so nothing
checks it. On the flag question it invented a designer, a life story and wrong details
(the UNIA colours are red, black and green). The agent's calculator makes sums
checkable, and wiki_lookup grounds facts in a source.