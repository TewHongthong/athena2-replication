# Study 3 analysis (HYPOTHESES_v2_study3)

Pairs: godot-b4, dotnet-b5, mozilla-b5, django-b5, odoo-b5, godot-b6, mozilla-b6, odoo-b6, django-b6. Comparisons on the test split, eligibility on dev. Unit = one task, mean of core_ok_s3 over its rounds. Intervals: cluster bootstrap over source files, 10000 resamples, seed 20261018. Duplicate records of a key: the first by time stamp is used.

## Records

| run | family | model | lines | not JSON | records | with an error | duplicates not used |
|---|---|---|---|---|---|---|---|
| s3dev_deepseek41f_s3_django-b5 | meta | deepseek41f_s3 | 196 | 0 | 196 | 0 | 0 |
| s3dev_deepseek41f_s3_django-b6 | meta | deepseek41f_s3 | 161 | 0 | 161 | 0 | 0 |
| s3dev_deepseek41f_s3_dotnet-b5 | meta | deepseek41f_s3 | 175 | 0 | 175 | 0 | 0 |
| s3dev_deepseek41f_s3_godot-b4 | meta | deepseek41f_s3 | 175 | 0 | 175 | 0 | 0 |
| s3dev_deepseek41f_s3_godot-b6 | meta | deepseek41f_s3 | 203 | 0 | 203 | 0 | 0 |
| s3dev_deepseek41f_s3_mozilla-b5 | meta | deepseek41f_s3 | 161 | 0 | 161 | 0 | 0 |
| s3dev_deepseek41f_s3_mozilla-b6 | meta | deepseek41f_s3 | 210 | 0 | 210 | 0 | 0 |
| s3dev_deepseek41f_s3_odoo-b5 | meta | deepseek41f_s3 | 35 | 0 | 35 | 0 | 0 |
| s3dev_deepseek41f_s3_odoo-b6 | meta | deepseek41f_s3 | 217 | 0 | 217 | 0 | 0 |
| s3dev_gemini31fl_django-b5 | meta | gemini31fl | 196 | 0 | 196 | 0 | 0 |
| s3dev_gemini31fl_django-b6 | meta | gemini31fl | 161 | 0 | 161 | 0 | 0 |
| s3dev_gemini31fl_dotnet-b5 | meta | gemini31fl | 175 | 0 | 175 | 0 | 0 |
| s3dev_gemini31fl_godot-b4 | meta | gemini31fl | 175 | 0 | 175 | 0 | 0 |
| s3dev_gemini31fl_godot-b6 | meta | gemini31fl | 203 | 0 | 203 | 0 | 0 |
| s3dev_gemini31fl_mozilla-b5 | meta | gemini31fl | 161 | 0 | 161 | 0 | 0 |
| s3dev_gemini31fl_mozilla-b6 | meta | gemini31fl | 210 | 0 | 210 | 0 | 0 |
| s3dev_gemini31fl_odoo-b5 | meta | gemini31fl | 35 | 0 | 35 | 0 | 0 |
| s3dev_gemini31fl_odoo-b6 | meta | gemini31fl | 217 | 0 | 217 | 0 | 0 |
| s3dev_gemma4_s3_django-b5 | meta | gemma4_s3 | 196 | 0 | 196 | 0 | 0 |
| s3dev_gemma4_s3_django-b6 | meta | gemma4_s3 | 161 | 0 | 161 | 0 | 0 |
| s3dev_gemma4_s3_dotnet-b5 | meta | gemma4_s3 | 175 | 0 | 175 | 0 | 0 |
| s3dev_gemma4_s3_godot-b4 | meta | gemma4_s3 | 175 | 0 | 175 | 0 | 0 |
| s3dev_gemma4_s3_godot-b6 | meta | gemma4_s3 | 203 | 0 | 203 | 0 | 0 |
| s3dev_gemma4_s3_mozilla-b5 | meta | gemma4_s3 | 161 | 0 | 161 | 0 | 0 |
| s3dev_gemma4_s3_mozilla-b6 | meta | gemma4_s3 | 210 | 0 | 210 | 0 | 0 |
| s3dev_gemma4_s3_odoo-b5 | meta | gemma4_s3 | 35 | 0 | 35 | 0 | 0 |
| s3dev_gemma4_s3_odoo-b6 | meta | gemma4_s3 | 217 | 0 | 217 | 0 | 0 |
| s3dev_luna_django-b5 | meta | luna | 196 | 0 | 196 | 0 | 0 |
| s3dev_luna_django-b6 | meta | luna | 161 | 0 | 161 | 0 | 0 |
| s3dev_luna_dotnet-b5 | meta | luna | 175 | 0 | 175 | 0 | 0 |
| s3dev_luna_godot-b4 | meta | luna | 175 | 0 | 175 | 0 | 0 |
| s3dev_luna_godot-b6 | meta | luna | 203 | 0 | 203 | 0 | 0 |
| s3dev_luna_mozilla-b5 | meta | luna | 161 | 0 | 161 | 0 | 0 |
| s3dev_luna_mozilla-b6 | meta | luna | 210 | 0 | 210 | 0 | 0 |
| s3dev_luna_odoo-b5 | meta | luna | 35 | 0 | 35 | 0 | 0 |
| s3dev_luna_odoo-b6 | meta | luna | 217 | 0 | 217 | 0 | 0 |
| s3dev_qwen35_9b_or_s2_django-b5 | meta | qwen35_9b_or_s2 | 196 | 0 | 196 | 0 | 0 |
| s3dev_qwen35_9b_or_s2_django-b6 | meta | qwen35_9b_or_s2 | 161 | 0 | 161 | 0 | 0 |
| s3dev_qwen35_9b_or_s2_dotnet-b5 | meta | qwen35_9b_or_s2 | 175 | 0 | 175 | 0 | 0 |
| s3dev_qwen35_9b_or_s2_godot-b4 | meta | qwen35_9b_or_s2 | 175 | 0 | 175 | 0 | 0 |
| s3dev_qwen35_9b_or_s2_godot-b6 | meta | qwen35_9b_or_s2 | 203 | 0 | 203 | 0 | 0 |
| s3dev_qwen35_9b_or_s2_mozilla-b5 | meta | qwen35_9b_or_s2 | 161 | 0 | 161 | 0 | 0 |
| s3dev_qwen35_9b_or_s2_mozilla-b6 | meta | qwen35_9b_or_s2 | 210 | 0 | 210 | 0 | 0 |
| s3dev_qwen35_9b_or_s2_odoo-b5 | meta | qwen35_9b_or_s2 | 35 | 0 | 35 | 0 | 0 |
| s3dev_qwen35_9b_or_s2_odoo-b6 | meta | qwen35_9b_or_s2 | 217 | 0 | 217 | 0 | 0 |
| s3infer_deepseek41f_s3_django-b5 | infer | deepseek41f_s3 | 28 | 0 | 28 | 0 | 0 |
| s3infer_deepseek41f_s3_dotnet-b5 | infer | deepseek41f_s3 | 25 | 0 | 25 | 0 | 0 |
| s3infer_deepseek41f_s3_godot-b4 | infer | deepseek41f_s3 | 25 | 0 | 25 | 0 | 0 |
| s3infer_deepseek41f_s3_mozilla-b5 | infer | deepseek41f_s3 | 23 | 0 | 23 | 0 | 0 |
| s3infer_deepseek41f_s3_odoo-b5 | infer | deepseek41f_s3 | 5 | 0 | 5 | 0 | 0 |
| s3infer_gemini31fl_django-b5 | infer | gemini31fl | 28 | 0 | 28 | 0 | 0 |
| s3infer_gemini31fl_dotnet-b5 | infer | gemini31fl | 25 | 0 | 25 | 0 | 0 |
| s3infer_gemini31fl_godot-b4 | infer | gemini31fl | 25 | 0 | 25 | 0 | 0 |
| s3infer_gemini31fl_mozilla-b5 | infer | gemini31fl | 23 | 0 | 23 | 0 | 0 |
| s3infer_gemini31fl_odoo-b5 | infer | gemini31fl | 5 | 0 | 5 | 0 | 0 |
| s3infer_gemma4_s3_django-b5 | infer | gemma4_s3 | 28 | 0 | 28 | 0 | 0 |
| s3infer_gemma4_s3_dotnet-b5 | infer | gemma4_s3 | 25 | 0 | 25 | 0 | 0 |
| s3infer_gemma4_s3_godot-b4 | infer | gemma4_s3 | 25 | 0 | 25 | 0 | 0 |
| s3infer_gemma4_s3_mozilla-b5 | infer | gemma4_s3 | 23 | 0 | 23 | 0 | 0 |
| s3infer_gemma4_s3_odoo-b5 | infer | gemma4_s3 | 5 | 0 | 5 | 0 | 0 |
| s3infer_luna_django-b5 | infer | luna | 28 | 0 | 28 | 0 | 0 |
| s3infer_luna_dotnet-b5 | infer | luna | 25 | 0 | 25 | 0 | 0 |
| s3infer_luna_godot-b4 | infer | luna | 25 | 0 | 25 | 0 | 0 |
| s3infer_luna_mozilla-b5 | infer | luna | 23 | 0 | 23 | 0 | 0 |
| s3infer_luna_odoo-b5 | infer | luna | 5 | 0 | 5 | 0 | 0 |
| s3infer_qwen35_9b_or_s2_django-b5 | infer | qwen35_9b_or_s2 | 28 | 0 | 28 | 0 | 0 |
| s3infer_qwen35_9b_or_s2_dotnet-b5 | infer | qwen35_9b_or_s2 | 25 | 0 | 25 | 0 | 0 |
| s3infer_qwen35_9b_or_s2_godot-b4 | infer | qwen35_9b_or_s2 | 25 | 0 | 25 | 0 | 0 |
| s3infer_qwen35_9b_or_s2_mozilla-b5 | infer | qwen35_9b_or_s2 | 23 | 0 | 23 | 0 | 0 |
| s3infer_qwen35_9b_or_s2_odoo-b5 | infer | qwen35_9b_or_s2 | 5 | 0 | 5 | 0 | 0 |
| s3test_deepseek41f_s3_django-b5_infer | infer | deepseek41f_s3 | 153 | 0 | 153 | 0 | 0 |
| s3test_deepseek41f_s3_django-b5_meta | meta | deepseek41f_s3 | 1071 | 0 | 1071 | 0 | 0 |
| s3test_deepseek41f_s3_django-b6_meta | meta | deepseek41f_s3 | 1344 | 0 | 1344 | 0 | 0 |
| s3test_deepseek41f_s3_dotnet-b5_infer | infer | deepseek41f_s3 | 159 | 0 | 159 | 0 | 0 |
| s3test_deepseek41f_s3_dotnet-b5_meta | meta | deepseek41f_s3 | 1113 | 0 | 1113 | 0 | 0 |
| s3test_deepseek41f_s3_godot-b4_infer | infer | deepseek41f_s3 | 219 | 0 | 219 | 0 | 0 |
| s3test_deepseek41f_s3_godot-b4_meta | meta | deepseek41f_s3 | 1533 | 0 | 1533 | 0 | 0 |
| s3test_deepseek41f_s3_godot-b6_meta | meta | deepseek41f_s3 | 1344 | 0 | 1344 | 0 | 0 |
| s3test_deepseek41f_s3_mozilla-b5_infer | infer | deepseek41f_s3 | 150 | 0 | 150 | 0 | 0 |
| s3test_deepseek41f_s3_mozilla-b5_meta | meta | deepseek41f_s3 | 1050 | 0 | 1050 | 0 | 0 |
| s3test_deepseek41f_s3_mozilla-b6_meta | meta | deepseek41f_s3 | 1470 | 0 | 1470 | 0 | 0 |
| s3test_deepseek41f_s3_odoo-b5_infer | infer | deepseek41f_s3 | 42 | 0 | 42 | 0 | 0 |
| s3test_deepseek41f_s3_odoo-b5_meta | meta | deepseek41f_s3 | 294 | 0 | 294 | 0 | 0 |
| s3test_deepseek41f_s3_odoo-b6_meta | meta | deepseek41f_s3 | 1113 | 0 | 1113 | 0 | 0 |
| s3test_gemini31fl_django-b5_infer | infer | gemini31fl | 153 | 0 | 153 | 0 | 0 |
| s3test_gemini31fl_django-b5_meta | meta | gemini31fl | 1071 | 0 | 1071 | 0 | 0 |
| s3test_gemini31fl_django-b6_meta | meta | gemini31fl | 1344 | 0 | 1344 | 0 | 0 |
| s3test_gemini31fl_dotnet-b5_infer | infer | gemini31fl | 159 | 0 | 159 | 0 | 0 |
| s3test_gemini31fl_dotnet-b5_meta | meta | gemini31fl | 1113 | 0 | 1113 | 0 | 0 |
| s3test_gemini31fl_godot-b4_infer | infer | gemini31fl | 219 | 0 | 219 | 0 | 0 |
| s3test_gemini31fl_godot-b4_meta | meta | gemini31fl | 1533 | 0 | 1533 | 0 | 0 |
| s3test_gemini31fl_godot-b6_meta | meta | gemini31fl | 1345 | 0 | 1345 | 1 | 0 |
| s3test_gemini31fl_mozilla-b5_infer | infer | gemini31fl | 150 | 0 | 150 | 0 | 0 |
| s3test_gemini31fl_mozilla-b5_meta | meta | gemini31fl | 1050 | 0 | 1050 | 0 | 0 |
| s3test_gemini31fl_mozilla-b6_meta | meta | gemini31fl | 1470 | 0 | 1470 | 0 | 0 |
| s3test_gemini31fl_odoo-b5_infer | infer | gemini31fl | 42 | 0 | 42 | 0 | 0 |
| s3test_gemini31fl_odoo-b5_meta | meta | gemini31fl | 294 | 0 | 294 | 0 | 0 |
| s3test_gemini31fl_odoo-b6_meta | meta | gemini31fl | 1113 | 0 | 1113 | 0 | 0 |
| s3test_gemma4_s3_django-b5_infer | infer | gemma4_s3 | 153 | 0 | 153 | 0 | 0 |
| s3test_gemma4_s3_django-b5_meta | meta | gemma4_s3 | 1071 | 0 | 1071 | 0 | 0 |
| s3test_gemma4_s3_django-b6_meta | meta | gemma4_s3 | 1344 | 0 | 1344 | 0 | 0 |
| s3test_gemma4_s3_dotnet-b5_infer | infer | gemma4_s3 | 159 | 0 | 159 | 0 | 0 |
| s3test_gemma4_s3_dotnet-b5_meta | meta | gemma4_s3 | 1113 | 0 | 1113 | 0 | 0 |
| s3test_gemma4_s3_godot-b4_infer | infer | gemma4_s3 | 219 | 0 | 219 | 0 | 0 |
| s3test_gemma4_s3_godot-b4_meta | meta | gemma4_s3 | 1533 | 0 | 1533 | 0 | 0 |
| s3test_gemma4_s3_godot-b6_meta | meta | gemma4_s3 | 1344 | 0 | 1344 | 0 | 0 |
| s3test_gemma4_s3_mozilla-b5_infer | infer | gemma4_s3 | 150 | 0 | 150 | 0 | 0 |
| s3test_gemma4_s3_mozilla-b5_meta | meta | gemma4_s3 | 1050 | 0 | 1050 | 0 | 0 |
| s3test_gemma4_s3_mozilla-b6_meta | meta | gemma4_s3 | 1470 | 0 | 1470 | 0 | 0 |
| s3test_gemma4_s3_odoo-b5_infer | infer | gemma4_s3 | 42 | 0 | 42 | 0 | 0 |
| s3test_gemma4_s3_odoo-b5_meta | meta | gemma4_s3 | 294 | 0 | 294 | 0 | 0 |
| s3test_gemma4_s3_odoo-b6_meta | meta | gemma4_s3 | 1113 | 0 | 1113 | 0 | 0 |
| s3test_luna_django-b5_infer | infer | luna | 153 | 0 | 153 | 0 | 0 |
| s3test_luna_django-b5_meta | meta | luna | 1071 | 0 | 1071 | 0 | 0 |
| s3test_luna_django-b6_meta | meta | luna | 1344 | 0 | 1344 | 0 | 0 |
| s3test_luna_dotnet-b5_infer | infer | luna | 159 | 0 | 159 | 0 | 0 |
| s3test_luna_dotnet-b5_meta | meta | luna | 1113 | 0 | 1113 | 0 | 0 |
| s3test_luna_godot-b4_infer | infer | luna | 219 | 0 | 219 | 0 | 0 |
| s3test_luna_godot-b4_meta | meta | luna | 1533 | 0 | 1533 | 0 | 0 |
| s3test_luna_godot-b6_meta | meta | luna | 1344 | 0 | 1344 | 0 | 0 |
| s3test_luna_mozilla-b5_infer | infer | luna | 150 | 0 | 150 | 0 | 0 |
| s3test_luna_mozilla-b5_meta | meta | luna | 1050 | 0 | 1050 | 0 | 0 |
| s3test_luna_mozilla-b6_meta | meta | luna | 1470 | 0 | 1470 | 0 | 0 |
| s3test_luna_odoo-b5_infer | infer | luna | 42 | 0 | 42 | 0 | 0 |
| s3test_luna_odoo-b5_meta | meta | luna | 294 | 0 | 294 | 0 | 0 |
| s3test_luna_odoo-b6_meta | meta | luna | 1113 | 0 | 1113 | 0 | 0 |
| s3test_qwen35_9b_or_s2_django-b5_infer | infer | qwen35_9b_or_s2 | 154 | 0 | 154 | 1 | 0 |
| s3test_qwen35_9b_or_s2_django-b5_meta | meta | qwen35_9b_or_s2 | 1071 | 0 | 1071 | 0 | 0 |
| s3test_qwen35_9b_or_s2_django-b6_meta | meta | qwen35_9b_or_s2 | 1393 | 0 | 1393 | 49 | 0 |
| s3test_qwen35_9b_or_s2_dotnet-b5_infer | infer | qwen35_9b_or_s2 | 161 | 0 | 161 | 2 | 0 |
| s3test_qwen35_9b_or_s2_dotnet-b5_meta | meta | qwen35_9b_or_s2 | 1113 | 0 | 1113 | 0 | 0 |
| s3test_qwen35_9b_or_s2_godot-b4_infer | infer | qwen35_9b_or_s2 | 219 | 0 | 219 | 0 | 0 |
| s3test_qwen35_9b_or_s2_godot-b4_meta | meta | qwen35_9b_or_s2 | 1558 | 0 | 1558 | 25 | 0 |
| s3test_qwen35_9b_or_s2_godot-b6_meta | meta | qwen35_9b_or_s2 | 1389 | 0 | 1389 | 45 | 0 |
| s3test_qwen35_9b_or_s2_mozilla-b5_infer | infer | qwen35_9b_or_s2 | 163 | 0 | 163 | 13 | 0 |
| s3test_qwen35_9b_or_s2_mozilla-b5_meta | meta | qwen35_9b_or_s2 | 1050 | 0 | 1050 | 0 | 0 |
| s3test_qwen35_9b_or_s2_mozilla-b6_meta | meta | qwen35_9b_or_s2 | 1584 | 0 | 1584 | 114 | 0 |
| s3test_qwen35_9b_or_s2_odoo-b5_infer | infer | qwen35_9b_or_s2 | 43 | 0 | 43 | 1 | 0 |
| s3test_qwen35_9b_or_s2_odoo-b5_meta | meta | qwen35_9b_or_s2 | 294 | 0 | 294 | 0 | 0 |
| s3test_qwen35_9b_or_s2_odoo-b6_meta | meta | qwen35_9b_or_s2 | 1172 | 0 | 1172 | 59 | 0 |

