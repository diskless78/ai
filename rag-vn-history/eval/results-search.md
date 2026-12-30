# Search comparison

52 questions, 839 chunks, LLM `qwen4`, embedding `BAAI/bge-m3`.

| Search | Chunks | hit@1 | In top chunks | MRR | Correct answers | Correct refusals |
|---|---|---|---|---|---|---|
| vector | 5 | 0.52 | 0.89 | 0.68 | 41/44 | 8/8 |
| vector | 10 | 0.52 | 0.91 | 0.69 | 42/44 | 8/8 |
| hybrid | 5 | 0.52 | 0.86 | 0.64 | 42/44 | 8/8 |
| hybrid | 10 | 0.52 | 0.93 | 0.65 | 44/44 | 8/8 |

- vector 5: wrong answers: Q11 vi, Q11 en, Q14 en
- vector 10: wrong answers: Q11 vi, Q14 en
- hybrid 5: wrong answers: Q2 en, Q10 en
- hybrid 10: wrong answers: none
