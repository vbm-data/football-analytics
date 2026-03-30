create view analytics.vw_team_passing_summary as
select
    e.[team_id],
    t.[team_name],
    count(*) as [total_passes],
    sum(case when e.[pass_outcome] is null then 1 else 0 end) as [completed_passes],
    sum(case when e.[pass_outcome] is not null then 1 else 0 end) as [incomplete_passes],
    round(100.0 * sum(case when e.[pass_outcome] is null then 1 else 0 end) / nullif(count(*), 0), 2) as [pass_completion_pct],
    sum(case when e.[pass_shot_assist] = true then 1 else 0 end) as [shot_assists],
    sum(case when e.[pass_goal_assist] = true then 1 else 0 end) as [goal_assists]
from analytics.fct_events [e]
inner join analytics.dim_teams [t] on t.[team_id] = e.[team_id]
where e.[event_type] = 'Pass'
  and e.[team_id] is not null
group by
    e.[team_id],
    t.[team_name];