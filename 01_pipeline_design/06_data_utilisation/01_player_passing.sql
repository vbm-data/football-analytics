create view analytics.vw_player_passing_summary as
select
    e.[player_id],
    p.[player_name],
    count(*) as [total_passes],
    sum(case when e.[pass_outcome] is null then 1 else 0 end) as [completed_passes],
    sum(case when e.[pass_outcome] is not null then 1 else 0 end) as [incomplete_passes],
    round(100.0 * sum(case when e.[pass_outcome] is null then 1 else 0 end) / nullif(count(*), 0),2) as [pass_completion_pct],
    sum(case when e.[pass_shot_assist] = true then 1 else 0 end) as [shot_assists],
    sum(case when e.[pass_goal_assist] = true then 1 else 0 end) as [goal_assists]
from analytics.fct_events [e]
inner join analytics.dim_players [p] on p.[player_id] = e.[player_id]
where e.[event_type] = 'Pass'
  and e.[player_id] is not null
group by
    e.[player_id],
    p.[player_name];