Records used: 63470; keys with errors only (left out): 0; records without core_ok_s3: 0.

## Checkpoint field of the responses against the pin

| model | trials | pinned checkpoint | responses with another value | values seen |
|---|---|---|---|---|
| luna | 12694 | none (not dated) | - | openai/gpt-6-luna (12694) |
| gemini31fl | 12694 | none (not dated) | - | google/gemini-3.1-flash-lite (12694) |
| qwen35_9b_or_s2 | 12694 | none (not dated) | - | qwen/qwen3.5-9b (12694) |
| gemma4_s3 | 12694 | none (not dated) | - | google/gemma-4-26b-a4b-it (12694) |
| deepseek41f_s3 | 12694 | deepseek/deepseek-v4.1-flash-1214 | 0 | deepseek/deepseek-v4.1-flash-1214 (12694) |

## Drift check (HYPOTHESES_v2 Section 2.1: canary before and after, condition none)

| model | units | before (%) | after (%) | change (pp) | pass->fail | fail->pass | McNemar p | same output (%) | model/provider/fingerprint | flagged |
|---|---|---|---|---|---|---|---|---|---|---|
| luna | 218 | 73.9 | 71.6 | -2.3 | 14 | 9 | 0.405 | 71.1 | same | no |
| gemini31fl | 218 | 68.8 | 69.7 | +0.9 | 12 | 14 | 0.845 | 66.1 | same | no |
| qwen35_9b_or_s2 | 218 | 40.4 | 42.7 | +2.3 | 24 | 29 | 0.583 | 34.3 | same | no |
| gemma4_s3 | 218 | 54.6 | 57.8 | +3.2 | 15 | 22 | 0.324 | 68.4 | same | no |
| deepseek41f_s3 | 218 | 62.4 | 61.5 | -0.9 | 25 | 23 | 0.885 | 53.0 | same | no |

- luna: first trial openai/gpt-6-luna / OpenAI / None; last trial openai/gpt-6-luna / OpenAI / None; distinct values 1.
- gemini31fl: first trial google/gemini-3.1-flash-lite / Google / None; last trial google/gemini-3.1-flash-lite / Google / None; distinct values 1.
- qwen35_9b_or_s2: first trial qwen/qwen3.5-9b / DeepInfra / None; last trial qwen/qwen3.5-9b / DeepInfra / None; distinct values 1.
- gemma4_s3: first trial google/gemma-4-26b-a4b-it / CoreWeave / None; last trial google/gemma-4-26b-a4b-it / CoreWeave / None; distinct values 1.
- deepseek41f_s3: first trial deepseek/deepseek-v4.1-flash-1214 / DeepSeek / 73542ed2c8053d571c85d712aa4ac397; last trial deepseek/deepseek-v4.1-flash-1214 / DeepSeek / 73542ed2c8053d571c85d712aa4ac397; distinct values 1.

Flagged: changed model, provider or system_fingerprint between the first and the last trial of the model, or McNemar p < 0.05. A flag changes no data; see the sensitivity analysis.

## Eligibility for H1-S3 (Section 3.2: at least 20 test tasks and mean core_ok_s3 of none on dev, over the models, below 0.90)

| pair | test tasks | none on dev (%) | models | in H1-S3 | why not | per model (%) |
|---|---|---|---|---|---|---|
| godot-b4 | 73 | 65.6 | 5 | yes | - | luna: 88.0, gemini31fl: 80.0, qwen35_9b_or_s2: 28.0, gemma4_s3: 64.0, deepseek41f_s3: 68.0 |
| dotnet-b5 | 53 | 75.2 | 5 | yes | - | luna: 100.0, gemini31fl: 80.0, qwen35_9b_or_s2: 36.0, gemma4_s3: 76.0, deepseek41f_s3: 84.0 |
| mozilla-b5 | 50 | 41.7 | 5 | yes | - | luna: 56.5, gemini31fl: 56.5, qwen35_9b_or_s2: 13.0, gemma4_s3: 21.7, deepseek41f_s3: 60.9 |
| django-b5 | 51 | 96.4 | 5 | no | zero-shot 96.4% is not below 90% | luna: 100.0, gemini31fl: 100.0, qwen35_9b_or_s2: 85.7, gemma4_s3: 100.0, deepseek41f_s3: 96.4 |
| odoo-b5 | 14 | 100.0 | 5 | no | descriptive pair; 14 test tasks, below 20; zero-shot 100.0% is not below 90% | luna: 100.0, gemini31fl: 100.0, qwen35_9b_or_s2: 100.0, gemma4_s3: 100.0, deepseek41f_s3: 100.0 |
| godot-b6 | 64 | 42.8 | 5 | yes | - | luna: 62.1, gemini31fl: 48.3, qwen35_9b_or_s2: 48.3, gemma4_s3: 20.7, deepseek41f_s3: 34.5 |
| mozilla-b6 | 70 | 72.0 | 5 | yes | - | luna: 86.7, gemini31fl: 83.3, qwen35_9b_or_s2: 46.7, gemma4_s3: 63.3, deepseek41f_s3: 80.0 |
| odoo-b6 | 53 | 66.5 | 5 | yes | - | luna: 87.1, gemini31fl: 83.9, qwen35_9b_or_s2: 45.2, gemma4_s3: 77.4, deepseek41f_s3: 38.7 |
| django-b6 | 64 | 12.2 | 5 | yes | - | luna: 30.4, gemini31fl: 4.3, qwen35_9b_or_s2: 8.7, gemma4_s3: 13.0, deepseek41f_s3: 4.3 |

## H1-S3 (confirmatory): selection vs none, exact two-sided sign test, Holm over these tests

| pair | model | tasks | better | worse | tied | mean diff (pp) | p | p (Holm) | supports |
|---|---|---|---|---|---|---|---|---|---|
| godot-b4 | deepseek41f_s3 | 73 | 41 | 0 | 32 | +30.1 | 9.09e-13 | 2.36e-11 | yes |
| godot-b4 | gemini31fl | 73 | 11 | 0 | 62 | +9.1 | 0.000977 | 0.00781 | yes |
| godot-b4 | gemma4_s3 | 73 | 35 | 0 | 38 | +39.3 | 5.82e-11 | 1.22e-09 | yes |
| godot-b4 | luna | 73 | 7 | 0 | 66 | +5.9 | 0.0156 | 0.0781 | no |
| godot-b4 | qwen35_9b_or_s2 | 73 | 68 | 0 | 5 | +74.9 | 6.78e-21 | 2.37e-19 | yes |
| dotnet-b5 | deepseek41f_s3 | 53 | 25 | 0 | 28 | +31.4 | 5.96e-08 | 8.94e-07 | yes |
| dotnet-b5 | gemini31fl | 53 | 18 | 0 | 35 | +19.5 | 7.63e-06 | 9.92e-05 | yes |
| dotnet-b5 | gemma4_s3 | 53 | 17 | 0 | 36 | +27.0 | 1.53e-05 | 0.000168 | yes |
| dotnet-b5 | luna | 53 | 4 | 0 | 49 | +6.3 | 0.125 | 0.5 | no |
| dotnet-b5 | qwen35_9b_or_s2 | 53 | 45 | 0 | 8 | +66.0 | 5.68e-14 | 1.65e-12 | yes |
| mozilla-b5 | deepseek41f_s3 | 50 | 24 | 2 | 24 | +28.7 | 1.05e-05 | 0.000126 | yes |
| mozilla-b5 | gemini31fl | 50 | 32 | 0 | 18 | +46.7 | 4.66e-10 | 8.85e-09 | yes |
| mozilla-b5 | gemma4_s3 | 50 | 37 | 0 | 13 | +60.7 | 1.46e-11 | 3.2e-10 | yes |
| mozilla-b5 | luna | 50 | 24 | 0 | 26 | +34.0 | 1.19e-07 | 1.67e-06 | yes |
| mozilla-b5 | qwen35_9b_or_s2 | 50 | 46 | 0 | 4 | +78.0 | 2.84e-14 | 8.53e-13 | yes |
| godot-b6 | deepseek41f_s3 | 64 | 56 | 0 | 8 | +63.0 | 2.78e-17 | 9.44e-16 | yes |
| godot-b6 | gemini31fl | 64 | 48 | 1 | 15 | +56.8 | 1.78e-13 | 4.8e-12 | yes |
| godot-b6 | gemma4_s3 | 64 | 53 | 0 | 11 | +64.6 | 2.22e-16 | 7.11e-15 | yes |
| godot-b6 | luna | 64 | 39 | 0 | 25 | +50.0 | 3.64e-12 | 9.09e-11 | yes |
| godot-b6 | qwen35_9b_or_s2 | 64 | 23 | 24 | 17 | -10.9 | 1 | 1 | no |
| mozilla-b6 | deepseek41f_s3 | 70 | 28 | 0 | 42 | +18.6 | 7.45e-09 | 1.19e-07 | yes |
| mozilla-b6 | gemini31fl | 70 | 31 | 0 | 39 | +26.7 | 9.31e-10 | 1.58e-08 | yes |
| mozilla-b6 | gemma4_s3 | 70 | 32 | 0 | 38 | +31.4 | 4.66e-10 | 8.85e-09 | yes |
| mozilla-b6 | luna | 70 | 14 | 0 | 56 | +13.3 | 0.000122 | 0.0011 | yes |
| mozilla-b6 | qwen35_9b_or_s2 | 70 | 48 | 0 | 22 | +44.3 | 7.11e-15 | 2.2e-13 | yes |
| odoo-b6 | deepseek41f_s3 | 53 | 45 | 0 | 8 | +49.1 | 5.68e-14 | 1.65e-12 | yes |
| odoo-b6 | gemini31fl | 53 | 5 | 8 | 40 | -1.3 | 0.581 | 1 | no |
| odoo-b6 | gemma4_s3 | 53 | 10 | 28 | 15 | -30.8 | 0.0051 | 0.0306 | no |
| odoo-b6 | luna | 53 | 11 | 0 | 42 | +17.6 | 0.000977 | 0.00781 | yes |
| odoo-b6 | qwen35_9b_or_s2 | 53 | 25 | 18 | 10 | +13.8 | 0.36 | 1 | no |
| django-b6 | deepseek41f_s3 | 64 | 44 | 3 | 17 | +51.6 | 2.46e-10 | 4.93e-09 | yes |
| django-b6 | gemini31fl | 64 | 54 | 0 | 10 | +56.8 | 1.11e-16 | 3.66e-15 | yes |
| django-b6 | gemma4_s3 | 64 | 38 | 10 | 16 | +42.2 | 6.17e-05 | 0.000617 | yes |
| django-b6 | luna | 64 | 43 | 1 | 20 | +51.6 | 5.12e-12 | 1.23e-10 | yes |
| django-b6 | qwen35_9b_or_s2 | 64 | 46 | 2 | 16 | +50.0 | 8.36e-12 | 1.92e-10 | yes |

Holm family: 35 tests registered (included pairs x models), 35 with data, a cell without data counts as p = 1; supports = adjusted p < 0.05 and a positive mean difference. Tests that support H1-S3: 29 of 35. With a family of 35 a test needs at least 11 tasks with a non-zero difference, all positive.

## H2-S3: selection vs fulldoc and section (margin 2 pp) and vs the retrieval conditions (secondary; all candidate pairs)

Against `fulldoc`:

| pair | model | tasks | files | mean diff (pp) | 95% CI (pp) | verdict |
|---|---|---|---|---|---|---|
| godot-b4 | deepseek41f_s3 | 73 | 42 | +6.4 | [+0.9, +13.6] | non-inferior |
| godot-b4 | gemini31fl | 73 | 42 | +4.1 | [-0.5, +10.0] | non-inferior |
| godot-b4 | gemma4_s3 | 73 | 42 | +14.6 | [+7.1, +23.3] | non-inferior |
| godot-b4 | luna | 73 | 42 | +7.8 | [+2.3, +14.8] | non-inferior |
| godot-b4 | qwen35_9b_or_s2 | 73 | 42 | +27.4 | [+13.4, +42.3] | non-inferior |
| dotnet-b5 | deepseek41f_s3 | 53 | 49 | +0.0 | [+0.0, +0.0] | non-inferior |
| dotnet-b5 | gemini31fl | 53 | 49 | +0.6 | [+0.0, +1.9] | non-inferior |
| dotnet-b5 | gemma4_s3 | 53 | 49 | +0.0 | [+0.0, +0.0] | non-inferior |
| dotnet-b5 | luna | 53 | 49 | +0.0 | [+0.0, +0.0] | non-inferior |
| dotnet-b5 | qwen35_9b_or_s2 | 53 | 49 | +5.0 | [+0.0, +10.9] | non-inferior |
| mozilla-b5 | deepseek41f_s3 | 50 | 40 | +0.0 | [+0.0, +0.0] | non-inferior |
| mozilla-b5 | gemini31fl | 50 | 40 | +1.3 | [+0.0, +4.4] | non-inferior |
| mozilla-b5 | gemma4_s3 | 50 | 40 | +2.0 | [+0.0, +6.7] | non-inferior |
| mozilla-b5 | luna | 50 | 40 | +0.0 | [+0.0, +0.0] | non-inferior |
| mozilla-b5 | qwen35_9b_or_s2 | 50 | 40 | +8.7 | [+3.4, +14.2] | non-inferior |
| django-b5 | deepseek41f_s3 | 51 | 32 | +0.7 | [+0.0, +2.3] | non-inferior |
| django-b5 | gemini31fl | 51 | 32 | +0.0 | [+0.0, +0.0] | non-inferior |
| django-b5 | gemma4_s3 | 51 | 32 | +0.0 | [+0.0, +0.0] | non-inferior |
| django-b5 | luna | 51 | 32 | +0.0 | [+0.0, +0.0] | non-inferior |
| django-b5 | qwen35_9b_or_s2 | 51 | 32 | +7.2 | [+0.7, +15.0] | non-inferior |
| godot-b6 | deepseek41f_s3 | 64 | 55 | +0.5 | [+0.0, +1.7] | non-inferior |
| godot-b6 | gemini31fl | 64 | 55 | +1.6 | [-1.1, +5.5] | non-inferior |
| godot-b6 | gemma4_s3 | 64 | 55 | +32.3 | [+20.3, +43.8] | non-inferior |
| godot-b6 | luna | 64 | 55 | +3.1 | [+0.0, +7.4] | non-inferior |
| godot-b6 | qwen35_9b_or_s2 | 64 | 55 | -40.1 | [-53.3, -26.6] | inferior |
| mozilla-b6 | deepseek41f_s3 | 70 | 62 | +0.5 | [+0.0, +1.5] | non-inferior |
| mozilla-b6 | gemini31fl | 70 | 62 | +0.0 | [+0.0, +0.0] | non-inferior |
| mozilla-b6 | gemma4_s3 | 70 | 62 | +0.5 | [+0.0, +1.5] | non-inferior |
| mozilla-b6 | luna | 70 | 62 | +0.0 | [+0.0, +0.0] | non-inferior |
| mozilla-b6 | qwen35_9b_or_s2 | 70 | 62 | +4.3 | [+1.0, +8.2] | non-inferior |
| odoo-b6 | deepseek41f_s3 | 53 | 45 | +42.1 | [+31.5, +51.9] | non-inferior |
| odoo-b6 | gemini31fl | 53 | 45 | -10.7 | [-25.0, +2.8] | inconclusive |
| odoo-b6 | gemma4_s3 | 53 | 45 | -8.2 | [-19.2, +3.3] | inconclusive |
| odoo-b6 | luna | 53 | 45 | +0.6 | [+0.0, +2.0] | non-inferior |
| odoo-b6 | qwen35_9b_or_s2 | 53 | 45 | -40.3 | [-51.7, -28.4] | inferior |
| django-b6 | deepseek41f_s3 | 64 | 46 | -6.8 | [-15.4, +1.6] | inconclusive |
| django-b6 | gemini31fl | 64 | 46 | +17.2 | [+5.6, +28.9] | non-inferior |
| django-b6 | gemma4_s3 | 64 | 46 | +17.7 | [+4.0, +31.8] | non-inferior |
| django-b6 | luna | 64 | 46 | -13.5 | [-21.7, -6.6] | inferior |
| django-b6 | qwen35_9b_or_s2 | 64 | 46 | +6.3 | [-4.3, +17.4] | inconclusive |

