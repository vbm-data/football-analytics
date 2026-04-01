# Data Review

## 🖼️ Overview

Two datasets containing player information from different sources.

* `players1.parquet` (1.64MB)
* `players2.csv` (12.7MB)

---

## 1️⃣ Dataset 1 — players1.parquet

### Observations

* `tr_id` (shared identifier)
* First name / last name / short name as seperate fields
* Date of birth
* One row per player
* May not cover all players present in dataset 2
* Limited contextual data
* Provides a clean, structured player reference

```
=== COLUMNS ===
['id', 'first_name', 'last_name', 'short_name', 'birthday', 'gender', 'tr_id']

=== SAMPLE DATA ===
       id         first_name            last_name         short_name   birthday gender      tr_id
0   80068             Murilo       De Souza Costa             Murilo 1994-10-31   male   345061.0
1   40245        Vitor Eudes       De Souza Costa        Vitor Eudes 1998-10-21   male   590039.0
2   90320              Lucas       de Souza Cunha        Lucas Cunha 1997-01-23   male   355496.0
3  107792  Deivid Washington     de Souza Eugênio  Deivid Washington 2005-06-05   male  1082850.0
4  711417             Murilo  de Souza Felisberto    Murilo de Souza 1996-05-17   male   564383.0
```
---

## 2️⃣ Dataset 2 — players2.csv

### Observations

* `tr_id` (shared identifier)
* Player name combined with nickname as a seperate field
* Date of birth
* Players appearing multiple times, may require **deduplication to player-level**
* Appearance-related data
* Physical attributes
* There are duplicated fields with different naming styles `competition_id` vs `competition-id`
* Some fields contain large numbers of nulls
* Date fields stored as strings in multiple formats
* Provides richer but noisier contextual data

```
=== COLUMNS ===
['competition_id', 'competition_name', 'season_id', 'season_name', 'offline_team_id', 'team_name', 'team_gender', 'earliest_match_date', 'most_recent_match_date', 'offline_country_of_birth_id', 'country_of_birth_name', 'offline_player_id', 'player_name', 'player_nickname', 'player_height', 'player_weight', 'player_birth_date', 'player_preferred_foot', 'competition-id', 'competition-name', 'season-id', 'season-name', 'offline-team-id', 'team-name', 'team-gender', 'earliest-match-date', 'most-recent-match-date', 'offline-country-of-birth-id', 'country-of-birth-name', 'offline-player-id', 'player-name', 'player-nickname', 'player-height', 'player-weight', 'player-birth-date', 'player-preferred-foot', 'tr_id']

=== SAMPLE DATA ===
   competition_id competition_name  season_id  ... player-birth-date  player-preferred-foot    tr_id
0             NaN              NaN        NaN  ...        1990-04-23                  Right   9335.0
1             NaN              NaN        NaN  ...        1990-03-05                  Right  33754.0
2             NaN              NaN        NaN  ...        1990-03-05                  Right  33754.0
3             NaN              NaN        NaN  ...        1990-03-05                  Right  33754.0
4             NaN              NaN        NaN  ...        1990-06-10                  Right  39827.0
```

---

## 🗺️ Plan

### Use `tr_id` as Primary Match

* Direct mapping where present in both datasets

### Fallback Matching Required

* Name & date of birth matching

### 3. Preprocessing Required

Before matching:

* Standardise column names
* Unify player name fields
* Deduplicate players2 to player-level
* Normalise date formats

---

## ❗ Key Risks

* Duplicate players in dataset 2 leading to over-matching
* Inconsistent name formats (e.g. accents, middle names)
* Missing `tr_id` values reducing high confidence matching
* Players with identical names

---
