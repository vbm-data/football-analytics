# Design and Modelling

## Overview

The pipeline follows a layered ELT approach with three schemas:

- **ingestion** — raw JSON from source
- **staging** — flattened data
- **analytics** — dimensional model for querying

This structure preserves source data and supports flexible analytics.

---

## 1. Ingestion Layer

### Purpose
- Store raw StatsBomb JSON as-is
- Enable reprocessing
- Seperate ingestion and transformation

### Tables
- `raw_matches`
- `raw_events`
- `raw_lineups`

---

## 2. Staging Layer

### Purpose
- Flatten nested JSON
- Standardise types
- Extract key analytical fields

### Tables
- `stg_matches`
- `stg_events`

Each row in `stg_events` represents a single football event.

This allows:
- pass-level analysis
- shot-level analysis
- sequence and location analysis

---

## 3. Analytics Layer

### Purpose
- Provide a clean, queryable model
- Simple star schema supporting match, team and player analytics

### Tables
- `dim_matches`
- `dim_players`
- `dim_teams`
- `fct_events`

---

## Grain and Aggregation

The analytical model keeps **event-level grain**.

This enables, for example:

- passes per player  
- passes per match  
- passes per player per match  
- xG by player/team/match  


### Chosen Approach: Event-Level Fact Table

**Pros**
- Maximum flexibility
- Supports all downstream use cases
- Aligns with StatsBomb structure

**Cons**
- Larger data volume
- Slower queries

---

### Alternative: Pre-aggregated Tables

Example: passes per player per match

**Pros**
- Faster queries
- Smaller tables

**Cons**
- Loss of flexibility
- More complex ELT
- Not suitable for exploratory analysis

---

## Maintainability

The layered approach improves maintainability by:

- isolating raw data from transformations
- keeping transformations simple and modular
- allowing full reprocessing from source

It also makes it easier to:
- add new seasons or competitions
- extend event fields
- introduce additional datasets

---