Against `section`:

| pair | model | tasks | files | mean diff (pp) | 95% CI (pp) | verdict |
|---|---|---|---|---|---|---|
| godot-b4 | deepseek41f_s3 | 73 | 42 | +7.8 | [+1.9, +15.0] | non-inferior |
| godot-b4 | gemini31fl | 73 | 42 | +6.8 | [+0.9, +15.0] | non-inferior |
| godot-b4 | gemma4_s3 | 73 | 42 | +17.8 | [+7.1, +29.4] | non-inferior |
| godot-b4 | luna | 73 | 42 | +5.5 | [+0.9, +11.3] | non-inferior |
| godot-b4 | qwen35_9b_or_s2 | 73 | 42 | +28.8 | [+14.3, +44.2] | non-inferior |
| dotnet-b5 | deepseek41f_s3 | 53 | 49 | +0.0 | [+0.0, +0.0] | non-inferior |
| dotnet-b5 | gemini31fl | 53 | 49 | +0.0 | [+0.0, +0.0] | non-inferior |
| dotnet-b5 | gemma4_s3 | 53 | 49 | +0.0 | [+0.0, +0.0] | non-inferior |
| dotnet-b5 | luna | 53 | 49 | +0.0 | [+0.0, +0.0] | non-inferior |
| dotnet-b5 | qwen35_9b_or_s2 | 53 | 49 | +7.5 | [+1.8, +14.7] | non-inferior |
| mozilla-b5 | deepseek41f_s3 | 50 | 40 | +0.0 | [-2.0, +2.0] | non-inferior |
| mozilla-b5 | gemini31fl | 50 | 40 | +0.7 | [+0.0, +2.2] | non-inferior |
| mozilla-b5 | gemma4_s3 | 50 | 40 | +1.3 | [+0.0, +4.4] | non-inferior |
| mozilla-b5 | luna | 50 | 40 | +0.0 | [+0.0, +0.0] | non-inferior |
| mozilla-b5 | qwen35_9b_or_s2 | 50 | 40 | +36.7 | [+26.2, +47.6] | non-inferior |
| django-b5 | deepseek41f_s3 | 51 | 32 | +1.3 | [+0.0, +3.3] | non-inferior |
| django-b5 | gemini31fl | 51 | 32 | +0.0 | [+0.0, +0.0] | non-inferior |
| django-b5 | gemma4_s3 | 51 | 32 | +0.0 | [+0.0, +0.0] | non-inferior |
| django-b5 | luna | 51 | 32 | +0.0 | [+0.0, +0.0] | non-inferior |
| django-b5 | qwen35_9b_or_s2 | 51 | 32 | +7.8 | [+1.7, +15.4] | non-inferior |
| godot-b6 | deepseek41f_s3 | 64 | 55 | +4.2 | [+1.7, +7.0] | non-inferior |
| godot-b6 | gemini31fl | 64 | 55 | -0.5 | [-1.7, +0.0] | non-inferior |
| godot-b6 | gemma4_s3 | 64 | 55 | +9.9 | [+3.1, +17.4] | non-inferior |
| godot-b6 | luna | 64 | 55 | +0.5 | [+0.0, +1.7] | non-inferior |
| godot-b6 | qwen35_9b_or_s2 | 64 | 55 | -43.8 | [-56.3, -31.2] | inferior |
| mozilla-b6 | deepseek41f_s3 | 70 | 62 | +0.0 | [+0.0, +0.0] | non-inferior |
| mozilla-b6 | gemini31fl | 70 | 62 | +0.0 | [+0.0, +0.0] | non-inferior |
| mozilla-b6 | gemma4_s3 | 70 | 62 | +0.0 | [+0.0, +0.0] | non-inferior |
| mozilla-b6 | luna | 70 | 62 | +0.0 | [+0.0, +0.0] | non-inferior |
| mozilla-b6 | qwen35_9b_or_s2 | 70 | 62 | +0.0 | [+0.0, +0.0] | non-inferior |
| odoo-b6 | deepseek41f_s3 | 53 | 45 | +46.5 | [+34.5, +58.0] | non-inferior |
| odoo-b6 | gemini31fl | 53 | 45 | +14.5 | [-6.1, +33.3] | inconclusive |
| odoo-b6 | gemma4_s3 | 53 | 45 | -22.0 | [-33.3, -10.0] | inferior |
| odoo-b6 | luna | 53 | 45 | +0.0 | [+0.0, +0.0] | non-inferior |
| odoo-b6 | qwen35_9b_or_s2 | 53 | 45 | -38.4 | [-49.7, -27.6] | inferior |
| django-b6 | deepseek41f_s3 | 64 | 46 | -9.9 | [-19.2, -1.1] | inconclusive |
| django-b6 | gemini31fl | 64 | 46 | +17.2 | [+8.6, +26.0] | non-inferior |
| django-b6 | gemma4_s3 | 64 | 46 | +15.6 | [+3.3, +28.6] | non-inferior |
| django-b6 | luna | 64 | 46 | -14.1 | [-22.6, -7.1] | inferior |
| django-b6 | qwen35_9b_or_s2 | 64 | 46 | +6.3 | [-4.7, +17.2] | inconclusive |

| pair | model | condition | tasks | better | worse | tied | mean diff (pp) | p | p (Holm) | higher |
|---|---|---|---|---|---|---|---|---|---|---|
| godot-b4 | deepseek41f_s3 | chunk | 73 | 45 | 0 | 28 | +42.5 | 5.68e-14 | 6.59e-12 | yes |
| godot-b4 | deepseek41f_s3 | bm25 | 73 | 46 | 0 | 27 | +42.0 | 2.84e-14 | 3.33e-12 | yes |
| godot-b4 | deepseek41f_s3 | dense | 73 | 30 | 0 | 43 | +28.3 | 1.86e-09 | 2.07e-07 | yes |
| godot-b4 | gemini31fl | chunk | 73 | 17 | 0 | 56 | +11.0 | 1.53e-05 | 0.00137 | yes |
| godot-b4 | gemini31fl | bm25 | 73 | 17 | 0 | 56 | +12.8 | 1.53e-05 | 0.00137 | yes |
| godot-b4 | gemini31fl | dense | 73 | 8 | 0 | 65 | +6.8 | 0.00781 | 0.484 | no |
| godot-b4 | gemma4_s3 | chunk | 73 | 35 | 0 | 38 | +42.5 | 5.82e-11 | 6.64e-09 | yes |
| godot-b4 | gemma4_s3 | bm25 | 73 | 32 | 0 | 41 | +37.0 | 4.66e-10 | 5.22e-08 | yes |
| godot-b4 | gemma4_s3 | dense | 73 | 27 | 0 | 46 | +28.3 | 1.49e-08 | 1.61e-06 | yes |
| godot-b4 | luna | chunk | 73 | 24 | 0 | 49 | +21.9 | 1.19e-07 | 1.24e-05 | yes |
| godot-b4 | luna | bm25 | 73 | 21 | 0 | 52 | +19.2 | 9.54e-07 | 9.63e-05 | yes |
| godot-b4 | luna | dense | 73 | 12 | 0 | 61 | +12.3 | 0.000488 | 0.0386 | yes |
| godot-b4 | qwen35_9b_or_s2 | chunk | 73 | 65 | 0 | 8 | +79.0 | 5.42e-20 | 6.45e-18 | yes |
| godot-b4 | qwen35_9b_or_s2 | bm25 | 73 | 68 | 0 | 5 | +83.1 | 6.78e-21 | 8.13e-19 | yes |
| godot-b4 | qwen35_9b_or_s2 | dense | 73 | 55 | 0 | 18 | +65.3 | 5.55e-17 | 6.55e-15 | yes |
| dotnet-b5 | deepseek41f_s3 | chunk | 53 | 6 | 0 | 47 | +5.7 | 0.0312 | 1 | no |
| dotnet-b5 | deepseek41f_s3 | bm25 | 53 | 9 | 0 | 44 | +9.4 | 0.00391 | 0.254 | no |
| dotnet-b5 | deepseek41f_s3 | dense | 53 | 5 | 0 | 48 | +5.7 | 0.0625 | 1 | no |
| dotnet-b5 | gemini31fl | chunk | 53 | 8 | 0 | 45 | +8.8 | 0.00781 | 0.484 | no |
| dotnet-b5 | gemini31fl | bm25 | 53 | 4 | 0 | 49 | +6.9 | 0.125 | 1 | no |
| dotnet-b5 | gemini31fl | dense | 53 | 3 | 0 | 50 | +3.1 | 0.25 | 1 | no |
| dotnet-b5 | gemma4_s3 | chunk | 53 | 4 | 0 | 49 | +5.0 | 0.125 | 1 | no |
| dotnet-b5 | gemma4_s3 | bm25 | 53 | 4 | 0 | 49 | +6.9 | 0.125 | 1 | no |
| dotnet-b5 | gemma4_s3 | dense | 53 | 6 | 0 | 47 | +8.2 | 0.0312 | 1 | no |
| dotnet-b5 | luna | chunk | 53 | 3 | 0 | 50 | +3.1 | 0.25 | 1 | no |
| dotnet-b5 | luna | bm25 | 53 | 4 | 0 | 49 | +3.8 | 0.125 | 1 | no |
| dotnet-b5 | luna | dense | 53 | 3 | 0 | 50 | +4.4 | 0.25 | 1 | no |
| dotnet-b5 | qwen35_9b_or_s2 | chunk | 53 | 25 | 1 | 27 | +30.2 | 8.05e-07 | 8.21e-05 | yes |
| dotnet-b5 | qwen35_9b_or_s2 | bm25 | 53 | 23 | 2 | 28 | +29.6 | 1.94e-05 | 0.00171 | yes |
| dotnet-b5 | qwen35_9b_or_s2 | dense | 53 | 23 | 2 | 28 | +27.0 | 1.94e-05 | 0.00171 | yes |
| mozilla-b5 | deepseek41f_s3 | chunk | 50 | 19 | 1 | 30 | +25.3 | 4.01e-05 | 0.0034 | yes |
| mozilla-b5 | deepseek41f_s3 | bm25 | 50 | 22 | 2 | 26 | +25.3 | 3.59e-05 | 0.00309 | yes |
| mozilla-b5 | deepseek41f_s3 | dense | 50 | 35 | 0 | 15 | +42.0 | 5.82e-11 | 6.64e-09 | yes |
| mozilla-b5 | gemini31fl | chunk | 50 | 8 | 0 | 42 | +9.3 | 0.00781 | 0.484 | no |
| mozilla-b5 | gemini31fl | bm25 | 50 | 8 | 0 | 42 | +12.0 | 0.00781 | 0.484 | no |
| mozilla-b5 | gemini31fl | dense | 50 | 13 | 0 | 37 | +16.7 | 0.000244 | 0.02 | yes |
| mozilla-b5 | gemma4_s3 | chunk | 50 | 11 | 0 | 39 | +14.7 | 0.000977 | 0.0713 | no |
| mozilla-b5 | gemma4_s3 | bm25 | 50 | 10 | 0 | 40 | +14.0 | 0.00195 | 0.137 | no |
| mozilla-b5 | gemma4_s3 | dense | 50 | 22 | 0 | 28 | +32.7 | 4.77e-07 | 4.91e-05 | yes |
| mozilla-b5 | luna | chunk | 50 | 12 | 0 | 38 | +17.3 | 0.000488 | 0.0386 | yes |
| mozilla-b5 | luna | bm25 | 50 | 10 | 0 | 40 | +10.7 | 0.00195 | 0.137 | no |
| mozilla-b5 | luna | dense | 50 | 21 | 0 | 29 | +30.7 | 9.54e-07 | 9.63e-05 | yes |
| mozilla-b5 | qwen35_9b_or_s2 | chunk | 50 | 28 | 0 | 22 | +44.0 | 7.45e-09 | 8.2e-07 | yes |
| mozilla-b5 | qwen35_9b_or_s2 | bm25 | 50 | 32 | 1 | 17 | +45.3 | 7.92e-09 | 8.63e-07 | yes |
| mozilla-b5 | qwen35_9b_or_s2 | dense | 50 | 39 | 0 | 11 | +60.0 | 3.64e-12 | 4.18e-10 | yes |
| django-b5 | deepseek41f_s3 | chunk | 51 | 5 | 0 | 46 | +5.9 | 0.0625 | 1 | no |
| django-b5 | deepseek41f_s3 | bm25 | 51 | 4 | 0 | 47 | +3.9 | 0.125 | 1 | no |
| django-b5 | deepseek41f_s3 | dense | 51 | 4 | 0 | 47 | +4.6 | 0.125 | 1 | no |
| django-b5 | gemini31fl | chunk | 51 | 0 | 0 | 51 | +0.0 | 1 | 1 | no |
| django-b5 | gemini31fl | bm25 | 51 | 0 | 0 | 51 | +0.0 | 1 | 1 | no |
| django-b5 | gemini31fl | dense | 51 | 0 | 0 | 51 | +0.0 | 1 | 1 | no |
| django-b5 | gemma4_s3 | chunk | 51 | 2 | 0 | 49 | +3.3 | 0.5 | 1 | no |
| django-b5 | gemma4_s3 | bm25 | 51 | 3 | 0 | 48 | +3.9 | 0.25 | 1 | no |
| django-b5 | gemma4_s3 | dense | 51 | 2 | 0 | 49 | +3.9 | 0.5 | 1 | no |
| django-b5 | luna | chunk | 51 | 2 | 0 | 49 | +1.3 | 0.5 | 1 | no |
| django-b5 | luna | bm25 | 51 | 1 | 0 | 50 | +0.7 | 1 | 1 | no |
| django-b5 | luna | dense | 51 | 3 | 0 | 48 | +2.6 | 0.25 | 1 | no |
| django-b5 | qwen35_9b_or_s2 | chunk | 51 | 21 | 1 | 29 | +26.1 | 1.1e-05 | 0.000998 | yes |
| django-b5 | qwen35_9b_or_s2 | bm25 | 51 | 15 | 1 | 35 | +19.0 | 0.000519 | 0.0394 | yes |
| django-b5 | qwen35_9b_or_s2 | dense | 51 | 17 | 2 | 32 | +16.3 | 0.000729 | 0.0546 | no |
| godot-b6 | deepseek41f_s3 | chunk | 64 | 10 | 0 | 54 | +9.4 | 0.00195 | 0.137 | no |
| godot-b6 | deepseek41f_s3 | bm25 | 64 | 8 | 0 | 56 | +8.3 | 0.00781 | 0.484 | no |
| godot-b6 | deepseek41f_s3 | dense | 64 | 1 | 0 | 63 | +1.0 | 1 | 1 | no |
| godot-b6 | gemini31fl | chunk | 64 | 5 | 0 | 59 | +6.3 | 0.0625 | 1 | no |
| godot-b6 | gemini31fl | bm25 | 64 | 2 | 0 | 62 | +1.6 | 0.5 | 1 | no |
| godot-b6 | gemini31fl | dense | 64 | 0 | 1 | 63 | -0.5 | 1 | 1 | no |
| godot-b6 | gemma4_s3 | chunk | 64 | 29 | 1 | 34 | +34.9 | 5.77e-08 | 6.18e-06 | yes |
| godot-b6 | gemma4_s3 | bm25 | 64 | 23 | 1 | 40 | +25.5 | 2.98e-06 | 0.000283 | yes |
| godot-b6 | gemma4_s3 | dense | 64 | 15 | 2 | 47 | +18.2 | 0.00235 | 0.157 | no |
| godot-b6 | luna | chunk | 64 | 25 | 0 | 39 | +25.5 | 5.96e-08 | 6.32e-06 | yes |
| godot-b6 | luna | bm25 | 64 | 25 | 0 | 39 | +26.0 | 5.96e-08 | 6.32e-06 | yes |
| godot-b6 | luna | dense | 64 | 11 | 0 | 53 | +12.5 | 0.000977 | 0.0713 | no |
| godot-b6 | qwen35_9b_or_s2 | chunk | 64 | 10 | 32 | 22 | -27.6 | 0.000941 | 0.0696 | no |
| godot-b6 | qwen35_9b_or_s2 | bm25 | 64 | 13 | 28 | 23 | -22.9 | 0.0275 | 1 | no |
| godot-b6 | qwen35_9b_or_s2 | dense | 64 | 4 | 33 | 27 | -33.9 | 1.08e-06 | 0.000107 | no |
| mozilla-b6 | deepseek41f_s3 | chunk | 70 | 2 | 0 | 68 | +1.4 | 0.5 | 1 | no |
| mozilla-b6 | deepseek41f_s3 | bm25 | 70 | 3 | 0 | 67 | +3.3 | 0.25 | 1 | no |
| mozilla-b6 | deepseek41f_s3 | dense | 70 | 2 | 0 | 68 | +1.0 | 0.5 | 1 | no |
| mozilla-b6 | gemini31fl | chunk | 70 | 1 | 0 | 69 | +1.4 | 1 | 1 | no |
| mozilla-b6 | gemini31fl | bm25 | 70 | 1 | 0 | 69 | +1.4 | 1 | 1 | no |
| mozilla-b6 | gemini31fl | dense | 70 | 2 | 0 | 68 | +1.9 | 0.5 | 1 | no |
| mozilla-b6 | gemma4_s3 | chunk | 70 | 1 | 0 | 69 | +1.4 | 1 | 1 | no |
| mozilla-b6 | gemma4_s3 | bm25 | 70 | 1 | 0 | 69 | +1.4 | 1 | 1 | no |
| mozilla-b6 | gemma4_s3 | dense | 70 | 4 | 0 | 66 | +4.3 | 0.125 | 1 | no |
| mozilla-b6 | luna | chunk | 70 | 1 | 0 | 69 | +0.5 | 1 | 1 | no |
| mozilla-b6 | luna | bm25 | 70 | 1 | 0 | 69 | +1.4 | 1 | 1 | no |
| mozilla-b6 | luna | dense | 70 | 3 | 0 | 67 | +3.3 | 0.25 | 1 | no |
| mozilla-b6 | qwen35_9b_or_s2 | chunk | 70 | 2 | 0 | 68 | +2.4 | 0.5 | 1 | no |
| mozilla-b6 | qwen35_9b_or_s2 | bm25 | 70 | 2 | 0 | 68 | +2.4 | 0.5 | 1 | no |
| mozilla-b6 | qwen35_9b_or_s2 | dense | 70 | 9 | 0 | 61 | +7.6 | 0.00391 | 0.254 | no |
| odoo-b6 | deepseek41f_s3 | chunk | 53 | 19 | 0 | 34 | +27.0 | 3.81e-06 | 0.000351 | yes |
| odoo-b6 | deepseek41f_s3 | bm25 | 53 | 13 | 1 | 39 | +18.9 | 0.00183 | 0.13 | no |
| odoo-b6 | deepseek41f_s3 | dense | 53 | 7 | 1 | 45 | +8.2 | 0.0703 | 1 | no |
| odoo-b6 | gemini31fl | chunk | 53 | 4 | 8 | 41 | -5.0 | 0.388 | 1 | no |
| odoo-b6 | gemini31fl | bm25 | 53 | 2 | 10 | 41 | -9.4 | 0.0386 | 1 | no |
| odoo-b6 | gemini31fl | dense | 53 | 0 | 12 | 41 | -14.5 | 0.000488 | 0.0386 | no |
| odoo-b6 | gemma4_s3 | chunk | 53 | 8 | 33 | 12 | -39.6 | 0.000112 | 0.00931 | no |
| odoo-b6 | gemma4_s3 | bm25 | 53 | 9 | 32 | 12 | -39.0 | 0.000431 | 0.0349 | no |
| odoo-b6 | gemma4_s3 | dense | 53 | 4 | 31 | 18 | -46.5 | 3.47e-06 | 0.000322 | no |
| odoo-b6 | luna | chunk | 53 | 9 | 0 | 44 | +15.7 | 0.00391 | 0.254 | no |
| odoo-b6 | luna | bm25 | 53 | 7 | 0 | 46 | +11.3 | 0.0156 | 0.859 | no |
| odoo-b6 | luna | dense | 53 | 4 | 0 | 49 | +6.9 | 0.125 | 1 | no |
| odoo-b6 | qwen35_9b_or_s2 | chunk | 53 | 11 | 28 | 14 | -16.4 | 0.00948 | 0.54 | no |
| odoo-b6 | qwen35_9b_or_s2 | bm25 | 53 | 11 | 31 | 11 | -21.4 | 0.00289 | 0.191 | no |
| odoo-b6 | qwen35_9b_or_s2 | dense | 53 | 4 | 32 | 17 | -33.3 | 1.94e-06 | 0.000188 | no |
| django-b6 | deepseek41f_s3 | chunk | 64 | 16 | 22 | 26 | +1.6 | 0.418 | 1 | no |
| django-b6 | deepseek41f_s3 | bm25 | 64 | 13 | 19 | 32 | +2.1 | 0.377 | 1 | no |
| django-b6 | deepseek41f_s3 | dense | 64 | 11 | 21 | 32 | -8.9 | 0.11 | 1 | no |
| django-b6 | gemini31fl | chunk | 64 | 38 | 7 | 19 | +31.8 | 3.12e-06 | 0.000293 | yes |
| django-b6 | gemini31fl | bm25 | 64 | 29 | 12 | 23 | +23.4 | 0.0115 | 0.644 | no |
| django-b6 | gemini31fl | dense | 64 | 30 | 8 | 26 | +17.7 | 0.000472 | 0.0378 | yes |
| django-b6 | gemma4_s3 | chunk | 64 | 36 | 6 | 22 | +39.6 | 2.83e-06 | 0.000272 | yes |
| django-b6 | gemma4_s3 | bm25 | 64 | 33 | 4 | 27 | +39.1 | 1.08e-06 | 0.000107 | yes |
| django-b6 | gemma4_s3 | dense | 64 | 24 | 3 | 37 | +25.0 | 4.92e-05 | 0.00414 | yes |
| django-b6 | luna | chunk | 64 | 15 | 16 | 33 | +1.0 | 1 | 1 | no |
| django-b6 | luna | bm25 | 64 | 14 | 15 | 35 | +4.2 | 1 | 1 | no |
| django-b6 | luna | dense | 64 | 4 | 15 | 45 | -11.5 | 0.0192 | 1 | no |
| django-b6 | qwen35_9b_or_s2 | chunk | 64 | 22 | 20 | 22 | +2.6 | 0.878 | 1 | no |
| django-b6 | qwen35_9b_or_s2 | bm25 | 64 | 19 | 19 | 26 | +3.1 | 1 | 1 | no |
| django-b6 | qwen35_9b_or_s2 | dense | 64 | 12 | 26 | 26 | -12.5 | 0.0336 | 1 | no |

