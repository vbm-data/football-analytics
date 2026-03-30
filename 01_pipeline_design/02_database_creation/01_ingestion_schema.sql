create schema if not exists ingestion;

create table ingestion.raw_matches (
    [match_id] int primary key,
    [competition_id] int,
    [season_id] int,
    [raw_json] json,
    [ingested_at] timestamp default current_timestamp
);

create table ingestion.raw_events (
    [match_id] int primary key,
    [raw_json] json,
    [ingested_at] timestamp default current_timestamp
);

create table ingestion.raw_lineups (
    [match_id] int primary key,
    [raw_json] json,
    [ingested_at] timestamp default current_timestamp
);