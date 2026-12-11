# The seven-step answer

Every recipe, and every app, follows the same seven steps. Use it in a 45-minute interview and in a real design review.

| Step | Minutes | The question you're answering | In each app |
|---|---|---|---|
| 1. **Clarify** | 5 | Who uses it, for what task, and what does a wrong answer cost? | `step1_clarify.py` |
| 2. **Numbers** | 5 | How many requests, what cost, how fast? Which one number picks the design? | `step2_numbers.py` |
| 3. **Data** | 5 | Where does it live, who owns it, who may see it, how often does it change? | `step3_data.py` |
| 4. **Request path** | 12 | What happens between the question and the answer? | `step4_request_path.py` |
| 5. **Evals** | 7 | How will you know it's right, before launch and after? | `step5_evals.py` |
| 6. **Failure modes** | 5 | What breaks, and what does the user get when it does? | `step6_failures.py` |
| 7. **Rollout** | 4 | Who gets it first, what do you watch, how do you roll back? | `step7_rollout.py` |

Keep the last 2 minutes for questions.

AI engineer interviews lean on steps 2, 4 and 5. FDE interviews lean on 1, 3 and 7, because the job is making the system work inside one customer's real constraints. You need all seven for either.

See it worked in full: [Recipe 01](recipes/1-knowledge-systems/01-answer-framework/README.md).