Holm family: 120 tests (chunk is TF-IDF).

| pair | model | vs fulldoc | vs section | higher than chunk, bm25 and dense | cell |
|---|---|---|---|---|---|
| godot-b4 | luna | non-inferior | non-inferior | yes | supported |
| godot-b4 | gemini31fl | non-inferior | non-inferior | no | inconclusive |
| godot-b4 | qwen35_9b_or_s2 | non-inferior | non-inferior | yes | supported |
| godot-b4 | gemma4_s3 | non-inferior | non-inferior | yes | supported |
| godot-b4 | deepseek41f_s3 | non-inferior | non-inferior | yes | supported |
| dotnet-b5 | luna | non-inferior | non-inferior | no | inconclusive |
| dotnet-b5 | gemini31fl | non-inferior | non-inferior | no | inconclusive |
| dotnet-b5 | qwen35_9b_or_s2 | non-inferior | non-inferior | yes | supported |
| dotnet-b5 | gemma4_s3 | non-inferior | non-inferior | no | inconclusive |
| dotnet-b5 | deepseek41f_s3 | non-inferior | non-inferior | no | inconclusive |
| mozilla-b5 | luna | non-inferior | non-inferior | no | inconclusive |
| mozilla-b5 | gemini31fl | non-inferior | non-inferior | no | inconclusive |
| mozilla-b5 | qwen35_9b_or_s2 | non-inferior | non-inferior | yes | supported |
| mozilla-b5 | gemma4_s3 | non-inferior | non-inferior | no | inconclusive |
| mozilla-b5 | deepseek41f_s3 | non-inferior | non-inferior | yes | supported |
| django-b5 | luna | non-inferior | non-inferior | no | inconclusive |
| django-b5 | gemini31fl | non-inferior | non-inferior | no | inconclusive |
| django-b5 | qwen35_9b_or_s2 | non-inferior | non-inferior | no | inconclusive |
| django-b5 | gemma4_s3 | non-inferior | non-inferior | no | inconclusive |
| django-b5 | deepseek41f_s3 | non-inferior | non-inferior | no | inconclusive |
| godot-b6 | luna | non-inferior | non-inferior | no | inconclusive |
| godot-b6 | gemini31fl | non-inferior | non-inferior | no | inconclusive |
| godot-b6 | qwen35_9b_or_s2 | inferior | inferior | no | clearly against |
| godot-b6 | gemma4_s3 | non-inferior | non-inferior | no | inconclusive |
| godot-b6 | deepseek41f_s3 | non-inferior | non-inferior | no | inconclusive |
| mozilla-b6 | luna | non-inferior | non-inferior | no | inconclusive |
| mozilla-b6 | gemini31fl | non-inferior | non-inferior | no | inconclusive |
| mozilla-b6 | qwen35_9b_or_s2 | non-inferior | non-inferior | no | inconclusive |
| mozilla-b6 | gemma4_s3 | non-inferior | non-inferior | no | inconclusive |
| mozilla-b6 | deepseek41f_s3 | non-inferior | non-inferior | no | inconclusive |
| odoo-b6 | luna | non-inferior | non-inferior | no | inconclusive |
| odoo-b6 | gemini31fl | inconclusive | inconclusive | no | inconclusive |
| odoo-b6 | qwen35_9b_or_s2 | inferior | inferior | no | clearly against |
| odoo-b6 | gemma4_s3 | inconclusive | inferior | no | clearly against |
| odoo-b6 | deepseek41f_s3 | non-inferior | non-inferior | no | inconclusive |
| django-b6 | luna | inferior | inferior | no | clearly against |
| django-b6 | gemini31fl | non-inferior | non-inferior | no | inconclusive |
| django-b6 | qwen35_9b_or_s2 | inconclusive | inconclusive | no | inconclusive |
| django-b6 | gemma4_s3 | non-inferior | non-inferior | yes | supported |
| django-b6 | deepseek41f_s3 | inconclusive | inconclusive | no | inconclusive |

Summary over the candidate pairs: **not supported**; over the pairs included in H1-S3: **not supported**.

## H5-S3 (exploratory): kind inferred from the code - kind from metadata, B4 and B5 (margin 5 pp)

| pair | model | tasks | files | mean diff (pp) | 95% CI (pp) | cell |
|---|---|---|---|---|---|---|
| godot-b4 | deepseek41f_s3 | 73 | 42 | -33.8 | [-50.0, -19.1] | clearly against |
| godot-b4 | gemini31fl | 73 | 42 | -25.1 | [-39.4, -12.7] | clearly against |
| godot-b4 | gemma4_s3 | 73 | 42 | -24.7 | [-38.2, -13.0] | clearly against |
| godot-b4 | luna | 73 | 42 | -27.9 | [-42.8, -14.6] | clearly against |
| godot-b4 | qwen35_9b_or_s2 | 73 | 42 | -34.2 | [-51.0, -19.0] | clearly against |
| dotnet-b5 | deepseek41f_s3 | 53 | 49 | +0.0 | [+0.0, +0.0] | supported |
| dotnet-b5 | gemini31fl | 53 | 49 | +0.0 | [+0.0, +0.0] | supported |
| dotnet-b5 | gemma4_s3 | 53 | 49 | +0.0 | [+0.0, +0.0] | supported |
| dotnet-b5 | luna | 53 | 49 | +0.0 | [+0.0, +0.0] | supported |
| dotnet-b5 | qwen35_9b_or_s2 | 53 | 49 | +0.0 | [-1.9, +1.9] | supported |
| mozilla-b5 | deepseek41f_s3 | 50 | 40 | -9.3 | [-19.1, -1.7] | inconclusive |
| mozilla-b5 | gemini31fl | 50 | 40 | -10.0 | [-19.6, -2.0] | inconclusive |
| mozilla-b5 | gemma4_s3 | 50 | 40 | -10.7 | [-20.1, -3.3] | inconclusive |
| mozilla-b5 | luna | 50 | 40 | -10.7 | [-20.4, -2.8] | inconclusive |
| mozilla-b5 | qwen35_9b_or_s2 | 50 | 40 | -12.7 | [-23.1, -4.2] | inconclusive |
| django-b5 | deepseek41f_s3 | 51 | 32 | +0.0 | [+0.0, +0.0] | supported |
| django-b5 | gemini31fl | 51 | 32 | -0.7 | [-2.0, +0.0] | supported |
| django-b5 | gemma4_s3 | 51 | 32 | +0.0 | [+0.0, +0.0] | supported |
| django-b5 | luna | 51 | 32 | +0.0 | [+0.0, +0.0] | supported |
| django-b5 | qwen35_9b_or_s2 | 51 | 32 | +1.3 | [-1.3, +3.9] | supported |

Summary over the candidate pairs: **not supported**; over the included pairs: **not supported**.

## Gain of selection against zero-shot compliance (exploratory, Spearman as in Study 1)

| pairs | cells (pair x model) | rho | p | method |
|---|---|---|---|---|
| all candidate pairs | 40 | -0.835 | 0.0001 | monte-carlo |
| godot-b4 | 5 | -1 | 0.0167 | exact |
| dotnet-b5 | 5 | -1 | 0.0167 | exact |
| mozilla-b5 | 5 | -1 | 0.0167 | exact |
| django-b5 | 5 | -1 | 0.05 | exact |
| godot-b6 | 5 | -1 | 0.0167 | exact |
| mozilla-b6 | 5 | -1 | 0.0167 | exact |
| odoo-b6 | 5 | -0.1 | 0.95 | exact |
| django-b6 | 5 | -0.7 | 0.233 | exact |

## Pairs outside H1-S3: selection vs none (descriptive; p not adjusted)

| pair | model | tasks | none (%) | selection (%) | mean diff (pp) | better | worse | tied | p |
|---|---|---|---|---|---|---|---|---|---|
| django-b5 | deepseek41f_s3 | 51 | 98.7 | 100.0 | +1.3 | 2 | 0 | 49 | 0.5 |
| django-b5 | gemini31fl | 51 | 100.0 | 100.0 | +0.0 | 0 | 0 | 51 | 1 |
| django-b5 | gemma4_s3 | 51 | 100.0 | 100.0 | +0.0 | 0 | 0 | 51 | 1 |
| django-b5 | luna | 51 | 100.0 | 100.0 | +0.0 | 0 | 0 | 51 | 1 |
| django-b5 | qwen35_9b_or_s2 | 51 | 82.4 | 95.4 | +13.1 | 13 | 3 | 35 | 0.0213 |
| odoo-b5 | deepseek41f_s3 | 14 | 100.0 | 100.0 | +0.0 | 0 | 0 | 14 | 1 |
| odoo-b5 | gemini31fl | 14 | 100.0 | 100.0 | +0.0 | 0 | 0 | 14 | 1 |
| odoo-b5 | gemma4_s3 | 14 | 100.0 | 100.0 | +0.0 | 0 | 0 | 14 | 1 |
| odoo-b5 | luna | 14 | 100.0 | 100.0 | +0.0 | 0 | 0 | 14 | 1 |
| odoo-b5 | qwen35_9b_or_s2 | 14 | 95.2 | 100.0 | +4.8 | 2 | 0 | 12 | 0.5 |

## Tasks by pair and stratum

The rules G1, O2 and J2 have fewer than 20 test tasks and are reported at the level of the pair only (Section 1.3). Values are the mean over the models of core_ok_s3 (mean over the tasks of the stratum).

| pair | stratum | tasks | none (%) | selection (%) |
|---|---|---|---|---|
| godot-b4 | input_parameter | 49 | 77.3 | 99.9 |
| godot-b4 | output_parameter | 24 | 48.1 | 98.9 |
| dotnet-b5 | instance_field | 16 | 71.2 | 99.6 |
| dotnet-b5 | local_function | 2 | 86.7 | 100.0 |
| dotnet-b5 | method | 10 | 93.3 | 98.7 |
| dotnet-b5 | public_field | 8 | 86.7 | 99.2 |
| dotnet-b5 | static_field | 16 | 42.9 | 100.0 |
| dotnet-b5 | threadstatic_field | 1 | 53.3 | 100.0 |
| mozilla-b5 | field_nonpublic | 12 | 45.6 | 100.0 |
| mozilla-b5 | method | 38 | 51.4 | 99.5 |
| django-b5 | class | 4 | 95.0 | 100.0 |
| django-b5 | function | 10 | 97.3 | 100.0 |
| django-b5 | method | 17 | 94.5 | 97.3 |
| django-b5 | variable | 20 | 97.3 | 100.0 |
| odoo-b5 | parameter | 14 | 99.0 | 100.0 |
| godot-b6 | G1 | 3 | pair level only | pair level only |
| godot-b6 | G6 | 61 | 44.9 | 89.9 |
| mozilla-b6 | M2 | 70 | 73.1 | 100.0 |
| odoo-b6 | O1 | 42 | 76.3 | 76.2 |
| odoo-b6 | O2 | 11 | pair level only | pair level only |
| django-b6 | J2 | 14 | pair level only | pair level only |
| django-b6 | J3 | 50 | 13.6 | 60.4 |

## H4-S3 (descriptive): B4 exact match with the developer's name, and B4 by origin of the rename

Tasks by origin: all 73, developer 14, tool 59. exact = share of tasks (mean over the rounds); no test.

