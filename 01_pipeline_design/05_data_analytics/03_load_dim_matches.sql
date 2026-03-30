insert into analytics.dim_matches (
    [match_id],
    [match_date],
    [match_week],
    [home_team_id],
    [away_team_id],
    [home_score],
    [away_score],
    [competition_name],
    [season_name]
)
select
    [match_id],
    [match_date],
    [match_week],
    [home_team_id],
    [away_team_id],
    [home_score],
    [away_score],
    [competition_name],
    [season_name]
from staging.stg_matches
on duplicate key update
    [match_date] = values([match_date]),
    [match_week] = values([match_week]),
    [home_team_id] = values([home_team_id]),
    [away_team_id] = values([away_team_id]),
    [home_score] = values([home_score]),
    [away_score] = values([away_score]),
    [competition_name] = values([competition_name]),
    [season_name] = values([season_name]);