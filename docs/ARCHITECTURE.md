# Architecture

This document describes how `rea-property-agent` is organised, how a search is
computed, and the controls that limit what the system may do.

## Goals

- Results are explainable: every score is a sum of named factor contributions.
- Only property and commute features may influence results.
- Protected characteristics are refused before any ranking runs.
- Every output is reproducible from the same listings and preferences.

Non-goals: live listing feeds, mortgage underwriting, valuation, and tax or
insurance estimates.

## Components

```text
+--------------------------------------------------------------+
|  cli.py  rank | ask                                          |
+-------------------------------+------------------------------+
                                |
                                v
+--------------------------------------------------------------+
|  agent.py  answer(question)                                  |
|    1. fair_housing.check_question  -> FairHousingError       |
|    2. intent: top N | why ID | compare A and B | mortgage ...|
|    3. call one deterministic function, or say what it knows |
+------+-----------------+-------------------+-----------------+
       |                 |                   |
       v                 v                   v
+------------+   +------------------+   +---------------+
| scoring.py |   | mortgage.py      |   | listings.py   |
| filters    |   | fixed-rate P&I   |   | CSV + checks  |
| weighted   |   +------------------+   +---------------+
| score +    |
| explain    |        ^ weights and filters come from
+------------+        |
       ^              |
       +--------- preferences.py (closed set of fields)
```

## Scoring

1. **Hard filters** (`passes_filters`): price, beds, baths, square feet,
   commute, school rating, and optional cities. A listing that fails any filter
   is not ranked.
2. **Factor fractions** in 0 to 1, computed across the candidates that passed:
   - value: lower price per square foot is better, scaled min to max.
   - school: rating divided by 10.
   - commute: shorter is better, scaled min to max.
   - space: more square feet is better, scaled min to max.
   When every candidate has the same value for a factor, the fraction is 1 for
   all of them, so that factor does not change the order.
3. **Contributions**: `100 * weight * fraction` per factor, with weights
   normalised to sum to 1. The score is their sum, so each point can be traced.
4. **Ordering**: by score descending, then price ascending, then id. This makes
   ties deterministic.

## Fair-housing guard

`check_question` runs before any other step in `answer`. It matches a list of
terms for protected characteristics and raises `FairHousingError` with an
explanation of what can be used instead. The CLI returns exit code 4 in that
case.

The guard is a filter on the question text, so it is a safety net and not a
complete policy. The stronger control is structural: `Preferences` has a fixed
set of fields, and `scoring.py` reads only listing fields that are property or
commute attributes.

## Data model

| Type | Fields | Notes |
|---|---|---|
| `Listing` | `id`, `address`, `city`, `price`, `beds`, `baths`, `sqft`, `school_rating`, `commute_min` | Validated on load |
| `Preferences` | `max_price`, `min_beds`, `min_baths`, `min_sqft`, `max_commute_min`, `min_school_rating`, `cities`, `weights` | Weights must cover all four factors |
| `Ranked` | `listing`, `score`, `contributions` | `explain()` lists factors by points |

## Decisions and trade-offs

| Decision | Alternative | Reason |
|---|---|---|
| Weighted sum with visible contributions | Opaque model score | A buyer can see why a home ranked where it did |
| Min-max scaling within candidates | Fixed global scales | Scores are relative to the current filter set, which fits a search |
| Closed preference set | Free-form filters | The scoring code cannot use a field that does not exist |
| Refuse protected terms | Ignore them | Refusal is visible and auditable |
| Deterministic intents | Free-form LLM answers | Numbers in answers match the computation |

## Known gaps

- The question guard is keyword-based and can miss paraphrases. The structural
  limit on preferences is the stronger control.
- Min-max scaling makes scores depend on the candidate set, so a score is not
  comparable across different searches.
- Mortgage figures exclude tax, insurance, fees and any mortgage insurance.
- The sample listings are fictional.

## Testing strategy

- `tests/test_core.py`: filters, score sums, ordering, weight effects,
  preference validation, mortgage values, and the fair-housing guard.
- `tests/test_agent_and_cli.py`: sample loading, intents, protected-question
  refusal, CLI exit codes, and CSV validation.