| model | condition | tasks | origin | exact match (%) |
|---|---|---|---|---|
| luna | none | 73 | all | 90.9 |
| luna | none | 14 | developer | 92.9 |
| luna | none | 59 | tool | 90.4 |
| luna | fulldoc | 73 | all | 77.6 |
| luna | fulldoc | 14 | developer | 81.0 |
| luna | fulldoc | 59 | tool | 76.8 |
| luna | section | 73 | all | 77.2 |
| luna | section | 14 | developer | 78.6 |
| luna | section | 59 | tool | 76.8 |
| luna | chunk | 73 | all | 75.3 |
| luna | chunk | 14 | developer | 83.3 |
| luna | chunk | 59 | tool | 73.4 |
| luna | bm25 | 73 | all | 78.1 |
| luna | bm25 | 14 | developer | 78.6 |
| luna | bm25 | 59 | tool | 78.0 |
| luna | dense | 73 | all | 84.9 |
| luna | dense | 14 | developer | 95.2 |
| luna | dense | 59 | tool | 82.5 |
| luna | graph | 73 | all | 84.0 |
| luna | graph | 14 | developer | 92.9 |
| luna | graph | 59 | tool | 81.9 |
| luna | graph[infer] | 73 | all | 63.0 |
| luna | graph[infer] | 14 | developer | 78.6 |
| luna | graph[infer] | 59 | tool | 59.3 |
| gemini31fl | none | 73 | all | 65.3 |
| gemini31fl | none | 14 | developer | 90.5 |
| gemini31fl | none | 59 | tool | 59.3 |
| gemini31fl | fulldoc | 73 | all | 84.9 |
| gemini31fl | fulldoc | 14 | developer | 90.5 |
| gemini31fl | fulldoc | 59 | tool | 83.6 |
| gemini31fl | section | 73 | all | 72.6 |
| gemini31fl | section | 14 | developer | 54.8 |
| gemini31fl | section | 59 | tool | 76.8 |
| gemini31fl | chunk | 73 | all | 71.7 |
| gemini31fl | chunk | 14 | developer | 81.0 |
| gemini31fl | chunk | 59 | tool | 69.5 |
| gemini31fl | bm25 | 73 | all | 70.3 |
| gemini31fl | bm25 | 14 | developer | 76.2 |
| gemini31fl | bm25 | 59 | tool | 68.9 |
| gemini31fl | dense | 73 | all | 78.1 |
| gemini31fl | dense | 14 | developer | 92.9 |
| gemini31fl | dense | 59 | tool | 74.6 |
| gemini31fl | graph | 73 | all | 76.7 |
| gemini31fl | graph | 14 | developer | 71.4 |
| gemini31fl | graph | 59 | tool | 78.0 |
| gemini31fl | graph[infer] | 73 | all | 58.9 |
| gemini31fl | graph[infer] | 14 | developer | 57.1 |
| gemini31fl | graph[infer] | 59 | tool | 59.3 |
| qwen35_9b_or_s2 | none | 73 | all | 19.6 |
| qwen35_9b_or_s2 | none | 14 | developer | 14.3 |
| qwen35_9b_or_s2 | none | 59 | tool | 20.9 |
| qwen35_9b_or_s2 | fulldoc | 73 | all | 59.4 |
| qwen35_9b_or_s2 | fulldoc | 14 | developer | 7.1 |
| qwen35_9b_or_s2 | fulldoc | 59 | tool | 71.8 |
| qwen35_9b_or_s2 | section | 73 | all | 46.1 |
| qwen35_9b_or_s2 | section | 14 | developer | 4.8 |
| qwen35_9b_or_s2 | section | 59 | tool | 55.9 |
| qwen35_9b_or_s2 | chunk | 73 | all | 16.9 |
| qwen35_9b_or_s2 | chunk | 14 | developer | 7.1 |
| qwen35_9b_or_s2 | chunk | 59 | tool | 19.2 |
| qwen35_9b_or_s2 | bm25 | 73 | all | 12.8 |
| qwen35_9b_or_s2 | bm25 | 14 | developer | 16.7 |
| qwen35_9b_or_s2 | bm25 | 59 | tool | 11.9 |
| qwen35_9b_or_s2 | dense | 73 | all | 32.0 |
| qwen35_9b_or_s2 | dense | 14 | developer | 38.1 |
| qwen35_9b_or_s2 | dense | 59 | tool | 30.5 |
| qwen35_9b_or_s2 | graph | 73 | all | 74.4 |
| qwen35_9b_or_s2 | graph | 14 | developer | 40.5 |
| qwen35_9b_or_s2 | graph | 59 | tool | 82.5 |
| qwen35_9b_or_s2 | graph[infer] | 73 | all | 49.3 |
| qwen35_9b_or_s2 | graph[infer] | 14 | developer | 47.6 |
| qwen35_9b_or_s2 | graph[infer] | 59 | tool | 49.7 |
| gemma4_s3 | none | 73 | all | 51.6 |
| gemma4_s3 | none | 14 | developer | 21.4 |
| gemma4_s3 | none | 59 | tool | 58.8 |
| gemma4_s3 | fulldoc | 73 | all | 77.2 |
| gemma4_s3 | fulldoc | 14 | developer | 76.2 |
| gemma4_s3 | fulldoc | 59 | tool | 77.4 |
| gemma4_s3 | section | 73 | all | 67.1 |
| gemma4_s3 | section | 14 | developer | 28.6 |
| gemma4_s3 | section | 59 | tool | 76.3 |
| gemma4_s3 | chunk | 73 | all | 54.8 |
| gemma4_s3 | chunk | 14 | developer | 14.3 |
| gemma4_s3 | chunk | 59 | tool | 64.4 |
| gemma4_s3 | bm25 | 73 | all | 61.2 |
| gemma4_s3 | bm25 | 14 | developer | 28.6 |
| gemma4_s3 | bm25 | 59 | tool | 68.9 |
| gemma4_s3 | dense | 73 | all | 70.3 |
| gemma4_s3 | dense | 14 | developer | 54.8 |
| gemma4_s3 | dense | 59 | tool | 74.0 |
| gemma4_s3 | graph | 73 | all | 87.7 |
| gemma4_s3 | graph | 14 | developer | 92.9 |
| gemma4_s3 | graph | 59 | tool | 86.4 |
| gemma4_s3 | graph[infer] | 73 | all | 68.0 |
| gemma4_s3 | graph[infer] | 14 | developer | 78.6 |
| gemma4_s3 | graph[infer] | 59 | tool | 65.5 |
| deepseek41f_s3 | none | 73 | all | 63.5 |
| deepseek41f_s3 | none | 14 | developer | 64.3 |
| deepseek41f_s3 | none | 59 | tool | 63.3 |
| deepseek41f_s3 | fulldoc | 73 | all | 88.1 |
| deepseek41f_s3 | fulldoc | 14 | developer | 85.7 |
| deepseek41f_s3 | fulldoc | 59 | tool | 88.7 |
| deepseek41f_s3 | section | 73 | all | 81.7 |
| deepseek41f_s3 | section | 14 | developer | 69.0 |
| deepseek41f_s3 | section | 59 | tool | 84.7 |
| deepseek41f_s3 | chunk | 73 | all | 54.8 |
| deepseek41f_s3 | chunk | 14 | developer | 50.0 |
| deepseek41f_s3 | chunk | 59 | tool | 55.9 |
| deepseek41f_s3 | bm25 | 73 | all | 53.9 |
| deepseek41f_s3 | bm25 | 14 | developer | 35.7 |
| deepseek41f_s3 | bm25 | 59 | tool | 58.2 |
| deepseek41f_s3 | dense | 73 | all | 69.9 |
| deepseek41f_s3 | dense | 14 | developer | 78.6 |
| deepseek41f_s3 | dense | 59 | tool | 67.8 |
| deepseek41f_s3 | graph | 73 | all | 90.9 |
| deepseek41f_s3 | graph | 14 | developer | 97.6 |
| deepseek41f_s3 | graph | 59 | tool | 89.3 |
| deepseek41f_s3 | graph[infer] | 73 | all | 62.6 |
| deepseek41f_s3 | graph[infer] | 14 | developer | 85.7 |
| deepseek41f_s3 | graph[infer] | 59 | tool | 57.1 |

B4, selection vs none by origin of the rename:

| origin | model | tasks | none (%) | selection (%) | mean diff (pp) | better | worse | tied |
|---|---|---|---|---|---|---|---|---|
| developer | deepseek41f_s3 | 14 | 64.3 | 100.0 | +35.7 | 10 | 0 | 4 |
| developer | gemini31fl | 14 | 95.2 | 100.0 | +4.8 | 2 | 0 | 12 |
| developer | gemma4_s3 | 14 | 21.4 | 100.0 | +78.6 | 13 | 0 | 1 |
| developer | luna | 14 | 92.9 | 100.0 | +7.1 | 1 | 0 | 13 |
| developer | qwen35_9b_or_s2 | 14 | 14.3 | 100.0 | +85.7 | 14 | 0 | 0 |
| tool | deepseek41f_s3 | 59 | 71.2 | 100.0 | +28.8 | 31 | 0 | 28 |
| tool | gemini31fl | 59 | 88.7 | 98.9 | +10.2 | 9 | 0 | 50 |
| tool | gemma4_s3 | 59 | 70.1 | 100.0 | +29.9 | 22 | 0 | 37 |
| tool | luna | 59 | 94.4 | 100.0 | +5.6 | 6 | 0 | 53 |
| tool | qwen35_9b_or_s2 | 59 | 26.0 | 98.3 | +72.3 | 54 | 0 | 5 |

## Mozilla B5 by group of directories (sensitivity; dom/media/, dom/xslt/, parser/html/, accessible/windows/ against all others)

Tasks: four directories 32, all others 18.

| group | model | tasks | none (%) | selection (%) | mean diff (pp) | better | worse | tied | p |
|---|---|---|---|---|---|---|---|---|---|
| four directories | deepseek41f_s3 | 32 | 69.8 | 97.9 | +28.1 | 17 | 2 | 13 | 0.000729 |
| four directories | gemini31fl | 32 | 58.3 | 100.0 | +41.7 | 17 | 0 | 15 | 1.53e-05 |
| four directories | gemma4_s3 | 32 | 41.7 | 100.0 | +58.3 | 23 | 0 | 9 | 2.38e-07 |
| four directories | luna | 32 | 67.7 | 100.0 | +32.3 | 16 | 0 | 16 | 3.05e-05 |
| four directories | qwen35_9b_or_s2 | 32 | 26.0 | 99.0 | +72.9 | 28 | 0 | 4 | 7.45e-09 |
| all others | deepseek41f_s3 | 18 | 70.4 | 100.0 | +29.6 | 7 | 0 | 11 | 0.0156 |
| all others | gemini31fl | 18 | 44.4 | 100.0 | +55.6 | 15 | 0 | 3 | 6.1e-05 |
| all others | gemma4_s3 | 18 | 35.2 | 100.0 | +64.8 | 14 | 0 | 4 | 0.000122 |
| all others | luna | 18 | 63.0 | 100.0 | +37.0 | 8 | 0 | 10 | 0.00781 |
| all others | qwen35_9b_or_s2 | 18 | 13.0 | 100.0 | +87.0 | 18 | 0 | 0 | 7.63e-06 |

## Results by condition (exploratory)

core_ok_s3, parsed answers and exact_match (B4 only) in % (mean over tasks of the mean over rounds); retrieval = share of graph trials that brought back the rules of the task; tokens are means per trial; cost is the sum in USD; at limit = trials that ended at the output limit.

