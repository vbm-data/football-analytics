# Player Identity Mapping

## Approach

### 1. Preparation

Both datasets were standardised to a consistent player-level structure:

- aligned column names
- created a common `player_name` field
- retained `tr_id` where available
- deduplicated dataset 2 to one row per player

---

### 2. Matching Strategy

Matching was performed in priority order, with each step removing matched records before proceeding.

#### Step 1 — Exact `tr_id` Match
- Primary matching method
- Highest confidence
- Direct link between providers

#### Step 2 — Exact Name + Date of Birth
- Applied where `tr_id` is missing
- Uses normalised name and standardised date
- Reduces risk of false matches compared to name-only matching

#### Step 3 — Fuzzy Name + Date of Birth
- Final fallback
- Uses similarity scoring on name variants
- Restricted to records with matching date of birth
- High threshold (≥ 0.90) to minimise false positives

---

### 3. Output Construction

- Results from each matching stage are combined into a single table
- Matches are ordered by confidence (highest first)
- Duplicate mappings are removed, preserving the highest-confidence result

Final output includes:
- source identifiers from both datasets
- player name
- date of birth
- match method
- confidence score

---

## Limitations

- Players with identical names and date of birth may still be incorrectly matched
- Fuzzy matching is intentionally strict and may miss valid matches (0 found in output)
- No manual review layer for ambiguous cases
- Relies on input data quality

---

## Potential Improvements

- Introduce a review table for low-confidence matches
- Incorporate additional attributes (team, competition) into matching logic
- Load data into a database table rather than utilising csv for direct output
- Automate the workflow if used in a production setting
- Create a DQ Dashboard