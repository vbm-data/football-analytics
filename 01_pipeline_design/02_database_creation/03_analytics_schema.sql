create schema if not exists analytics;

create table analytics.dim_teams (
    [team_id] int primary key,
    [team_name] varchar(255)
);

create table analytics.dim_players (
    [player_id] int primary key,
    [player_name] varchar(255)
);

create table analytics.dim_matches (
    [match_id] int primary key,
    [match_date] date,
    [match_week] int,
    [home_team_id] int,
    [away_team_id] int,
    [home_score] int,
    [away_score] int,
    [competition_name] varchar(255),
    [season_name] varchar(255)
);

create table analytics.fct_events (
    [event_id] varchar(50) primary key,
    [match_id] int,
    [team_id] int,
    [player_id] int,
    [event_type] varchar(50),
    [minute] int,
    [second] int,
    [location_x] float,
    [location_y] float,
    [pass_length] float,
    [pass_angle] float,
    [pass_end_x] float,
    [pass_end_y] float,
    [pass_outcome] varchar(100),
    [pass_shot_assist] boolean,
    [pass_goal_assist] boolean,
    [shot_xg] float,
    [shot_outcome] varchar(100),
    foreign key ([match_id]) references analytics.dim_matches([match_id]),
    foreign key ([team_id]) references analytics.dim_teams([team_id]),
    foreign key ([player_id]) references analytics.dim_players([player_id])
);