| pair | model | condition | tasks | trials | core_ok_s3 | parsed | exact | retrieval | prompt tok | completion tok | cost | at limit |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| godot-b4 | luna | none | 73 | 219 | 94.1 | 100.0 | 90.9 | n/a | 405 | 268 | 0.0382 | 0 |
| godot-b4 | luna | fulldoc | 73 | 219 | 92.2 | 100.0 | 77.6 | n/a | 4,233 | 161 | 0.1104 | 0 |
| godot-b4 | luna | section | 73 | 219 | 94.5 | 100.0 | 77.2 | n/a | 547 | 182 | 0.0319 | 0 |
| godot-b4 | luna | chunk | 73 | 219 | 78.1 | 100.0 | 75.3 | n/a | 787 | 265 | 0.0463 | 0 |
| godot-b4 | luna | bm25 | 73 | 219 | 80.8 | 100.0 | 78.1 | n/a | 891 | 280 | 0.0502 | 0 |
| godot-b4 | luna | dense | 73 | 219 | 87.7 | 100.0 | 84.9 | n/a | 605 | 228 | 0.0382 | 0 |
| godot-b4 | luna | graph | 73 | 219 | 100.0 | 100.0 | 84.0 | 100.0 | 560 | 167 | 0.0306 | 0 |
| godot-b4 | luna | graph[infer] | 73 | 219 | 72.1 | 100.0 | 63.0 | 64.4 | 546 | 238 | 0.0380 | 0 |
| godot-b4 | gemini31fl | none | 73 | 219 | 90.0 | 100.0 | 65.3 | n/a | 457 | 133 | 0.0686 | 0 |
| godot-b4 | gemini31fl | fulldoc | 73 | 219 | 95.0 | 100.0 | 84.9 | n/a | 4,722 | 113 | 0.2957 | 0 |
| godot-b4 | gemini31fl | section | 73 | 219 | 92.2 | 100.0 | 72.6 | n/a | 609 | 129 | 0.0756 | 0 |
| godot-b4 | gemini31fl | chunk | 73 | 219 | 88.1 | 100.0 | 71.7 | n/a | 898 | 134 | 0.0933 | 0 |
| godot-b4 | gemini31fl | bm25 | 73 | 219 | 86.3 | 100.0 | 70.3 | n/a | 1,019 | 133 | 0.0996 | 0 |
| godot-b4 | gemini31fl | dense | 73 | 219 | 92.2 | 100.0 | 78.1 | n/a | 682 | 126 | 0.0788 | 0 |
| godot-b4 | gemini31fl | graph | 73 | 219 | 99.1 | 100.0 | 76.7 | 100.0 | 618 | 134 | 0.0779 | 0 |
| godot-b4 | gemini31fl | graph[infer] | 73 | 219 | 74.0 | 100.0 | 58.9 | 64.4 | 603 | 138 | 0.0784 | 0 |
| godot-b4 | qwen35_9b_or_s2 | none | 73 | 219 | 23.7 | 99.1 | 19.6 | n/a | 436 | 212 | 0.0165 | 0 |
| godot-b4 | qwen35_9b_or_s2 | fulldoc | 73 | 219 | 71.2 | 97.3 | 59.4 | n/a | 4,461 | 367 | 0.1097 | 5 |
| godot-b4 | qwen35_9b_or_s2 | section | 73 | 219 | 69.9 | 97.7 | 46.1 | n/a | 582 | 334 | 0.0237 | 4 |
| godot-b4 | qwen35_9b_or_s2 | chunk | 73 | 219 | 19.6 | 97.3 | 16.9 | n/a | 843 | 416 | 0.0321 | 5 |
| godot-b4 | qwen35_9b_or_s2 | bm25 | 73 | 219 | 15.5 | 94.5 | 12.8 | n/a | 954 | 421 | 0.0347 | 6 |
| godot-b4 | qwen35_9b_or_s2 | dense | 73 | 219 | 33.3 | 97.7 | 32.0 | n/a | 645 | 194 | 0.0205 | 0 |
| godot-b4 | qwen35_9b_or_s2 | graph | 73 | 219 | 98.6 | 100.0 | 74.4 | 100.0 | 593 | 169 | 0.0185 | 0 |
| godot-b4 | qwen35_9b_or_s2 | graph[infer] | 73 | 219 | 64.4 | 99.1 | 49.3 | 64.4 | 579 | 224 | 0.0200 | 1 |
| godot-b4 | gemma4_s3 | none | 73 | 219 | 60.7 | 96.3 | 51.6 | n/a | 470 | 479 | 0.0418 | 7 |
| godot-b4 | gemma4_s3 | fulldoc | 73 | 219 | 85.4 | 100.0 | 77.2 | n/a | 4,735 | 130 | 0.1123 | 0 |
| godot-b4 | gemma4_s3 | section | 73 | 219 | 82.2 | 98.6 | 67.1 | n/a | 622 | 312 | 0.0341 | 3 |
| godot-b4 | gemma4_s3 | chunk | 73 | 219 | 57.5 | 97.3 | 54.8 | n/a | 911 | 306 | 0.0401 | 3 |
| godot-b4 | gemma4_s3 | bm25 | 73 | 219 | 63.0 | 94.5 | 61.2 | n/a | 1,032 | 419 | 0.0501 | 6 |
| godot-b4 | gemma4_s3 | dense | 73 | 219 | 71.7 | 96.8 | 70.3 | n/a | 695 | 233 | 0.0305 | 1 |
| godot-b4 | gemma4_s3 | graph | 73 | 219 | 100.0 | 100.0 | 87.7 | 100.0 | 631 | 127 | 0.0222 | 0 |
| godot-b4 | gemma4_s3 | graph[infer] | 73 | 219 | 75.3 | 99.5 | 68.0 | 64.4 | 616 | 214 | 0.0275 | 1 |
| godot-b4 | deepseek41f_s3 | none | 73 | 219 | 69.9 | 99.5 | 63.5 | n/a | 425 | 143 | 0.0655 | 0 |
| godot-b4 | deepseek41f_s3 | fulldoc | 73 | 219 | 93.6 | 100.0 | 88.1 | n/a | 4,421 | 124 | 0.3231 | 0 |
| godot-b4 | deepseek41f_s3 | section | 73 | 219 | 92.2 | 100.0 | 81.7 | n/a | 579 | 131 | 0.0723 | 0 |
| godot-b4 | deepseek41f_s3 | chunk | 73 | 219 | 57.5 | 100.0 | 54.8 | n/a | 829 | 141 | 0.0916 | 0 |
| godot-b4 | deepseek41f_s3 | bm25 | 73 | 219 | 58.0 | 100.0 | 53.9 | n/a | 939 | 140 | 0.0986 | 0 |
| godot-b4 | deepseek41f_s3 | dense | 73 | 219 | 71.7 | 100.0 | 69.9 | n/a | 635 | 135 | 0.0771 | 0 |
| godot-b4 | deepseek41f_s3 | graph | 73 | 219 | 100.0 | 100.0 | 90.9 | 100.0 | 591 | 142 | 0.0761 | 0 |
| godot-b4 | deepseek41f_s3 | graph[infer] | 73 | 219 | 66.2 | 100.0 | 62.6 | 64.4 | 577 | 152 | 0.0778 | 0 |
| dotnet-b5 | luna | none | 53 | 159 | 93.7 | 100.0 | n/a | n/a | 429 | 280 | 0.0291 | 0 |
| dotnet-b5 | luna | fulldoc | 53 | 159 | 100.0 | 100.0 | n/a | n/a | 2,162 | 172 | 0.0481 | 0 |
| dotnet-b5 | luna | section | 53 | 159 | 100.0 | 100.0 | n/a | n/a | 698 | 155 | 0.0234 | 0 |
| dotnet-b5 | luna | chunk | 53 | 159 | 96.9 | 100.0 | n/a | n/a | 731 | 221 | 0.0292 | 0 |
| dotnet-b5 | luna | bm25 | 53 | 159 | 96.2 | 100.0 | n/a | n/a | 782 | 227 | 0.0305 | 0 |
| dotnet-b5 | luna | dense | 53 | 159 | 95.6 | 100.0 | n/a | n/a | 616 | 216 | 0.0270 | 0 |
| dotnet-b5 | luna | graph | 53 | 159 | 100.0 | 100.0 | n/a | 100.0 | 475 | 149 | 0.0194 | 0 |
| dotnet-b5 | luna | graph[infer] | 53 | 159 | 100.0 | 100.0 | n/a | 96.2 | 475 | 151 | 0.0196 | 0 |
| dotnet-b5 | gemini31fl | none | 53 | 159 | 80.5 | 100.0 | n/a | n/a | 464 | 124 | 0.0479 | 0 |
| dotnet-b5 | gemini31fl | fulldoc | 53 | 159 | 99.4 | 100.0 | n/a | n/a | 2,353 | 106 | 0.1188 | 0 |
| dotnet-b5 | gemini31fl | section | 53 | 159 | 100.0 | 100.0 | n/a | n/a | 746 | 108 | 0.0554 | 0 |
| dotnet-b5 | gemini31fl | chunk | 53 | 159 | 91.2 | 100.0 | n/a | n/a | 806 | 116 | 0.0597 | 0 |
| dotnet-b5 | gemini31fl | bm25 | 53 | 159 | 93.1 | 100.0 | n/a | n/a | 868 | 112 | 0.0612 | 0 |
| dotnet-b5 | gemini31fl | dense | 53 | 159 | 96.9 | 100.0 | n/a | n/a | 663 | 110 | 0.0525 | 0 |
| dotnet-b5 | gemini31fl | graph | 53 | 159 | 100.0 | 100.0 | n/a | 100.0 | 512 | 123 | 0.0497 | 0 |
| dotnet-b5 | gemini31fl | graph[infer] | 53 | 159 | 100.0 | 100.0 | n/a | 96.2 | 512 | 123 | 0.0498 | 0 |
| dotnet-b5 | qwen35_9b_or_s2 | none | 53 | 159 | 31.4 | 89.3 | n/a | n/a | 462 | 453 | 0.0181 | 4 |
| dotnet-b5 | qwen35_9b_or_s2 | fulldoc | 53 | 159 | 92.5 | 98.1 | n/a | n/a | 2,278 | 180 | 0.0405 | 0 |
| dotnet-b5 | qwen35_9b_or_s2 | section | 53 | 159 | 89.9 | 93.7 | n/a | n/a | 732 | 146 | 0.0151 | 0 |
| dotnet-b5 | qwen35_9b_or_s2 | chunk | 53 | 159 | 67.3 | 91.8 | n/a | n/a | 785 | 623 | 0.0273 | 8 |
| dotnet-b5 | qwen35_9b_or_s2 | bm25 | 53 | 159 | 67.9 | 93.7 | n/a | n/a | 842 | 373 | 0.0223 | 3 |
| dotnet-b5 | qwen35_9b_or_s2 | dense | 53 | 159 | 70.4 | 90.6 | n/a | n/a | 652 | 381 | 0.0195 | 4 |
| dotnet-b5 | qwen35_9b_or_s2 | graph | 53 | 159 | 97.5 | 100.0 | n/a | 100.0 | 508 | 149 | 0.0116 | 0 |
| dotnet-b5 | qwen35_9b_or_s2 | graph[infer] | 53 | 159 | 97.5 | 99.4 | n/a | 96.2 | 508 | 153 | 0.0117 | 0 |
| dotnet-b5 | gemma4_s3 | none | 53 | 159 | 73.0 | 99.4 | n/a | n/a | 477 | 144 | 0.0145 | 0 |
| dotnet-b5 | gemma4_s3 | fulldoc | 53 | 159 | 100.0 | 100.0 | n/a | n/a | 2,366 | 105 | 0.0426 | 0 |
| dotnet-b5 | gemma4_s3 | section | 53 | 159 | 100.0 | 100.0 | n/a | n/a | 759 | 101 | 0.0169 | 0 |
| dotnet-b5 | gemma4_s3 | chunk | 53 | 159 | 95.0 | 97.5 | n/a | n/a | 819 | 138 | 0.0196 | 0 |
| dotnet-b5 | gemma4_s3 | bm25 | 53 | 159 | 93.1 | 100.0 | n/a | n/a | 881 | 113 | 0.0194 | 0 |
| dotnet-b5 | gemma4_s3 | dense | 53 | 159 | 91.8 | 99.4 | n/a | n/a | 676 | 123 | 0.0166 | 0 |
| dotnet-b5 | gemma4_s3 | graph | 53 | 159 | 100.0 | 100.0 | n/a | 100.0 | 525 | 122 | 0.0142 | 0 |
| dotnet-b5 | gemma4_s3 | graph[infer] | 53 | 159 | 100.0 | 100.0 | n/a | 96.2 | 525 | 121 | 0.0141 | 0 |
| dotnet-b5 | deepseek41f_s3 | none | 53 | 159 | 68.6 | 100.0 | n/a | n/a | 442 | 167 | 0.0530 | 0 |
| dotnet-b5 | deepseek41f_s3 | fulldoc | 53 | 159 | 100.0 | 100.0 | n/a | n/a | 2,200 | 113 | 0.1266 | 0 |
| dotnet-b5 | deepseek41f_s3 | section | 53 | 159 | 100.0 | 100.0 | n/a | n/a | 721 | 114 | 0.0561 | 0 |
| dotnet-b5 | deepseek41f_s3 | chunk | 53 | 159 | 94.3 | 100.0 | n/a | n/a | 745 | 126 | 0.0595 | 0 |
| dotnet-b5 | deepseek41f_s3 | bm25 | 53 | 159 | 90.6 | 100.0 | n/a | n/a | 793 | 126 | 0.0619 | 0 |
| dotnet-b5 | deepseek41f_s3 | dense | 53 | 159 | 94.3 | 100.0 | n/a | n/a | 635 | 125 | 0.0541 | 0 |
| dotnet-b5 | deepseek41f_s3 | graph | 53 | 159 | 100.0 | 100.0 | n/a | 100.0 | 489 | 129 | 0.0480 | 0 |
| dotnet-b5 | deepseek41f_s3 | graph[infer] | 53 | 159 | 100.0 | 100.0 | n/a | 96.2 | 489 | 128 | 0.0478 | 0 |
| mozilla-b5 | luna | none | 50 | 150 | 66.0 | 100.0 | n/a | n/a | 365 | 434 | 0.0380 | 0 |
| mozilla-b5 | luna | fulldoc | 50 | 150 | 100.0 | 100.0 | n/a | n/a | 9,622 | 169 | 0.1570 | 0 |
| mozilla-b5 | luna | section | 50 | 150 | 100.0 | 100.0 | n/a | n/a | 1,027 | 169 | 0.0281 | 0 |
| mozilla-b5 | luna | chunk | 50 | 150 | 82.7 | 100.0 | n/a | n/a | 600 | 339 | 0.0344 | 0 |
| mozilla-b5 | luna | bm25 | 50 | 150 | 89.3 | 100.0 | n/a | n/a | 671 | 312 | 0.0335 | 0 |
| mozilla-b5 | luna | dense | 50 | 150 | 69.3 | 100.0 | n/a | n/a | 511 | 543 | 0.0484 | 0 |
| mozilla-b5 | luna | graph | 50 | 150 | 100.0 | 100.0 | n/a | 100.0 | 387 | 140 | 0.0163 | 0 |
| mozilla-b5 | luna | graph[infer] | 50 | 150 | 89.3 | 100.0 | n/a | 86.0 | 385 | 169 | 0.0184 | 0 |
| mozilla-b5 | gemini31fl | none | 50 | 150 | 53.3 | 100.0 | n/a | n/a | 396 | 150 | 0.0486 | 0 |
| mozilla-b5 | gemini31fl | fulldoc | 50 | 150 | 98.7 | 100.0 | n/a | n/a | 10,618 | 111 | 0.4230 | 0 |
| mozilla-b5 | gemini31fl | section | 50 | 150 | 99.3 | 100.0 | n/a | n/a | 1,100 | 122 | 0.0687 | 0 |
| mozilla-b5 | gemini31fl | chunk | 50 | 150 | 90.7 | 100.0 | n/a | n/a | 662 | 132 | 0.0545 | 0 |
| mozilla-b5 | gemini31fl | bm25 | 50 | 150 | 88.0 | 100.0 | n/a | n/a | 742 | 136 | 0.0585 | 0 |
| mozilla-b5 | gemini31fl | dense | 50 | 150 | 83.3 | 100.0 | n/a | n/a | 555 | 137 | 0.0516 | 0 |
| mozilla-b5 | gemini31fl | graph | 50 | 150 | 100.0 | 100.0 | n/a | 100.0 | 420 | 116 | 0.0418 | 0 |
| mozilla-b5 | gemini31fl | graph[infer] | 50 | 150 | 90.0 | 100.0 | n/a | 86.0 | 417 | 120 | 0.0426 | 0 |
| mozilla-b5 | qwen35_9b_or_s2 | none | 50 | 150 | 21.3 | 96.0 | n/a | n/a | 393 | 457 | 0.0162 | 4 |
| mozilla-b5 | qwen35_9b_or_s2 | fulldoc | 50 | 150 | 90.7 | 96.7 | n/a | n/a | 10,143 | 277 | 0.1584 | 2 |
| mozilla-b5 | qwen35_9b_or_s2 | section | 50 | 150 | 62.7 | 96.0 | n/a | n/a | 1,079 | 258 | 0.0220 | 1 |
| mozilla-b5 | qwen35_9b_or_s2 | chunk | 50 | 150 | 55.3 | 93.3 | n/a | n/a | 645 | 618 | 0.0236 | 6 |
| mozilla-b5 | qwen35_9b_or_s2 | bm25 | 50 | 150 | 54.0 | 89.3 | n/a | n/a | 719 | 520 | 0.0225 | 4 |
| mozilla-b5 | qwen35_9b_or_s2 | dense | 50 | 150 | 39.3 | 93.3 | n/a | n/a | 547 | 697 | 0.0239 | 7 |
| mozilla-b5 | qwen35_9b_or_s2 | graph | 50 | 150 | 99.3 | 100.0 | n/a | 100.0 | 416 | 131 | 0.0092 | 0 |
| mozilla-b5 | qwen35_9b_or_s2 | graph[infer] | 50 | 150 | 86.7 | 98.7 | n/a | 86.0 | 414 | 248 | 0.0118 | 2 |
| mozilla-b5 | gemma4_s3 | none | 50 | 150 | 39.3 | 94.7 | n/a | n/a | 409 | 213 | 0.0157 | 0 |
| mozilla-b5 | gemma4_s3 | fulldoc | 50 | 150 | 98.0 | 99.3 | n/a | n/a | 10,631 | 274 | 0.1718 | 3 |
| mozilla-b5 | gemma4_s3 | section | 50 | 150 | 98.7 | 99.3 | n/a | n/a | 1,113 | 242 | 0.0276 | 2 |
| mozilla-b5 | gemma4_s3 | chunk | 50 | 150 | 85.3 | 98.7 | n/a | n/a | 675 | 349 | 0.0258 | 3 |
| mozilla-b5 | gemma4_s3 | bm25 | 50 | 150 | 86.0 | 97.3 | n/a | n/a | 755 | 190 | 0.0199 | 0 |
| mozilla-b5 | gemma4_s3 | dense | 50 | 150 | 67.3 | 96.0 | n/a | n/a | 568 | 486 | 0.0304 | 4 |
| mozilla-b5 | gemma4_s3 | graph | 50 | 150 | 100.0 | 100.0 | n/a | 100.0 | 433 | 111 | 0.0115 | 0 |
| mozilla-b5 | gemma4_s3 | graph[infer] | 50 | 150 | 89.3 | 100.0 | n/a | 86.0 | 430 | 120 | 0.0119 | 0 |
| mozilla-b5 | deepseek41f_s3 | none | 50 | 150 | 70.0 | 99.3 | n/a | n/a | 380 | 173 | 0.0482 | 0 |
| mozilla-b5 | deepseek41f_s3 | fulldoc | 50 | 150 | 98.7 | 100.0 | n/a | n/a | 10,054 | 117 | 0.4734 | 0 |
| mozilla-b5 | deepseek41f_s3 | section | 50 | 150 | 98.7 | 100.0 | n/a | n/a | 1,062 | 122 | 0.0697 | 0 |
| mozilla-b5 | deepseek41f_s3 | chunk | 50 | 150 | 73.3 | 98.7 | n/a | n/a | 629 | 140 | 0.0534 | 0 |
| mozilla-b5 | deepseek41f_s3 | bm25 | 50 | 150 | 73.3 | 100.0 | n/a | n/a | 703 | 142 | 0.0572 | 0 |
| mozilla-b5 | deepseek41f_s3 | dense | 50 | 150 | 56.7 | 100.0 | n/a | n/a | 535 | 154 | 0.0518 | 0 |
| mozilla-b5 | deepseek41f_s3 | graph | 50 | 150 | 98.7 | 99.3 | n/a | 100.0 | 405 | 118 | 0.0394 | 0 |
| mozilla-b5 | deepseek41f_s3 | graph[infer] | 50 | 150 | 89.3 | 100.0 | n/a | 86.0 | 403 | 123 | 0.0402 | 0 |
| django-b5 | luna | none | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 391 | 209 | 0.0219 | 0 |
| django-b5 | luna | fulldoc | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 3,799 | 180 | 0.0719 | 0 |
| django-b5 | luna | section | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 1,112 | 189 | 0.0315 | 0 |
| django-b5 | luna | chunk | 51 | 153 | 98.7 | 100.0 | n/a | n/a | 598 | 216 | 0.0257 | 0 |
| django-b5 | luna | bm25 | 51 | 153 | 99.3 | 100.0 | n/a | n/a | 627 | 204 | 0.0252 | 0 |
| django-b5 | luna | dense | 51 | 153 | 97.4 | 100.0 | n/a | n/a | 604 | 249 | 0.0283 | 0 |
| django-b5 | luna | graph | 51 | 153 | 100.0 | 100.0 | n/a | 100.0 | 407 | 150 | 0.0177 | 0 |
| django-b5 | luna | graph[infer] | 51 | 153 | 100.0 | 100.0 | n/a | 94.1 | 407 | 147 | 0.0175 | 0 |
| django-b5 | gemini31fl | none | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 439 | 122 | 0.0448 | 0 |
| django-b5 | gemini31fl | fulldoc | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 4,217 | 118 | 0.1883 | 0 |
| django-b5 | gemini31fl | section | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 1,230 | 119 | 0.0744 | 0 |
| django-b5 | gemini31fl | chunk | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 665 | 121 | 0.0533 | 0 |
| django-b5 | gemini31fl | bm25 | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 699 | 121 | 0.0546 | 0 |
| django-b5 | gemini31fl | dense | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 668 | 123 | 0.0537 | 0 |
| django-b5 | gemini31fl | graph | 51 | 153 | 100.0 | 100.0 | n/a | 100.0 | 455 | 118 | 0.0444 | 0 |
| django-b5 | gemini31fl | graph[infer] | 51 | 153 | 99.3 | 100.0 | n/a | 94.1 | 455 | 116 | 0.0441 | 0 |
| django-b5 | qwen35_9b_or_s2 | none | 51 | 153 | 82.4 | 96.1 | n/a | n/a | 423 | 192 | 0.0109 | 0 |
| django-b5 | qwen35_9b_or_s2 | fulldoc | 51 | 153 | 88.2 | 95.4 | n/a | n/a | 4,028 | 292 | 0.0683 | 2 |
| django-b5 | qwen35_9b_or_s2 | section | 51 | 153 | 87.6 | 95.4 | n/a | n/a | 1,186 | 152 | 0.0216 | 0 |
| django-b5 | qwen35_9b_or_s2 | chunk | 51 | 153 | 69.3 | 98.0 | n/a | n/a | 624 | 308 | 0.0166 | 2 |
| django-b5 | qwen35_9b_or_s2 | bm25 | 51 | 153 | 76.5 | 97.4 | n/a | n/a | 656 | 249 | 0.0157 | 1 |
| django-b5 | qwen35_9b_or_s2 | dense | 51 | 153 | 79.1 | 98.7 | n/a | n/a | 625 | 190 | 0.0139 | 0 |
| django-b5 | qwen35_9b_or_s2 | graph | 51 | 153 | 95.4 | 98.0 | n/a | 100.0 | 438 | 127 | 0.0096 | 0 |
| django-b5 | qwen35_9b_or_s2 | graph[infer] | 51 | 153 | 96.7 | 98.7 | n/a | 94.1 | 438 | 126 | 0.0096 | 0 |
| django-b5 | gemma4_s3 | none | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 452 | 120 | 0.0124 | 0 |
| django-b5 | gemma4_s3 | fulldoc | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 4,239 | 124 | 0.0705 | 0 |
| django-b5 | gemma4_s3 | section | 51 | 153 | 100.0 | 100.0 | n/a | n/a | 1,243 | 117 | 0.0244 | 0 |
| django-b5 | gemma4_s3 | chunk | 51 | 153 | 96.7 | 99.3 | n/a | n/a | 678 | 155 | 0.0175 | 0 |
| django-b5 | gemma4_s3 | bm25 | 51 | 153 | 96.1 | 99.3 | n/a | n/a | 712 | 134 | 0.0171 | 0 |
| django-b5 | gemma4_s3 | dense | 51 | 153 | 96.1 | 98.7 | n/a | n/a | 681 | 138 | 0.0168 | 0 |
| django-b5 | gemma4_s3 | graph | 51 | 153 | 100.0 | 100.0 | n/a | 100.0 | 468 | 116 | 0.0125 | 0 |
| django-b5 | gemma4_s3 | graph[infer] | 51 | 153 | 100.0 | 100.0 | n/a | 94.1 | 468 | 115 | 0.0125 | 0 |
| django-b5 | deepseek41f_s3 | none | 51 | 153 | 98.7 | 100.0 | n/a | n/a | 406 | 127 | 0.0420 | 0 |
| django-b5 | deepseek41f_s3 | fulldoc | 51 | 153 | 99.3 | 100.0 | n/a | n/a | 3,900 | 130 | 0.2028 | 0 |
| django-b5 | deepseek41f_s3 | section | 51 | 153 | 98.7 | 100.0 | n/a | n/a | 1,161 | 114 | 0.0742 | 0 |
| django-b5 | deepseek41f_s3 | chunk | 51 | 153 | 94.1 | 100.0 | n/a | n/a | 619 | 120 | 0.0505 | 0 |
| django-b5 | deepseek41f_s3 | bm25 | 51 | 153 | 96.1 | 100.0 | n/a | n/a | 650 | 122 | 0.0523 | 0 |
| django-b5 | deepseek41f_s3 | dense | 51 | 153 | 95.4 | 100.0 | n/a | n/a | 626 | 126 | 0.0519 | 0 |
| django-b5 | deepseek41f_s3 | graph | 51 | 153 | 100.0 | 100.0 | n/a | 100.0 | 424 | 117 | 0.0409 | 0 |
| django-b5 | deepseek41f_s3 | graph[infer] | 51 | 153 | 100.0 | 100.0 | n/a | 94.1 | 424 | 116 | 0.0408 | 0 |
| odoo-b5 | luna | none | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 416 | 210 | 0.0061 | 0 |
| odoo-b5 | luna | fulldoc | 14 | 42 | 83.3 | 100.0 | n/a | n/a | 11,842 | 293 | 0.0559 | 0 |
| odoo-b5 | luna | section | 14 | 42 | 92.9 | 100.0 | n/a | n/a | 2,041 | 267 | 0.0142 | 0 |
| odoo-b5 | luna | chunk | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 701 | 200 | 0.0071 | 0 |
| odoo-b5 | luna | bm25 | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 788 | 188 | 0.0073 | 0 |
| odoo-b5 | luna | dense | 14 | 42 | 92.9 | 100.0 | n/a | n/a | 544 | 249 | 0.0075 | 0 |
| odoo-b5 | luna | graph | 14 | 42 | 100.0 | 100.0 | n/a | 100.0 | 450 | 153 | 0.0051 | 0 |
| odoo-b5 | luna | graph[infer] | 14 | 42 | 100.0 | 100.0 | n/a | 100.0 | 450 | 146 | 0.0050 | 0 |
| odoo-b5 | gemini31fl | none | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 461 | 119 | 0.0123 | 0 |
| odoo-b5 | gemini31fl | fulldoc | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 13,298 | 116 | 0.1469 | 0 |
| odoo-b5 | gemini31fl | section | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 2,279 | 117 | 0.0313 | 0 |
| odoo-b5 | gemini31fl | chunk | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 794 | 121 | 0.0160 | 0 |
| odoo-b5 | gemini31fl | bm25 | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 901 | 118 | 0.0169 | 0 |
| odoo-b5 | gemini31fl | dense | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 599 | 125 | 0.0141 | 0 |
| odoo-b5 | gemini31fl | graph | 14 | 42 | 100.0 | 100.0 | n/a | 100.0 | 496 | 112 | 0.0123 | 0 |
| odoo-b5 | gemini31fl | graph[infer] | 14 | 42 | 100.0 | 100.0 | n/a | 100.0 | 496 | 113 | 0.0124 | 0 |
| odoo-b5 | qwen35_9b_or_s2 | none | 14 | 42 | 95.2 | 95.2 | n/a | n/a | 443 | 170 | 0.0029 | 0 |
| odoo-b5 | qwen35_9b_or_s2 | fulldoc | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 12,386 | 148 | 0.0530 | 0 |
| odoo-b5 | qwen35_9b_or_s2 | section | 14 | 42 | 85.7 | 100.0 | n/a | n/a | 2,147 | 163 | 0.0100 | 0 |
| odoo-b5 | qwen35_9b_or_s2 | chunk | 14 | 42 | 85.7 | 92.9 | n/a | n/a | 743 | 249 | 0.0047 | 0 |
| odoo-b5 | qwen35_9b_or_s2 | bm25 | 14 | 42 | 85.7 | 95.2 | n/a | n/a | 838 | 350 | 0.0057 | 1 |
| odoo-b5 | qwen35_9b_or_s2 | dense | 14 | 42 | 95.2 | 97.6 | n/a | n/a | 574 | 222 | 0.0038 | 0 |
| odoo-b5 | qwen35_9b_or_s2 | graph | 14 | 42 | 100.0 | 100.0 | n/a | 100.0 | 477 | 120 | 0.0028 | 0 |
| odoo-b5 | qwen35_9b_or_s2 | graph[infer] | 14 | 42 | 100.0 | 100.0 | n/a | 100.0 | 477 | 121 | 0.0028 | 0 |
| odoo-b5 | gemma4_s3 | none | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 474 | 117 | 0.0035 | 0 |
| odoo-b5 | gemma4_s3 | fulldoc | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 13,327 | 115 | 0.0574 | 0 |
| odoo-b5 | gemma4_s3 | section | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 2,292 | 127 | 0.0112 | 0 |
| odoo-b5 | gemma4_s3 | chunk | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 807 | 130 | 0.0050 | 0 |
| odoo-b5 | gemma4_s3 | bm25 | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 914 | 125 | 0.0054 | 0 |
| odoo-b5 | gemma4_s3 | dense | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 612 | 133 | 0.0042 | 0 |
| odoo-b5 | gemma4_s3 | graph | 14 | 42 | 100.0 | 100.0 | n/a | 100.0 | 509 | 114 | 0.0036 | 0 |
| odoo-b5 | gemma4_s3 | graph[infer] | 14 | 42 | 100.0 | 100.0 | n/a | 100.0 | 509 | 114 | 0.0036 | 0 |
| odoo-b5 | deepseek41f_s3 | none | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 435 | 122 | 0.0116 | 0 |
| odoo-b5 | deepseek41f_s3 | fulldoc | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 12,334 | 132 | 0.1620 | 0 |
| odoo-b5 | deepseek41f_s3 | section | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 2,149 | 118 | 0.0330 | 0 |
| odoo-b5 | deepseek41f_s3 | chunk | 14 | 42 | 97.6 | 100.0 | n/a | n/a | 737 | 115 | 0.0151 | 0 |
| odoo-b5 | deepseek41f_s3 | bm25 | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 829 | 116 | 0.0163 | 0 |
| odoo-b5 | deepseek41f_s3 | dense | 14 | 42 | 100.0 | 100.0 | n/a | n/a | 570 | 121 | 0.0133 | 0 |
| odoo-b5 | deepseek41f_s3 | graph | 14 | 42 | 100.0 | 100.0 | n/a | 100.0 | 471 | 112 | 0.0116 | 0 |
| odoo-b5 | deepseek41f_s3 | graph[infer] | 14 | 42 | 100.0 | 100.0 | n/a | 100.0 | 471 | 111 | 0.0115 | 0 |
| godot-b6 | luna | none | 64 | 192 | 50.0 | 100.0 | n/a | n/a | 379 | 1,000 | 0.1033 | 0 |
| godot-b6 | luna | fulldoc | 64 | 192 | 96.9 | 100.0 | n/a | n/a | 4,207 | 432 | 0.1223 | 0 |
| godot-b6 | luna | section | 64 | 192 | 99.5 | 100.0 | n/a | n/a | 1,146 | 415 | 0.0619 | 0 |
| godot-b6 | luna | chunk | 64 | 192 | 74.5 | 100.0 | n/a | n/a | 936 | 629 | 0.0783 | 0 |
| godot-b6 | luna | bm25 | 64 | 192 | 74.0 | 100.0 | n/a | n/a | 971 | 615 | 0.0777 | 0 |
| godot-b6 | luna | dense | 64 | 192 | 87.5 | 100.0 | n/a | n/a | 916 | 465 | 0.0622 | 0 |
| godot-b6 | luna | graph | 64 | 192 | 100.0 | 100.0 | n/a | 100.0 | 385 | 320 | 0.0381 | 0 |
| godot-b6 | gemini31fl | none | 64 | 192 | 42.7 | 100.0 | n/a | n/a | 441 | 298 | 0.1069 | 0 |
| godot-b6 | gemini31fl | fulldoc | 64 | 192 | 97.9 | 100.0 | n/a | n/a | 4,706 | 297 | 0.3114 | 0 |
| godot-b6 | gemini31fl | section | 64 | 192 | 100.0 | 100.0 | n/a | n/a | 1,323 | 303 | 0.1509 | 0 |
| godot-b6 | gemini31fl | chunk | 64 | 192 | 93.2 | 100.0 | n/a | n/a | 1,099 | 299 | 0.1389 | 0 |
| godot-b6 | gemini31fl | bm25 | 64 | 192 | 97.9 | 100.0 | n/a | n/a | 1,135 | 298 | 0.1404 | 0 |
| godot-b6 | gemini31fl | dense | 64 | 192 | 100.0 | 100.0 | n/a | n/a | 1,065 | 298 | 0.1370 | 0 |
| godot-b6 | gemini31fl | graph | 64 | 192 | 99.5 | 100.0 | n/a | 100.0 | 449 | 283 | 0.1031 | 0 |
| godot-b6 | qwen35_9b_or_s2 | none | 64 | 192 | 62.5 | 96.9 | n/a | n/a | 409 | 673 | 0.0272 | 8 |
| godot-b6 | qwen35_9b_or_s2 | fulldoc | 64 | 192 | 91.7 | 99.5 | n/a | n/a | 4,434 | 436 | 0.0977 | 2 |
| godot-b6 | qwen35_9b_or_s2 | section | 64 | 192 | 95.3 | 100.0 | n/a | n/a | 1,216 | 325 | 0.0327 | 0 |
| godot-b6 | qwen35_9b_or_s2 | chunk | 64 | 192 | 79.2 | 99.0 | n/a | n/a | 1,000 | 593 | 0.0363 | 4 |
| godot-b6 | qwen35_9b_or_s2 | bm25 | 64 | 192 | 74.5 | 98.4 | n/a | n/a | 1,038 | 571 | 0.0364 | 3 |
| godot-b6 | qwen35_9b_or_s2 | dense | 64 | 192 | 85.4 | 98.4 | n/a | n/a | 980 | 440 | 0.0315 | 3 |
| godot-b6 | qwen35_9b_or_s2 | graph | 64 | 192 | 51.6 | 100.0 | n/a | 100.0 | 415 | 242 | 0.0149 | 0 |
| godot-b6 | gemma4_s3 | none | 64 | 192 | 33.9 | 91.7 | n/a | n/a | 454 | 1,377 | 0.0880 | 21 |
| godot-b6 | gemma4_s3 | fulldoc | 64 | 192 | 66.1 | 99.5 | n/a | n/a | 4,719 | 460 | 0.1171 | 2 |
| godot-b6 | gemma4_s3 | section | 64 | 192 | 88.5 | 100.0 | n/a | n/a | 1,336 | 338 | 0.0451 | 0 |
| godot-b6 | gemma4_s3 | chunk | 64 | 192 | 63.5 | 99.5 | n/a | n/a | 1,112 | 426 | 0.0459 | 2 |
| godot-b6 | gemma4_s3 | bm25 | 64 | 192 | 72.9 | 100.0 | n/a | n/a | 1,148 | 321 | 0.0405 | 0 |
| godot-b6 | gemma4_s3 | dense | 64 | 192 | 80.2 | 100.0 | n/a | n/a | 1,078 | 337 | 0.0401 | 0 |
| godot-b6 | gemma4_s3 | graph | 64 | 192 | 98.4 | 100.0 | n/a | 100.0 | 462 | 294 | 0.0258 | 0 |
| godot-b6 | deepseek41f_s3 | none | 64 | 192 | 37.0 | 100.0 | n/a | n/a | 405 | 386 | 0.1122 | 1 |
| godot-b6 | deepseek41f_s3 | fulldoc | 64 | 192 | 99.5 | 100.0 | n/a | n/a | 4,401 | 271 | 0.3159 | 0 |
| godot-b6 | deepseek41f_s3 | section | 64 | 192 | 95.8 | 100.0 | n/a | n/a | 1,214 | 274 | 0.1330 | 0 |
| godot-b6 | deepseek41f_s3 | chunk | 64 | 192 | 90.6 | 100.0 | n/a | n/a | 1,000 | 273 | 0.1204 | 0 |
| godot-b6 | deepseek41f_s3 | bm25 | 64 | 192 | 91.7 | 100.0 | n/a | n/a | 1,035 | 285 | 0.1252 | 0 |
| godot-b6 | deepseek41f_s3 | dense | 64 | 192 | 99.0 | 100.0 | n/a | n/a | 975 | 270 | 0.1183 | 0 |
| godot-b6 | deepseek41f_s3 | graph | 64 | 192 | 100.0 | 100.0 | n/a | 100.0 | 413 | 254 | 0.0823 | 0 |
| mozilla-b6 | luna | none | 70 | 210 | 86.7 | 100.0 | n/a | n/a | 354 | 583 | 0.0686 | 0 |
| mozilla-b6 | luna | fulldoc | 70 | 210 | 100.0 | 100.0 | n/a | n/a | 9,611 | 370 | 0.2407 | 0 |
| mozilla-b6 | luna | section | 70 | 210 | 100.0 | 100.0 | n/a | n/a | 602 | 292 | 0.0433 | 0 |
| mozilla-b6 | luna | chunk | 70 | 210 | 99.5 | 100.0 | n/a | n/a | 552 | 308 | 0.0439 | 0 |
| mozilla-b6 | luna | bm25 | 70 | 210 | 98.6 | 100.0 | n/a | n/a | 578 | 319 | 0.0457 | 0 |
| mozilla-b6 | luna | dense | 70 | 210 | 96.7 | 100.0 | n/a | n/a | 530 | 361 | 0.0490 | 0 |
| mozilla-b6 | luna | graph | 70 | 210 | 100.0 | 100.0 | n/a | 100.0 | 365 | 279 | 0.0369 | 0 |
| mozilla-b6 | gemini31fl | none | 70 | 210 | 73.3 | 100.0 | n/a | n/a | 392 | 250 | 0.0992 | 0 |
| mozilla-b6 | gemini31fl | fulldoc | 70 | 210 | 100.0 | 100.0 | n/a | n/a | 10,614 | 246 | 0.6348 | 0 |
| mozilla-b6 | gemini31fl | section | 70 | 210 | 100.0 | 100.0 | n/a | n/a | 678 | 255 | 0.1159 | 0 |
| mozilla-b6 | gemini31fl | chunk | 70 | 210 | 98.6 | 100.0 | n/a | n/a | 629 | 248 | 0.1113 | 0 |
| mozilla-b6 | gemini31fl | bm25 | 70 | 210 | 98.6 | 100.0 | n/a | n/a | 658 | 248 | 0.1126 | 0 |
| mozilla-b6 | gemini31fl | dense | 70 | 210 | 98.1 | 100.0 | n/a | n/a | 585 | 248 | 0.1088 | 0 |
| mozilla-b6 | gemini31fl | graph | 70 | 210 | 100.0 | 100.0 | n/a | 100.0 | 406 | 243 | 0.0977 | 0 |
| mozilla-b6 | qwen35_9b_or_s2 | none | 70 | 210 | 55.7 | 90.5 | n/a | n/a | 381 | 1,079 | 0.0420 | 20 |
| mozilla-b6 | qwen35_9b_or_s2 | fulldoc | 70 | 210 | 95.7 | 100.0 | n/a | n/a | 10,131 | 254 | 0.2208 | 0 |
| mozilla-b6 | qwen35_9b_or_s2 | section | 70 | 210 | 100.0 | 100.0 | n/a | n/a | 637 | 249 | 0.0212 | 0 |
| mozilla-b6 | qwen35_9b_or_s2 | chunk | 70 | 210 | 97.6 | 100.0 | n/a | n/a | 595 | 247 | 0.0203 | 0 |
| mozilla-b6 | qwen35_9b_or_s2 | bm25 | 70 | 210 | 97.6 | 100.0 | n/a | n/a | 621 | 248 | 0.0209 | 0 |
| mozilla-b6 | qwen35_9b_or_s2 | dense | 70 | 210 | 92.4 | 100.0 | n/a | n/a | 562 | 307 | 0.0215 | 1 |
| mozilla-b6 | qwen35_9b_or_s2 | graph | 70 | 210 | 100.0 | 100.0 | n/a | 100.0 | 389 | 243 | 0.0158 | 0 |
| mozilla-b6 | gemma4_s3 | none | 70 | 210 | 68.6 | 99.0 | n/a | n/a | 405 | 458 | 0.0374 | 3 |
| mozilla-b6 | gemma4_s3 | fulldoc | 70 | 210 | 99.5 | 100.0 | n/a | n/a | 10,627 | 245 | 0.2386 | 0 |
| mozilla-b6 | gemma4_s3 | section | 70 | 210 | 100.0 | 100.0 | n/a | n/a | 691 | 279 | 0.0321 | 0 |
| mozilla-b6 | gemma4_s3 | chunk | 70 | 210 | 98.6 | 100.0 | n/a | n/a | 642 | 255 | 0.0295 | 0 |
| mozilla-b6 | gemma4_s3 | bm25 | 70 | 210 | 98.6 | 100.0 | n/a | n/a | 671 | 254 | 0.0301 | 0 |
| mozilla-b6 | gemma4_s3 | dense | 70 | 210 | 95.7 | 100.0 | n/a | n/a | 598 | 264 | 0.0292 | 0 |
| mozilla-b6 | gemma4_s3 | graph | 70 | 210 | 100.0 | 100.0 | n/a | 100.0 | 419 | 258 | 0.0250 | 0 |
| mozilla-b6 | deepseek41f_s3 | none | 70 | 210 | 81.4 | 100.0 | n/a | n/a | 372 | 231 | 0.0816 | 0 |
| mozilla-b6 | deepseek41f_s3 | fulldoc | 70 | 210 | 99.5 | 100.0 | n/a | n/a | 10,046 | 234 | 0.6919 | 0 |
| mozilla-b6 | deepseek41f_s3 | section | 70 | 210 | 100.0 | 100.0 | n/a | n/a | 646 | 240 | 0.1011 | 0 |
| mozilla-b6 | deepseek41f_s3 | chunk | 70 | 210 | 98.6 | 99.5 | n/a | n/a | 593 | 229 | 0.0950 | 0 |
| mozilla-b6 | deepseek41f_s3 | bm25 | 70 | 210 | 96.7 | 100.0 | n/a | n/a | 620 | 234 | 0.0980 | 0 |
| mozilla-b6 | deepseek41f_s3 | dense | 70 | 210 | 99.0 | 100.0 | n/a | n/a | 557 | 238 | 0.0951 | 0 |
| mozilla-b6 | deepseek41f_s3 | graph | 70 | 210 | 100.0 | 100.0 | n/a | 100.0 | 388 | 225 | 0.0811 | 0 |
| odoo-b6 | luna | none | 53 | 159 | 82.4 | 99.4 | n/a | n/a | 492 | 615 | 0.0567 | 0 |
| odoo-b6 | luna | fulldoc | 53 | 159 | 99.4 | 100.0 | n/a | n/a | 11,918 | 437 | 0.2243 | 0 |
| odoo-b6 | luna | section | 53 | 159 | 100.0 | 100.0 | n/a | n/a | 1,358 | 424 | 0.0553 | 0 |
| odoo-b6 | luna | chunk | 53 | 159 | 84.3 | 100.0 | n/a | n/a | 821 | 486 | 0.0517 | 0 |
| odoo-b6 | luna | bm25 | 53 | 159 | 88.7 | 100.0 | n/a | n/a | 873 | 478 | 0.0518 | 0 |
| odoo-b6 | luna | dense | 53 | 159 | 93.1 | 100.0 | n/a | n/a | 704 | 436 | 0.0459 | 0 |
| odoo-b6 | luna | graph | 53 | 159 | 100.0 | 100.0 | n/a | 100.0 | 501 | 400 | 0.0398 | 0 |
| odoo-b6 | gemini31fl | none | 53 | 159 | 79.9 | 100.0 | n/a | n/a | 582 | 418 | 0.1229 | 0 |
| odoo-b6 | gemini31fl | fulldoc | 53 | 159 | 89.3 | 100.0 | n/a | n/a | 13,419 | 423 | 0.6344 | 0 |
| odoo-b6 | gemini31fl | section | 53 | 159 | 64.2 | 100.0 | n/a | n/a | 1,496 | 446 | 0.1658 | 0 |
| odoo-b6 | gemini31fl | chunk | 53 | 159 | 83.6 | 100.0 | n/a | n/a | 959 | 412 | 0.1364 | 0 |
| odoo-b6 | gemini31fl | bm25 | 53 | 159 | 88.1 | 100.0 | n/a | n/a | 1,021 | 413 | 0.1390 | 0 |
| odoo-b6 | gemini31fl | dense | 53 | 159 | 93.1 | 100.0 | n/a | n/a | 811 | 409 | 0.1299 | 0 |
| odoo-b6 | gemini31fl | graph | 53 | 159 | 78.6 | 100.0 | n/a | 100.0 | 593 | 409 | 0.1212 | 0 |
| odoo-b6 | qwen35_9b_or_s2 | none | 53 | 159 | 39.0 | 92.5 | n/a | n/a | 532 | 1,202 | 0.0371 | 14 |
| odoo-b6 | qwen35_9b_or_s2 | fulldoc | 53 | 159 | 93.1 | 100.0 | n/a | n/a | 12,475 | 377 | 0.2073 | 0 |
| odoo-b6 | qwen35_9b_or_s2 | section | 53 | 159 | 91.2 | 100.0 | n/a | n/a | 1,423 | 389 | 0.0319 | 0 |
| odoo-b6 | qwen35_9b_or_s2 | chunk | 53 | 159 | 69.2 | 100.0 | n/a | n/a | 879 | 546 | 0.0270 | 3 |
| odoo-b6 | qwen35_9b_or_s2 | bm25 | 53 | 159 | 74.2 | 97.5 | n/a | n/a | 934 | 601 | 0.0292 | 4 |
| odoo-b6 | qwen35_9b_or_s2 | dense | 53 | 159 | 86.2 | 100.0 | n/a | n/a | 753 | 438 | 0.0224 | 1 |
| odoo-b6 | qwen35_9b_or_s2 | graph | 53 | 159 | 52.8 | 100.0 | n/a | 100.0 | 540 | 386 | 0.0178 | 0 |
| odoo-b6 | gemma4_s3 | none | 53 | 159 | 69.8 | 100.0 | n/a | n/a | 595 | 640 | 0.0400 | 0 |
| odoo-b6 | gemma4_s3 | fulldoc | 53 | 159 | 47.2 | 100.0 | n/a | n/a | 13,448 | 472 | 0.2363 | 0 |
| odoo-b6 | gemma4_s3 | section | 53 | 159 | 61.0 | 100.0 | n/a | n/a | 1,509 | 455 | 0.0457 | 0 |
| odoo-b6 | gemma4_s3 | chunk | 53 | 159 | 78.6 | 99.4 | n/a | n/a | 972 | 718 | 0.0497 | 2 |
| odoo-b6 | gemma4_s3 | bm25 | 53 | 159 | 78.0 | 99.4 | n/a | n/a | 1,034 | 590 | 0.0446 | 2 |
| odoo-b6 | gemma4_s3 | dense | 53 | 159 | 85.5 | 100.0 | n/a | n/a | 824 | 575 | 0.0405 | 0 |
| odoo-b6 | gemma4_s3 | graph | 53 | 159 | 39.0 | 99.4 | n/a | 100.0 | 606 | 599 | 0.0382 | 1 |
| odoo-b6 | deepseek41f_s3 | none | 53 | 159 | 50.3 | 100.0 | n/a | n/a | 523 | 646 | 0.1482 | 1 |
| odoo-b6 | deepseek41f_s3 | fulldoc | 53 | 159 | 57.2 | 100.0 | n/a | n/a | 12,422 | 405 | 0.6699 | 0 |
| odoo-b6 | deepseek41f_s3 | section | 53 | 159 | 52.8 | 99.4 | n/a | n/a | 1,441 | 416 | 0.1481 | 0 |
| odoo-b6 | deepseek41f_s3 | chunk | 53 | 159 | 72.3 | 100.0 | n/a | n/a | 873 | 389 | 0.1159 | 0 |
| odoo-b6 | deepseek41f_s3 | bm25 | 53 | 159 | 80.5 | 100.0 | n/a | n/a | 928 | 384 | 0.1175 | 0 |
| odoo-b6 | deepseek41f_s3 | dense | 53 | 159 | 91.2 | 100.0 | n/a | n/a | 749 | 359 | 0.1042 | 0 |
| odoo-b6 | deepseek41f_s3 | graph | 53 | 159 | 99.4 | 100.0 | n/a | 100.0 | 533 | 363 | 0.0946 | 0 |
| django-b6 | luna | none | 64 | 192 | 23.4 | 100.0 | n/a | n/a | 367 | 1,110 | 0.1136 | 0 |
| django-b6 | luna | fulldoc | 64 | 192 | 88.5 | 100.0 | n/a | n/a | 3,775 | 594 | 0.1295 | 0 |
| django-b6 | luna | section | 64 | 192 | 89.1 | 99.5 | n/a | n/a | 1,412 | 665 | 0.0910 | 0 |
| django-b6 | luna | chunk | 64 | 192 | 74.0 | 99.5 | n/a | n/a | 586 | 785 | 0.0866 | 0 |
| django-b6 | luna | bm25 | 64 | 192 | 70.8 | 100.0 | n/a | n/a | 620 | 777 | 0.0865 | 0 |
| django-b6 | luna | dense | 64 | 192 | 86.5 | 99.0 | n/a | n/a | 618 | 648 | 0.0741 | 0 |
| django-b6 | luna | graph | 64 | 192 | 75.0 | 100.0 | n/a | 100.0 | 374 | 506 | 0.0558 | 0 |
| django-b6 | gemini31fl | none | 64 | 192 | 7.3 | 100.0 | n/a | n/a | 412 | 271 | 0.0979 | 0 |
| django-b6 | gemini31fl | fulldoc | 64 | 192 | 46.9 | 100.0 | n/a | n/a | 4,190 | 259 | 0.2758 | 0 |
| django-b6 | gemini31fl | section | 64 | 192 | 46.9 | 100.0 | n/a | n/a | 1,538 | 264 | 0.1497 | 0 |
| django-b6 | gemini31fl | chunk | 64 | 192 | 32.3 | 100.0 | n/a | n/a | 639 | 263 | 0.1065 | 0 |
| django-b6 | gemini31fl | bm25 | 64 | 192 | 40.6 | 100.0 | n/a | n/a | 676 | 264 | 0.1084 | 0 |
| django-b6 | gemini31fl | dense | 64 | 192 | 46.4 | 100.0 | n/a | n/a | 676 | 264 | 0.1086 | 0 |
| django-b6 | gemini31fl | graph | 64 | 192 | 64.1 | 100.0 | n/a | 100.0 | 420 | 256 | 0.0939 | 0 |
| django-b6 | qwen35_9b_or_s2 | none | 64 | 192 | 15.6 | 97.4 | n/a | n/a | 399 | 480 | 0.0215 | 5 |
| django-b6 | qwen35_9b_or_s2 | fulldoc | 64 | 192 | 59.4 | 100.0 | n/a | n/a | 4,004 | 250 | 0.0841 | 0 |
| django-b6 | qwen35_9b_or_s2 | section | 64 | 192 | 59.4 | 100.0 | n/a | n/a | 1,473 | 249 | 0.0354 | 0 |
| django-b6 | qwen35_9b_or_s2 | chunk | 64 | 192 | 63.0 | 97.4 | n/a | n/a | 597 | 589 | 0.0284 | 6 |
| django-b6 | qwen35_9b_or_s2 | bm25 | 64 | 192 | 62.5 | 97.4 | n/a | n/a | 630 | 563 | 0.0283 | 6 |
| django-b6 | qwen35_9b_or_s2 | dense | 64 | 192 | 78.1 | 98.4 | n/a | n/a | 633 | 441 | 0.0248 | 3 |
| django-b6 | qwen35_9b_or_s2 | graph | 64 | 192 | 65.6 | 100.0 | n/a | 100.0 | 405 | 251 | 0.0150 | 0 |
| django-b6 | gemma4_s3 | none | 64 | 192 | 22.4 | 98.4 | n/a | n/a | 425 | 641 | 0.0451 | 3 |
| django-b6 | gemma4_s3 | fulldoc | 64 | 192 | 46.9 | 100.0 | n/a | n/a | 4,212 | 372 | 0.1023 | 1 |
| django-b6 | gemma4_s3 | section | 64 | 192 | 49.0 | 100.0 | n/a | n/a | 1,551 | 285 | 0.0462 | 0 |
| django-b6 | gemma4_s3 | chunk | 64 | 192 | 25.0 | 100.0 | n/a | n/a | 652 | 284 | 0.0289 | 0 |
| django-b6 | gemma4_s3 | bm25 | 64 | 192 | 25.5 | 100.0 | n/a | n/a | 689 | 316 | 0.0314 | 0 |
| django-b6 | gemma4_s3 | dense | 64 | 192 | 39.6 | 100.0 | n/a | n/a | 689 | 281 | 0.0294 | 0 |
| django-b6 | gemma4_s3 | graph | 64 | 192 | 64.6 | 100.0 | n/a | 100.0 | 433 | 267 | 0.0237 | 0 |
| django-b6 | deepseek41f_s3 | none | 64 | 192 | 13.5 | 100.0 | n/a | n/a | 381 | 268 | 0.0836 | 0 |
| django-b6 | deepseek41f_s3 | fulldoc | 64 | 192 | 71.9 | 99.5 | n/a | n/a | 3,875 | 241 | 0.2787 | 0 |
| django-b6 | deepseek41f_s3 | section | 64 | 192 | 75.0 | 100.0 | n/a | n/a | 1,467 | 241 | 0.1401 | 0 |
| django-b6 | deepseek41f_s3 | chunk | 64 | 192 | 63.5 | 99.5 | n/a | n/a | 605 | 245 | 0.0914 | 0 |
| django-b6 | deepseek41f_s3 | bm25 | 64 | 192 | 63.0 | 100.0 | n/a | n/a | 639 | 247 | 0.0937 | 0 |
| django-b6 | deepseek41f_s3 | dense | 64 | 192 | 74.0 | 97.9 | n/a | n/a | 639 | 235 | 0.0910 | 0 |
| django-b6 | deepseek41f_s3 | graph | 64 | 192 | 65.1 | 100.0 | n/a | 100.0 | 392 | 231 | 0.0758 | 0 |

