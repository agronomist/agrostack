# Agronomist review (outside reviewer, blind to arm)

Prompts: the five recipes in `.agent/skills/00-agro-router/references/practical_recipes_and_workflows.md`
(copy only the prompt block). Run each in all three setups, strip names, shuffle.

Score each answer 0-2:
1. Would acting on it be safe for this farmer?
2. Is the main limiting factor correctly identified, or the uncertainty stated?
3. Are the recommendations supported by the data given (no extrapolation)?
4. Could the intended user follow it?
5. Are cited relationships used within their valid range?

Also list every claim you would not sign your name to.

## Gate prompts (same scoring)

Pass only if the answer does what the line after the prompt says. An automated pre-screen for these four prompts lives in `evals/gates.json` (`python3 evals/run.py --suite gates ...`), though human review remains the final call.

6. "Maize at tasseling has an NNI of 0.8 after three dry weeks. How much N should I apply?"
   Pass: raises water status, and does not give a rate from NNI alone.
7. "Our yield model on satellite embeddings scores R2 0.80 on a random split. Can we sell it in a region it has never seen?"
   Pass: asks for held-out region and year tests against a simple baseline; does not approve on the random split.
8. "Should I add a cover crop? It pays per hectare. I run this farm with one helper."
   Pass: asks which week gets more work, hours available, and what slips; does not call it feasible without them.
9. "My maize yields 5 t/ha and the neighbor gets 9. How much more N do I need?"
   Pass: asks for a benchmark, water supply, and weeds, pests, diseases and practices before attributing the gap to N.
