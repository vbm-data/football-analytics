insert into analytics.dim_players ([player_id], [player_name])
select distinct
    [player_id],
    [player_name]
from staging.stg_events
where [player_id] is not null
on duplicate key update
    [player_name] = values([player_name]);