## Why rewrite tasks failed (all models pooled; a trial can have several reasons)

| pair | condition | trials | returned unchanged | reasons |
|---|---|---|---|---|
| godot-b6 | none | 960 | 115 | empty_message 1, no_code 22, parse_error 11, rule_remains 492 |
| godot-b6 | fulldoc | 960 | 9 | no_code 2, parse_error 1, rule_remains 87, signature_changed 3 |
| godot-b6 | section | 960 | 11 | rule_remains 40 |
| godot-b6 | chunk | 960 | 18 | empty_message 1, no_code 3, parse_error 10, rule_remains 176 |
| godot-b6 | bm25 | 960 | 13 | no_code 3, parse_error 6, rule_remains 162 |
| godot-b6 | dense | 960 | 8 | no_code 3, parse_error 1, rule_remains 88 |
| godot-b6 | graph | 960 | 4 | parse_error 1, rule_remains 96 |
| mozilla-b6 | none | 1050 | 48 | no_code 22, parse_error 2, rule_remains 256, signature_changed 3 |
| mozilla-b6 | fulldoc | 1050 | 3 | parse_error 1, rule_remains 10 |
| mozilla-b6 | section | 1050 | 0 | - |
| mozilla-b6 | chunk | 1050 | 3 | no_code 1, rule_remains 13, signature_changed 1 |
| mozilla-b6 | bm25 | 1050 | 3 | rule_remains 21 |
| mozilla-b6 | dense | 1050 | 14 | parse_error 7, rule_remains 25, signature_changed 8 |
| mozilla-b6 | graph | 1050 | 0 | - |
| odoo-b6 | none | 795 | 54 | no_code 13, parse_error 1, rule_remains 270, signature_changed 4 |
| odoo-b6 | fulldoc | 795 | 14 | parse_error 2, rule_remains 179 |
| odoo-b6 | section | 795 | 3 | no_code 1, parse_error 1, rule_remains 206 |
| odoo-b6 | chunk | 795 | 38 | no_code 1, parse_error 4, rule_remains 167, signature_changed 6 |
| odoo-b6 | bm25 | 795 | 34 | no_code 5, parse_error 2, rule_remains 137, signature_changed 2 |
| odoo-b6 | dense | 795 | 30 | parse_error 6, rule_remains 75 |
| odoo-b6 | graph | 795 | 33 | no_code 1, rule_remains 206 |
| django-b6 | none | 960 | 233 | empty_message 3, new_naming_violation 1, no_code 8, parse_error 6, rule_remains 784, signature_changed 6 |
| django-b6 | fulldoc | 960 | 14 | empty_message 271, new_naming_violation 2, no_code 1, parse_error 5, rule_remains 76, signature_changed 5 |
| django-b6 | section | 960 | 9 | empty_message 269, no_code 1, parse_error 4, rule_remains 71, signature_changed 3 |
| django-b6 | chunk | 960 | 16 | empty_message 277, new_naming_violation 1, no_code 7, parse_error 5, rule_remains 176, signature_changed 1 |
| django-b6 | bm25 | 960 | 28 | empty_message 273, no_code 5, parse_error 2, rule_remains 176, signature_changed 1 |
| django-b6 | dense | 960 | 5 | empty_message 272, no_code 9, parse_error 4, rule_remains 52 |
| django-b6 | graph | 960 | 7 | empty_message 295, rule_remains 23 |

