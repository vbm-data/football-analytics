# 📊 StatsBomb Open Data — Data Dictionary

## 📁 Match Data

**File path:** `matches/{competition_id}/{season_id}.json`  
Each file contains an array of match objects for a given competition and season.

### Fields

| Field | Type | Description |
|------|------|------------|
| match_id | integer | Unique identifier for the match |
| match_date | string | Date of the match (YYYY-MM-DD) |
| kick_off | string | Kick-off time (HH:MM:SS.SSS) |
| home_score | integer | Final score for the home team |
| away_score | integer | Final score for the away team |
| match_week | integer | Matchday or round number |
| match_status | string | Data availability status |
| competition | object | Nested: competition_id, competition_name, country_name |
| season | object | Nested: season_id, season_name |
| home_team | object | Nested: home_team_id, home_team_name, gender, country, managers |
| away_team | object | Nested: away_team_id, away_team_name, gender, country, managers |
| competition_stage | object | Nested: id, name |
| stadium | object | Nested: id, name, country |
| referee | object | Nested: id, name, country |
| data_version | string | Version of the data specification |
| last_updated | string | Timestamp of last data update |

---

## ⚽ Event Data

**File path:** `events/{match_id}.json`  
Each file contains an array of event objects for a single match.

---

### Core Fields

| Field | Type | Description |
|------|------|------------|
| id | string | Unique event identifier (UUID) |
| index | integer | Sequential position in the match |
| period | integer | Match period (1–5) |
| timestamp | string | Time within period |
| minute | integer | Match minute |
| second | integer | Second within minute |
| type | object | Nested: id, name (e.g. Pass, Shot) |
| possession | integer | Possession sequence number |
| possession_team | object | Team in possession |
| play_pattern | object | Play type (e.g. Counter, Corner) |
| team | object | Team performing event |
| player | object | Player (not always present) |
| position | object | Player position |
| location | array | `[x, y]` pitch coordinates |
| duration | float | Duration in seconds |
| under_pressure | boolean | Present only if true |
| counterpress | boolean | Present only if true |
| off_camera | boolean | Present only if true |
| out | boolean | Ball went out of play |
| related_events | array | Linked event UUIDs |

---

## 🥅 Pass Fields

Nested under `pass` when `type.name = "Pass"`.

| Field | Type | Description |
|------|------|------------|
| pass.recipient | object | Intended recipient |
| pass.length | float | Length in yards |
| pass.angle | float | Angle in radians |
| pass.height | object | Ground, Low, High |
| pass.end_location | array | `[x, y]` |
| pass.body_part | object | Body part used |
| pass.type | object | Pass type |
| pass.outcome | object | Present if unsuccessful |
| pass.technique | object | Technique used |
| pass.cross | boolean | Cross |
| pass.switch | boolean | Switch of play |
| pass.through_ball | boolean | Through ball |
| pass.inswinging | boolean | Inswinging |
| pass.outswinging | boolean | Outswinging |
| pass.straight | boolean | Straight |
| pass.cut_back | boolean | Cut-back |
| pass.backheel | boolean | Backheel |
| pass.deflected | boolean | Deflected |
| pass.miscommunication | boolean | Miscommunication |
| pass.no_touch | boolean | Dummy |
| pass.aerial_won | boolean | Aerial won |
| pass.shot_assist | boolean | Leads to shot |
| pass.goal_assist | boolean | Assist |
| pass.assisted_shot_id | string | Linked shot UUID |

---

## 🎯 Shot Fields

Nested under `shot` when `type.name = "Shot"`.

| Field | Type | Description |
|------|------|------------|
| shot.end_location | array | `[x,y]` or `[x,y,z]` |
| shot.statsbomb_xg | float | Expected goals |
| shot.outcome | object | Shot result |
| shot.technique | object | Technique |
| shot.body_part | object | Body part |
| shot.type | object | Shot type |
| shot.first_time | boolean | First-time shot |
| shot.one_on_one | boolean | 1v1 |
| shot.open_goal | boolean | Open goal |
| shot.aerial_won | boolean | Aerial duel |
| shot.deflected | boolean | Deflection |
| shot.follows_dribble | boolean | After dribble |
| shot.kick_off | boolean | From kick-off |
| shot.redirect | boolean | Redirected |
| shot.saved_off_target | boolean | Saved off target |
| shot.saved_to_post | boolean | Saved to post |
| shot.key_pass_id | string | Assist pass UUID |
| shot.freeze_frame | array | Player positions snapshot |

---

## 🏃 Carry Fields

| Field | Type | Description |
|------|------|------------|
| carry.end_location | array | `[x, y]` |

---

## 🌀 Dribble Fields

| Field | Type | Description |
|------|------|------------|
| dribble.outcome | object | Complete / Incomplete |
| dribble.overrun | boolean | Ball ran away |
| dribble.nutmeg | boolean | Nutmeg |
| dribble.no_touch | boolean | No-touch attempt |

---

## 🔁 Other Event Types

| Event Type | Key Fields |
|-----------|-----------|
| Ball Receipt | outcome |
| Ball Recovery | recovery_failure, offensive |
| Block | offensive, deflection, save_block |
| Clearance | body_part, aerial_won, etc |
| Duel | type, outcome |
| Foul Committed | card, type, advantage, penalty |
| Foul Won | advantage, defensive, penalty |
| Goalkeeper | multiple outcome/technique fields |
| Interception | outcome |
| Miscontrol | aerial_won |
| Pressure | No additional fields |
| Substitution | replacement, outcome |
| Tactical Shift | Uses tactics structure |

---

## 📋 Starting XI & Tactics

| Field | Type | Description |
|------|------|------------|
| tactics.formation | integer | Formation (e.g. 433) |
| tactics.lineup | array | Player lineup |
| tactics.lineup[].player | object | Player |
| tactics.lineup[].position | object | Position |
| tactics.lineup[].jersey_number | integer | Shirt number |

---

## 👥 Lineups Data

**File path:** `lineups/{match_id}.json`

| Field | Type | Description |
|------|------|------------|
| team_id | integer | Team ID |
| team_name | string | Team name |
| lineup | array | Players |
| player_id | integer | Player ID |
| player_name | string | Full name |
| player_nickname | string | Nickname |
| jersey_number | integer | Shirt number |
| country | object | Nationality |
| positions | array | Position history |

---

## 📝 Notes

- Most fields are **nested JSON objects** (`id`, `name` pattern).
- Event-specific data is nested under keys like `pass`, `shot`, etc.
- Boolean fields are **only present when true**.
- Some fields are **absent instead of null**.
- Pitch coordinates use a **120 x 80 system**.
- All events are normalised so attacking direction is toward **x = 120**.