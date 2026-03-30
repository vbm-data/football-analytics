insert into analytics.dim_teams ([team_id], [team_name])
select distinct [team_id], [team_name]
from (
    select [home_team_id] as [team_id], [home_team_name] as [team_name]
    from staging.stg_matches

    union

    select [away_team_id], [away_team_name]
    from staging.stg_matches

    union

    select [team_id], [team_name]
    from staging.stg_events
) [t]
where [team_id] is not null
on duplicate key update
    [team_name] = values([team_name]);