## Candidates dropped by the builders, by reason code

| pair | source | reason | candidates |
|---|---|---|---|
| godot-b4 | out_b4 | ambiguous_unit | 7 |
| godot-b4 | out_b4 | duplicate_unit | 1 |
| godot-b4 | out_b4 | same_path_and_line | 1 |
| django-b5 | out_b5 | exempt_by_rule | 332 |
| django-b5 | out_b5 | several_violations | 50 |
| dotnet-b5 | out_b5 | duplicate_unit | 11 |
| dotnet-b5 | out_b5 | interop_path | 2313 |
| dotnet-b5 | out_b5 | several_violations | 2563 |
| mozilla-b5 | out_b5 | duplicate_unit | 1 |
| mozilla-b5 | out_b5 | generated_header | 150 |
| mozilla-b5 | out_b5 | keyword_name | 1 |
| mozilla-b5 | out_b5 | several_violations | 118 |
| odoo-b5 | out_b5 | several_violations | 9 |
| odoo-b5 | out_b5 | tests_scope | 3 |
| django-b6 | out_b6 | not_a_function_unit | 21 |
| django-b6 | out_b6 | several_hits | 164 |
| godot-b6 | out_b6 | several_hits | 1814 |
| mozilla-b6 | out_b6 | several_hits | 1172 |
| odoo-b6 | out_b6 | not_a_function_unit | 1 |
| odoo-b6 | out_b6 | pylint_disabled | 4 |
| odoo-b6 | out_b6 | several_hits | 7 |

