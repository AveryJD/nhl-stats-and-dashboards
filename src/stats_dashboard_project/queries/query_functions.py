# ====================================================================================================
# QUERY FUNCTIONS: TABLE COLUMNS, GAME FILTERS, STAT CALCULATIONS AND COMPARISONS
#
# Everything here is data-in/data-out logic with no Flask or template code, so a web app can import it unchanged. Tables are
# stored as season totals (plus TOI and GP); rates, percentages and percentiles are computed here at query time.
# ====================================================================================================

# Imports
import zlib

import numpy as np
import pandas as pd

from stats_dashboard_project.queries import constants


# ====================================================================================================
# TABLE COLUMNS
# ====================================================================================================


def validate_headers(table: str, headers) -> None:
    """
    Check a file's headers are all ones this project knows.

    :param table: A key of EXPORT_FIELDS
    :param headers: The file's column headers
    :return: None; raises ValueError listing any header that is not in EXPORT_FIELDS
    """
    unknown = [h for h in headers if h not in constants.EXPORT_FIELDS[table]]
    if unknown:
        raise ValueError(f"The {table} table has columns that constants.EXPORT_FIELDS does not list: {unknown}")


def to_fields(df, table: str):
    """
    Rename a table's full-name headers to the short fields the queries use.

    :param df: Table with full-name headers
    :param table: A key of EXPORT_FIELDS
    :return: Copy of the table with short fields
    """
    validate_headers(table, df.columns)
    renamed = df.rename(columns=constants.EXPORT_FIELDS[table])
    return renamed


# ====================================================================================================
# GAME FILTERS
# ====================================================================================================
# The season tables are totals, so these filters rebuild the totals from the game-by-game tables instead. The game tables hold
# fewer stats than the season tables (no WAR), so the rebuilt table has only the stats that
# exist per game, and the rest are left out while a game filter is on.


def supported(kind: str, stat_type: str) -> bool:
    """
    Whether a table has a game-by-game version to filter.

    :param kind: The kind of table ('skaters', 'goalies' or 'teams')
    :param stat_type: The stat type of the table (see GAME_COLUMNS)
    :return: True if the table can be filtered by game
    """
    has_game_version = (kind, stat_type) in constants.GAME_COLUMNS
    return has_game_version


def is_active(venue: str, date_from: str, date_to: str, last_n: int) -> bool:
    """
    Whether any game filter is set.

    :param venue: 'all', 'home' or 'road'
    :param date_from: First date to keep, or '' for no start date
    :param date_to: Last date to keep, or '' for no end date
    :param last_n: Number of most recent games to keep, or 0 for all
    :return: True if any filter narrows the games
    """
    active = venue != 'all' or bool(date_from) or bool(date_to) or last_n > 0
    return active


def add_off_ice_totals(totals: pd.DataFrame, games: pd.DataFrame, seasons: list, situation: str, group: list, read_game_table) -> pd.DataFrame:
    """
    Add the team's off-ice totals to skaters' on-ice totals rebuilt from games: the team's totals in the games each skater played, minus the on-ice totals.

    :param totals: On-ice totals, one row per season, skater and team
    :param games: The skater game rows that passed the filters
    :param seasons: The seasons in the range that have game tables
    :param group: The columns identifying a row of totals (season, player_id, team)
    :param read_game_table: A function (season, kind) giving that season's game table
    :return: The totals with an off_ column for each stat in a relative share
    """
    columns = [column for pair in constants.REL_SHARE_PAIRS for column in pair]
    teams = pd.concat([read_game_table(season, 'teams') for season in seasons], ignore_index=True)
    teams = teams[teams['situation'] == situation][['game_id', 'team'] + columns]
    # Every game the skater played counts, even one without a shift in this situation
    played = games[(games['situation'] == 'all') & (games['toi'] > 0)][group + ['game_id']]
    team_totals = played.merge(teams, on=['game_id', 'team']).groupby(group, as_index=False)[columns].sum()
    team_totals = team_totals.rename(columns={column: f'off_{column}' for column in columns})
    merged = totals.merge(team_totals, on=group, how='left')
    for column in columns:
        merged[f'off_{column}'] = merged[f'off_{column}'] - merged[column]
    return merged


def apply_game_filters(df: pd.DataFrame, kind: str, stat_type: str, seasons: list, situation: str, venue: str,
                       date_from: str, date_to: str, last_n: int, read_game_table) -> pd.DataFrame:
    """
    Rebuild a season totals table (one situation) from the games that pass the filters.

    :param df: The season table rows for the situation (it supplies the names and positions)
    :param kind: 'skaters', 'goalies' or 'teams'
    :param stat_type: 'individual' or 'on_ice'
    :param seasons: The seasons in the range that have game tables
    :param situation: 'all', '5v5', '5v4' or '4v5'
    :param venue: 'all', 'home' or 'away'
    :param date_from: First date to include ('YYYY-MM-DD'), or ''
    :param date_to: Last date to include ('YYYY-MM-DD'), or ''
    :param last_n: Keep only each player's (or team's) last N games after the other filters; 0 keeps every game
    :param read_game_table: A function (season, kind) giving that season's game table
    :return: A table like df with games played, time on ice and only the stats the game table has (empty if no game passes)
    """
    renames = constants.GAME_COLUMNS[(kind, stat_type)]
    columns = list(renames)
    key = ['team'] if kind == 'teams' else ['player_id']
    group = ['season', 'team'] if kind == 'teams' else ['season', 'player_id', 'team']

    frames = [read_game_table(season, kind) for season in seasons]
    frames = [frame for frame in frames if not frame.empty]
    if not frames:
        empty_filtered = df.iloc[0:0]
        return empty_filtered
    games = pd.concat(frames, ignore_index=True)

    # Home or away is recorded on the team's game rows, so skaters and goalies take it from their team's row
    if venue != 'all':
        teams = pd.concat([read_game_table(season, 'teams') for season in seasons], ignore_index=True)
        teams = teams[teams['situation'] == 'all'][['game_id', 'team', 'home_road']]
        games = games.merge(teams, on=['game_id', 'team'], how='left') if kind != 'teams' else games
        games = games[games['home_road'] == constants.VENUES[venue]]
    if date_from:
        games = games[games['date'] >= date_from]
    if date_to:
        games = games[games['date'] <= date_to]

    # The games each player (or team) played, from the all-situations rows, so "last N" counts games played, not games at a strength
    played = games[(games['situation'] == 'all') & (games['toi'] > 0)]
    if last_n:
        played = played.sort_values(['date', 'game_id']).groupby(key).tail(last_n)
    games = games.merge(played[key + ['game_id']].drop_duplicates(), on=key + ['game_id'])

    # Like the season tables, games played is every game the player (or team) played, shown on any row that has time in the situation
    played_games = games[(games['situation'] == 'all') & (games['toi'] > 0)].groupby(group).size().rename('gp').reset_index()
    totals = games[games['situation'] == situation].groupby(group, as_index=False)[['toi'] + columns].sum()
    totals = totals[totals['toi'] > 0].merge(played_games, on=group, how='inner')

    if (kind, stat_type) == ('skaters', 'on_ice'):
        totals = add_off_ice_totals(totals, games, seasons, situation, group, read_game_table)
    totals = totals.rename(columns=renames)
    if (kind, stat_type) == ('skaters', 'individual'):
        totals['primary_points'] = totals['goals'] + totals['assists_primary']
    if (kind, stat_type) == ('goalies', 'individual'):
        for tier in ['', *[f'{t}_' for t in constants.DANGER_TIERS]]:
            totals[f'{tier}saves'] = totals[f'{tier}shots_against'] - totals[f'{tier}goals_against']

    identity = [c for c in ('season', 'player_id', 'player', 'team', 'position_code', 'situation') if c in df.columns]
    filtered = df[identity].merge(totals, on=group, how='inner')
    return filtered


# ====================================================================================================
# STAT QUERIES
# ====================================================================================================


def column_name(column: str, table: str = None) -> str:
    """
    Return the full name of a column, for the tooltip on its table heading.

    :param column: Column name
    :param table: Key of TABLE_SPECS the column is shown in (the individual skater table has its own names)
    :return: Name from COLUMN_NAMES, else the heading
    """
    if table == 'skaters' and column in constants.INDIVIDUAL_COLUMN_NAMES:
        name = constants.INDIVIDUAL_COLUMN_NAMES[column]
        return name
    name = constants.COLUMN_NAMES.get(column) or column_label(column)
    return name


def column_label(column: str, table: str = None) -> str:
    """
    Return the table heading for a column.

    :param column: Column name
    :param table: Key of TABLE_SPECS the column is shown in (the individual skater table has some headings of its own)
    :return: Heading from COLUMN_LABELS, else the name upper-cased with '_pct' as '%' (e.g. 'cf_pct' -> 'CF%')
    """
    if table == 'skaters' and column in constants.INDIVIDUAL_COLUMN_LABELS:
        return constants.INDIVIDUAL_COLUMN_LABELS[column]
    if column in constants.COLUMN_LABELS:
        label = constants.COLUMN_LABELS[column]
        return label
    label = column.replace('_pct', '%').replace('_', ' ').upper()
    return label


# ====================================================================================================
# DERIVED COLUMNS
# ====================================================================================================

def _ratio(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """
    Divide two columns, giving NaN (not infinity) where the denominator is zero.

    :param numerator: Numerator values
    :param denominator: Denominator values
    :return: Ratio series
    """
    ratio = numerator / denominator.where(denominator != 0)
    return ratio


def add_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add percentage-style columns computed from the stored totals (SH%, FO%, SV%, CF%, ...).
    A column is only added when everything it needs exists in the table. Percentages and shares are ratios from 0 to 1 (.523), and PDO is the shooting and save percentages added (about 1.000).

    :param df: Table of season totals (skaters, goalies, or teams)
    :return: Copy of the table with the derived columns added
    """
    df = df.copy()
    has = lambda *cols: all(c in df.columns for c in cols)

    if has('goals', 'shots'):
        df['sh_pct'] = _ratio(df['goals'], df['shots'])
    # Individual point percentage: the share of the goals scored with the skater on the ice that the skater scored or assisted on
    if has('points', 'on_ice_gf'):
        df['ipp'] = _ratio(df['points'], df['on_ice_gf'])
    if has('faceoff_wins', 'faceoff_losses'):
        df['fo_pct'] = _ratio(df['faceoff_wins'], df['faceoff_wins'] + df['faceoff_losses'])

    # Goalies
    if has('saves', 'shots_against'):
        df['sv_pct'] = _ratio(df['saves'], df['shots_against'])
    # A goalie's record: wins and losses add up from the regulation, overtime and shootout columns
    if has('rw', 'otw', 'sow', 'l', 'ol', 'sol'):
        df['w'] = df['rw'] + df['otw'] + df['sow']
        df['otl'] = df['ol'] + df['sol']
        df['all_l'] = df['l'] + df['otl']
        df['pts'] = 2 * df['w'] + df['otl']
        df['win_pct'] = _ratio(df['w'], df['w'] + df['l'] + df['otl'])
        df['pts_pct'] = _ratio(df['pts'], 2 * (df['w'] + df['l'] + df['otl']))
    if has('xg_against', 'goals_against'):
        df['gsax'] = df['xg_against'] - df['goals_against']
    # Goals above expected: a skater's own goals, else a team's goals for (tables that do not list it, like lines, drop it)
    if has('goals', 'xg'):
        df['gax'] = df['goals'] - df['xg']
    elif has('gf', 'xgf'):
        df['gax'] = df['gf'] - df['xgf']
    for tier in ('hd', 'md', 'ld'):
        if has(f'{tier}_saves', f'{tier}_shots_against'):
            df[f'{tier}_sv_pct'] = _ratio(df[f'{tier}_saves'], df[f'{tier}_shots_against'])

    # Teams (and anything else with for/against pairs)
    for for_col, against_col in constants.FOR_AGAINST_PAIRS:
        if has(for_col, against_col):
            df[f'{for_col}_pct'] = _ratio(df[for_col], df[for_col] + df[against_col])
    # Relative shares: the share with the skater on the ice minus the team's share with the skater off it
    for for_col, against_col in constants.REL_SHARE_PAIRS:
        if has(for_col, against_col, f'off_{for_col}', f'off_{against_col}'):
            off_share = _ratio(df[f'off_{for_col}'], df[f'off_{for_col}'] + df[f'off_{against_col}'])
            df[f'{for_col}_pct_rel'] = df[f'{for_col}_pct'] - off_share
    # Shots for/against are 'sf'/'sa' in the team table and 'sogf'/'soga' in the on-ice table
    for shots_for, shots_against in (('sf', 'sa'), ('sogf', 'soga')):
        if has('gf', shots_for) and has('ga', shots_against):
            df['sh_pct'] = _ratio(df['gf'], df[shots_for])
            df['sv_pct'] = (1 - _ratio(df['ga'], df[shots_against]))
            df['pdo'] = df['sh_pct'] + df['sv_pct']
    # The zone start shares are of all the zone starts, so the offensive, neutral and defensive shares add up to 1
    if has('oz_starts', 'nz_starts', 'dz_starts'):
        all_starts = df['oz_starts'] + df['nz_starts'] + df['dz_starts']
        df['ozs_pct'] = _ratio(df['oz_starts'], all_starts)
        df['nzs_pct'] = _ratio(df['nz_starts'], all_starts)
        df['dzs_pct'] = _ratio(df['dz_starts'], all_starts)

    # The simple WAR view groups each rating's rarer states with its main one: sums of the split columns
    for column, parts in constants.SIMPLE_WAR_COLUMNS.items():
        if has(*parts):
            df[column] = df[parts].sum(axis=1)

    return df


# ====================================================================================================
# FILTERING
# ====================================================================================================

def parse_team_scope(team_scope: str) -> tuple:
    """
    Split a team scope string into its kind and value.

    :param team_scope: 'all', 'team:TOR', 'teams:TOR,BOS' (several teams), 'division:Atlantic', or 'conference:East'
    :return: (kind, value) such as ('team', 'TOR') or ('teams', ['TOR', 'BOS']); ('all', None) for all teams
    """
    if not team_scope or team_scope == 'all':
        scope = 'all', None
        return scope
    if team_scope == 'none':
        scope = 'none', None   # the Team Presets' None: no team is picked (yet), so nothing shows
        return scope

    kind, _, value = team_scope.partition(':')
    if kind not in ('team', 'teams', 'division', 'conference') or not value:
        raise ValueError(f"Invalid team scope: {team_scope!r}")
    if kind == 'teams':
        scope = kind, [abbr for abbr in value.split(',') if abbr]
        return scope
    scope = kind, value
    return scope


def filter_by_team_scope(df: pd.DataFrame, team_scope: str, team_meta: pd.DataFrame) -> pd.DataFrame:
    """
    Keep only the rows whose team falls in the scope for that row's season.

    :param df: Table with season and team columns
    :param team_scope: 'all', 'none', 'team:TOR', 'teams:TOR,BOS', 'division:Atlantic', or 'conference:East'
    :param team_meta: Lookup with season, team, division, conference columns
    :return: Filtered table
    """
    kind, value = parse_team_scope(team_scope)

    if kind == 'all':
        return df
    if kind == 'none':
        empty_scoped = df.iloc[0:0]
        return empty_scoped
    if kind == 'team':
        scoped = df[df['team'] == value]
        return scoped
    if kind == 'teams':
        scoped = df[df['team'].isin(value)]
        return scoped

    in_scope = team_meta[team_meta[kind] == value][['season', 'team']]
    scoped = df.merge(in_scope, on=['season', 'team'], how='inner')
    return scoped


def filter_by_position(df: pd.DataFrame, position: str) -> pd.DataFrame:
    """
    Keep only rows whose raw position code is in the chosen position group.

    :param df: Table with a position_code column
    :param position: A key of constants.POSITION_GROUPS ('forward', 'center', 'winger', 'defenseman', ...)
    :return: Filtered table
    """
    if position not in constants.POSITION_GROUPS:
        raise ValueError(f"Invalid position: {position!r}")
    if position == 'all':
        return df
    filtered = df[df['position_code'].isin(constants.POSITION_GROUPS[position])]
    return filtered


def aggregate_rows(df: pd.DataFrame, entity: list, aggregate_seasons: bool = False, aggregate_teams: bool = True,
                   text_columns: list = None) -> pd.DataFrame:
    """
    Sum totals into one row per entity, optionally per season and per team. Aggregating teams merges a player's
    stints (traded players) into one row with the teams joined like 'EDM/CAR'; aggregating seasons merges every
    season in the table into one row (and drops the season column).

    :param df: Table of totals, possibly with several rows per entity
    :param entity: Columns identifying the player or team (['player_id'] or ['team'])
    :param aggregate_seasons: Sum across seasons instead of keeping one row per season
    :param aggregate_teams: Sum across teams instead of keeping one row per team (ignored when the entity is a team)
    :param text_columns: Descriptive columns to carry through (their last value); defaults to player and position
    :return: Aggregated table
    """
    if df.empty:
        return df  # nothing to sum (e.g. a stat table with no data for these seasons); keep the columns

    # Earlier seasons first and, within a season, teams in the order the player played for them
    order_columns = ['season'] + (['team_order'] if 'team_order' in df.columns else [])
    df = df.sort_values(order_columns, kind='stable')
    by_team = 'team' not in entity and not aggregate_teams

    keys = list(entity) + ([] if aggregate_seasons else ['season']) + (['team'] if by_team else [])
    text_cols = [c for c in (text_columns or ('player', 'position_code')) if c in df.columns]
    skip = set(keys) | set(text_cols) | {'season', 'team', 'situation', 'team_order'}
    sum_cols = [c for c in df.select_dtypes(include='number').columns if c not in skip]

    grouped = df.groupby(keys, sort=False)
    out = grouped[sum_cols].sum()
    for column in text_cols:
        out[column] = grouped[column].last()
    if 'team' in df.columns and not by_team and 'team' not in entity:
        out['team'] = grouped['team'].agg(lambda teams: '/'.join(dict.fromkeys(teams)))
    if aggregate_seasons:
        # The seasons the rows actually cover, which can be narrower than the range asked for
        out['first_season'] = grouped['season'].min()
        out['last_season'] = grouped['season'].max()
    totals = out.reset_index()
    return totals


def collapse_teams(df: pd.DataFrame) -> pd.DataFrame:
    """
    Merge a player's rows for different teams in one season (traded players) into a single row of
    summed totals, with the teams joined like 'EDM/CAR'.

    :param df: Player table, possibly with several rows per player per season
    :return: Table with one row per player per season
    """
    if not df.duplicated(['season', 'player_id']).any():
        return df
    combined = aggregate_rows(df, ['player_id'], aggregate_seasons=False, aggregate_teams=True)
    return combined


def filter_players(df: pd.DataFrame, season: str, team_scope: str = 'all', position: str = 'all',
                   situation: str = '5v5', team_meta: pd.DataFrame = None, min_gp: int = 1, *,
                   season_end: str = None, min_toi: float = 0, aggregate_seasons: bool = True,
                   aggregate_teams: bool = True) -> pd.DataFrame:
    """
    Filter a skater or goalie totals table down to the rows for the chosen filters, then aggregate. Team scope and
    position are applied to each season's rows before anything is summed, so a division scope only counts the stints
    inside that division in each season.

    :param df: Player totals table
    :param season: First season of the range, in 'YYYY-YYYY' format
    :param team_scope: 'all', 'none', 'team:TOR', 'teams:TOR,BOS', 'division:Atlantic', or 'conference:East'
    :param position: A key of constants.POSITION_GROUPS
    :param situation: Strength situation ('5v5', '5v4', '4v5', 'all')
    :param team_meta: Team lookup, required for division and conference scopes
    :param min_gp: Minimum games played (after aggregating)
    :param season_end: Last season of the range (defaults to the first season)
    :param min_toi: Minimum total time on ice in minutes (after aggregating)
    :param aggregate_seasons: Sum the range into one row per player (False keeps one row per season)
    :param aggregate_teams: Sum a player's teams into one row (False keeps one row per team)
    :return: Filtered table of totals
    """
    season_end = season_end or season
    if season_end < season:
        raise ValueError('The ending season is before the starting season')

    df = df[(df['season'] >= season) & (df['season'] <= season_end) & (df['situation'] == situation)]
    df = filter_by_position(df, position)
    df = filter_by_team_scope(df, team_scope, team_meta)
    df = aggregate_rows(df, ['player_id'], aggregate_seasons, aggregate_teams)
    qualified = df[(df['gp'] >= min_gp) & (df['toi'] >= min_toi)]
    return qualified


# ====================================================================================================
# RATES AND PERCENTILES
# ====================================================================================================

def apply_rate(df: pd.DataFrame, rate: str, count_columns: list) -> pd.DataFrame:
    """
    Convert count columns from totals into the chosen rate. TOI becomes TOI per game for every rate except 'total'.
    Percentage columns are left alone.

    :param df: Table of totals with gp and toi columns
    :param rate: 'total', 'per60', 'per_game', 'per82', or 'per84'
    :param count_columns: Columns to scale
    :return: Copy of the table with the rate applied
    """
    if rate not in constants.RATES:
        raise ValueError(f"Invalid rate: {rate!r}")

    df = df.copy()
    if rate == 'total':
        return df

    games = df['gp'].where(df['gp'] > 0)
    if rate == 'per60':
        scale = constants.PER_60_MINUTES / df['toi'].where(df['toi'] > 0)
    elif rate == 'per_game':
        scale = 1 / games
    else:
        scale = (constants.PER_82_GAMES if rate == 'per82' else constants.PER_84_GAMES) / games

    columns = [c for c in count_columns if c in df.columns and c not in ('gp', 'gs', 'toi')]
    df[columns] = df[columns].mul(scale, axis=0)
    df['toi'] = df['toi'] / games
    return df


def add_percentiles(df: pd.DataFrame, columns: list, lower_is_better: list = ()) -> pd.DataFrame:
    """
    Rank each column against the rest of the table, 0-100 (higher is always better). Columns where lower is
    better are flipped. Missing values stay missing.

    :param df: Table of the values shown
    :param columns: Columns to rank
    :param lower_is_better: Columns where a smaller number is the better result
    :return: DataFrame of percentiles with the same index and the given columns
    """
    percentiles = pd.DataFrame(index=df.index)
    for column in columns:
        ranks = 100 * df[column].rank(pct=True, method='average')
        percentiles[column] = (100 - ranks + 100 / max(df[column].notna().sum(), 1)) if column in lower_is_better else ranks
    rounded = percentiles.clip(0, 100).round(0)
    return rounded


# ====================================================================================================
# TABLES
# ====================================================================================================

def _round_value(value, column: str):
    """
    Round a value for JSON, turning NaN into None.

    :param value: Number or text
    :param column: Column name, used to choose the precision
    :return: JSON-friendly value
    """
    if isinstance(value, (float, np.floating)):
        if np.isnan(value) or np.isinf(value):
            return None
        if column == 'gar' or column.startswith('war'):
            rounded = round(float(value), 4)
            return rounded
        rounded = round(float(value), 3 if column in ('pdo', 'ipp') or column.endswith(('_pct', '_pct_rel')) else 2)
        return rounded
    if isinstance(value, (np.integer,)):
        rounded = int(value)
        return rounded
    return value


def build_table_payload(df: pd.DataFrame, table: str, rate: str, meta: dict, include_season: bool = False,
                        extra_columns: list = ()) -> dict:
    """
    Turn a filtered totals table into the JSON-ready payload the front end draws: column definitions,
    rows (with a '_pct' list of percentiles, one per ranked column in column order), and a meta block.

    :param df: Filtered table of totals
    :param table: A key of TABLE_SPECS ('skaters', 'skaters_on_ice', 'goalies', or 'teams')
    :param rate: 'total', 'per60', 'per_game', 'per82', or 'per84'
    :param meta: Extra values echoed back to the client (the filters used)
    :param include_season: Add a season column (when seasons are not aggregated)
    :param extra_columns: Columns sent with each row but not shown as table columns (e.g. ids used for links)
    :return: {'columns': [...], 'rows': [...], 'meta': {...}}
    """
    spec = constants.TABLE_SPECS[table]
    df = add_derived_columns(df)

    stat_columns = [c for c in spec['stats'] if c in df.columns]
    count_columns = [c for c in stat_columns if c not in spec['pct_columns']]
    df = apply_rate(df, rate, count_columns)

    rankable = [c for c in stat_columns if c not in ('gp', 'gs', 'toi')]
    percentiles = add_percentiles(df, rankable, spec['lower_is_better'])

    identity = list(spec['identity'])
    if include_season:
        identity.insert(1, 'season')

    columns = [{'field': c, 'title': column_label(c, table), 'name': column_name(c, table), 'kind': 'text'} for c in identity]
    if table in constants.PLAYER_TABLES:
        for column in columns:
            if column['field'] == 'team':
                column['title'] = column['name'] = 'Team(s)'
    columns += [{'field': c, 'title': column_label(c, table), 'name': column_name(c, table),
                 'kind': 'pct' if c in spec['pct_columns'] else 'time' if c == 'toi' else 'count',
                 'ranked': c in rankable, 'lower_is_better': c in spec['lower_is_better']} for c in stat_columns]

    season_span = [c for c in ('first_season', 'last_season') if c in df.columns]
    keep = identity + stat_columns + (['player_id'] if 'player_id' in df.columns else []) + [c for c in extra_columns if c in df.columns] + season_span
    rows = []
    for index, record in df[keep].iterrows():
        row = {column: _round_value(record[column], column) for column in keep}
        row['_pct'] = [None if pd.isna(percentiles.at[index, c]) else int(percentiles.at[index, c]) for c in rankable]
        rows.append(row)

    payload = {'columns': columns, 'rows': rows, 'meta': {**meta, 'rate': rate, 'n': len(rows)}}
    return payload


def get_group_totals(rows: pd.DataFrame, table: str, rate: str) -> dict:
    """
    One totals row for a group of players: their stats are summed first, then the percentages, shares and rates are worked out
    from those sums.

    :param rows: The group's filtered totals, one row per player
    :param table: A key of TABLE_SPECS
    :param rate: 'total', 'per60', 'per_game', 'per82', or 'per84'
    :return: {column: value}, or None when the group has no players
    """
    totals = None
    if not rows.empty:
        spec = constants.TABLE_SPECS[table]
        summed = pd.DataFrame([{c: rows[c].sum() for c in rows.select_dtypes(include='number').columns}])
        summed = add_derived_columns(summed)
        stats = [c for c in spec['stats'] if c in summed.columns]
        row = apply_rate(summed, rate, [c for c in stats if c not in spec['pct_columns']]).iloc[0]
        totals = {c: _round_value(row[c], c) for c in stats}
    return totals


def get_skater_table(df: pd.DataFrame, season: str, team_scope: str = 'all', position: str = 'all',
                     situation: str = '5v5', rate: str = 'total', team_meta: pd.DataFrame = None,
                     min_gp: int = 1, *, season_end: str = None, min_toi: float = 0,
                     aggregate_seasons: bool = True, aggregate_teams: bool = True,
                     stat_type: str = 'individual', war_view: str = 'simple') -> dict:
    """
    Return the filtered skater stats table, ready to send as JSON.

    :param df: Skater totals table matching the stat type (one row per player-season-team-situation)
    :param season: First season of the range, in 'YYYY-YYYY' format
    :param team_scope: 'all', 'none', 'team:TOR', 'teams:TOR,BOS', 'division:Atlantic', or 'conference:East'
    :param position: A key of constants.POSITION_GROUPS
    :param situation: Strength situation ('5v5', '5v4', '4v5', 'all')
    :param rate: 'total', 'per60', 'per_game', 'per82', or 'per84'
    :param team_meta: Team lookup with season, team, division, conference columns
    :param min_gp: Minimum games played
    :param season_end: Last season of the range (defaults to the first season)
    :param min_toi: Minimum total time on ice in minutes
    :param aggregate_seasons: Sum the season range into one row per player
    :param aggregate_teams: Sum a player's teams into one row
    :param stat_type: 'individual', 'on_ice', or 'war' (pass the matching table as df)
    :param war_view: 'simple' or 'advanced' WAR columns (only used when the stat type is 'war')
    :return: Payload dict from build_table_payload
    """
    if stat_type not in ('individual', 'on_ice', 'war'):
        raise ValueError(f"Invalid stat type: {stat_type!r}")
    if war_view not in ('simple', 'advanced', 'all'):
        raise ValueError(f"Invalid WAR view: {war_view!r}")

    filtered = filter_players(df, season, team_scope, position, situation, team_meta, min_gp, season_end=season_end,
                              min_toi=min_toi, aggregate_seasons=aggregate_seasons, aggregate_teams=aggregate_teams)
    meta = {'season': season, 'season_end': season_end or season, 'team_scope': team_scope, 'position': position,
            'situation': situation, 'stat_type': stat_type, 'aggregate_seasons': aggregate_seasons,
            'aggregate_teams': aggregate_teams}
    table = {'individual': 'skaters', 'on_ice': 'skaters_on_ice', 'war': 'skaters_war'}[stat_type]
    if stat_type == 'war':
        meta['war_view'] = war_view
        table = {'simple': 'skaters_war', 'advanced': 'skaters_war_advanced', 'all': 'skaters_war_all'}[war_view]
    payload = build_table_payload(filtered, table, rate, meta, include_season=not aggregate_seasons)
    # A single team's table (the team page roster) also gets a totals row for each position
    if team_scope.startswith('team:'):
        defense = filtered['position_code'] == 'D'
        payload['totals'] = {'forwards': get_group_totals(filtered[~defense], table, rate),
                             'defensemen': get_group_totals(filtered[defense], table, rate)}
    return payload


def get_goalie_table(df: pd.DataFrame, season: str, team_scope: str = 'all', situation: str = '5v5',
                     rate: str = 'total', team_meta: pd.DataFrame = None, min_gp: int = 1, *,
                     season_end: str = None, min_toi: float = 0, aggregate_seasons: bool = True,
                     aggregate_teams: bool = True, stat_type: str = 'individual', war_view: str = 'simple') -> dict:
    """
    Return the filtered goalie stats table, ready to send as JSON.

    :param df: Goalie totals table (one row per goalie-season-team-situation)
    :param season: First season of the range, in 'YYYY-YYYY' format
    :param team_scope: 'all', 'none', 'team:TOR', 'teams:TOR,BOS', 'division:Atlantic', or 'conference:East'
    :param situation: Strength situation ('5v5', '5v4', '4v5', 'all')
    :param rate: 'total', 'per60', 'per_game', 'per82', or 'per84'
    :param team_meta: Team lookup with season, team, division, conference columns
    :param min_gp: Minimum games played
    :param season_end: Last season of the range (defaults to the first season)
    :param min_toi: Minimum total time on ice in minutes
    :param aggregate_seasons: Sum the season range into one row per goalie
    :param aggregate_teams: Sum a goalie's teams into one row
    :param stat_type: 'individual', 'record' or 'war' (pass the matching table as df)
    :param war_view: 'simple' or 'advanced' WAR columns (only used when the stat type is 'war')
    :return: Payload dict from build_table_payload
    """
    if stat_type not in ('individual', 'record', 'war'):
        raise ValueError(f"Invalid stat type: {stat_type!r}")
    if war_view not in ('simple', 'advanced', 'all'):
        raise ValueError(f"Invalid WAR view: {war_view!r}")

    filtered = filter_players(df, season, team_scope, 'all', situation, team_meta, min_gp, season_end=season_end,
                              min_toi=min_toi, aggregate_seasons=aggregate_seasons, aggregate_teams=aggregate_teams)
    meta = {'season': season, 'season_end': season_end or season, 'team_scope': team_scope, 'situation': situation,
            'stat_type': stat_type, 'aggregate_seasons': aggregate_seasons, 'aggregate_teams': aggregate_teams}
    table = 'goalies' if stat_type == 'individual' else 'goalies_record' if stat_type == 'record' else {'simple': 'goalies_war', 'advanced': 'goalies_war_advanced', 'all': 'goalies_war_all'}[war_view]
    if stat_type == 'war':
        meta['war_view'] = war_view
    payload = build_table_payload(filtered, table, rate, meta, include_season=not aggregate_seasons)
    if team_scope.startswith('team:'):
        payload['totals'] = {'goalies': get_group_totals(filtered, table, rate)}
    return payload


def add_team_wins(df: pd.DataFrame, standings: pd.DataFrame) -> pd.DataFrame:
    """
    Add each team-season's wins from the final standings (a 'w' column, not shown in the table; the compare dashboard starts on the teams with the most).

    :param df: Team totals table (one row per team-season-situation)
    :param standings: The standings rows (season, team, w) of the seasons in the table
    :return: Copy of the table with the wins column
    """
    if standings.empty:
        return df
    with_wins = df.merge(standings[['season', 'team', 'w']], on=['season', 'team'], how='left').fillna({'w': 0})
    return with_wins


def get_team_table(df: pd.DataFrame, season: str, team_scope: str = 'all', situation: str = '5v5',
                   rate: str = 'total', team_meta: pd.DataFrame = None, *, season_end: str = None,
                   min_toi: float = 0, aggregate_seasons: bool = True) -> dict:
    """
    Return the filtered team stats table, ready to send as JSON.

    :param df: Team totals table (one row per team-season-situation)
    :param season: First season of the range, in 'YYYY-YYYY' format
    :param team_scope: 'all', 'none', 'team:TOR', 'teams:TOR,BOS', 'division:Atlantic', or 'conference:East'
    :param situation: Strength situation ('5v5', '5v4', '4v5', 'all')
    :param rate: 'total', 'per60', 'per_game', 'per82', or 'per84'
    :param team_meta: Team lookup with season, team, division, conference columns
    :param season_end: Last season of the range (defaults to the first season)
    :param min_toi: Minimum total time on ice in minutes
    :param aggregate_seasons: Sum the season range into one row per team
    :return: Payload dict from build_table_payload
    """
    season_end = season_end or season
    if season_end < season:
        raise ValueError('The ending season is before the starting season')

    filtered = df[(df['season'] >= season) & (df['season'] <= season_end) & (df['situation'] == situation)]
    filtered = filter_by_team_scope(filtered, team_scope, team_meta)
    filtered = aggregate_rows(filtered, ['team'], aggregate_seasons)
    filtered = filtered[filtered['toi'] >= min_toi]
    meta = {'season': season, 'season_end': season_end, 'team_scope': team_scope, 'situation': situation,
            'aggregate_seasons': aggregate_seasons}
    payload = build_table_payload(filtered, 'teams', rate, meta, include_season=not aggregate_seasons, extra_columns=['w'])
    return payload


# ====================================================================================================
# PLAYER, GOALIE, AND TEAM HISTORIES
# ====================================================================================================

def _stat_columns(table: str = 'skaters') -> tuple:
    """
    Return the stat columns of a table and which of them are percentages.

    :param table: Key of TABLE_SPECS
    :return: (stat columns, percentage columns)
    """
    spec = constants.TABLE_SPECS[table]
    columns = spec['stats'], spec['pct_columns']
    return columns


def _column_defs(stats: list, pct_columns: list, table: str = None) -> list:
    """
    Describe stat columns for the front end (used by the all-seasons tables on player, goalie, and team pages).

    :param stats: Stat column names, in display order
    :param pct_columns: Which of them are percentages
    :param table: Key of TABLE_SPECS the columns belong to
    :return: [{'field', 'title', 'kind'}, ...]
    """
    column_defs = [{'field': c, 'title': column_label(c, table), 'name': column_name(c, table),
                    'kind': 'pct' if c in pct_columns else 'time' if c == 'toi' else 'count'}
                   for c in stats]
    return column_defs


def season_axis(seasons: list) -> list:
    """
    Every season from the first to the last one given, including seasons in between that are missing, so a trend chart
    can show a season a player sat out as an empty spot on the axis.

    :param seasons: Season strings ('YYYY-YYYY') the player or team has data for
    :return: The full run of consecutive seasons, oldest first
    """
    if not seasons:
        empty_axis = []
        return empty_axis
    known = constants.DATA_SEASONS
    first, last = min(seasons), max(seasons)
    axis = [s for s in known if first <= s <= last] or sorted(set(seasons))
    return axis


def _nice_step(span: float, ticks: int = 7) -> float:
    """
    A round step size (1, 2, 2.5, or 5 times a power of ten) that divides a span into about `ticks` gridlines.

    :param span: Size of the range to cover
    :param ticks: Roughly how many steps to aim for
    :return: The step size
    """
    raw = max(span, 1e-9) / ticks
    magnitude = 10 ** np.floor(np.log10(raw))
    for multiple in (1, 2, 2.5, 5, 10):
        if raw <= multiple * magnitude:
            step = float(multiple * magnitude)
            return step
    step = float(10 * magnitude)
    return step


def nice_axis_range(values, zero_based: bool = True):
    """
    A round (lower, upper) range for a chart axis that covers the given values. A handful of extreme outliers are
    left out (anything far beyond the bulk of the data), so one freak season doesn't stretch the axis for everyone;
    a chart can still extend the axis for a value that falls outside.

    :param values: Numbers the axis should cover (NaN and None are ignored)
    :param zero_based: Start counts at zero when none of them is negative (percentages use their own floor)
    :return: [lower, upper], or None if there is nothing to cover
    """
    data = np.asarray([v for v in values if v is not None and not pd.isna(v)], dtype=float)
    if data.size == 0:
        return None

    low, high = float(data.min()), float(data.max())
    # Only values far beyond the bulk count as extreme: a 69-goal season is a big year, not an outlier
    q1, q3, p_low, p_high = np.percentile(data, [25, 75, 0.1, 99.9])
    fence = 6 * (q3 - q1)
    high = min(high, max(q3 + fence, p_high))
    low = max(low, min(q1 - fence, p_low))

    if zero_based and low >= 0:
        low = 0.0
    if high <= low:
        high = low + 1
    step = _nice_step(high - low)
    axis_range = [round(float(np.floor(low / step) * step), 6), round(float(np.ceil(high / step) * step), 6)]
    return axis_range


def get_trend_ranges(df: pd.DataFrame, table: str, situation: str, rate: str) -> dict:
    """
    One consistent y-axis range per trend stat, covering every player (or team) over every season in the table, so
    any two players' trend charts for the same stat share a scale. Seasons with very few games or very little ice
    time are left out when setting the range, since their rates are extreme.

    :param df: The table's totals for every season (a player table, goalie table, or team table)
    :param table: 'skaters', 'goalies', or 'teams'
    :param situation: Strength situation the charts will show
    :param rate: 'total', 'per60', 'per_game', 'per82', or 'per84' ('per82' and 'per84' use the totals' ranges)
    :return: {stat column: [lower, upper]}
    """
    # Totals, per 82 and per 84 games all share the totals' range, so a stat's axis is the same across the three
    if rate in ('per82', 'per84'):
        rate = 'total'

    rows = df[df['situation'] == situation]
    if rows.empty:
        empty_ranges = {}
        return empty_ranges
    if table != 'teams':
        rows = collapse_teams(rows)

    rows = rows[rows['gp'] >= constants.TREND_RANGE_MIN_GP[table]]
    if table != 'teams' and not rows.empty:
        # Skip seasons with a small fraction of the usual ice time, so per-60 rates aren't set by cameo appearances
        rows = rows[rows['toi'] >= 0.25 * rows['toi'].median()]

    rows = add_derived_columns(rows)
    stats, pct_columns = _stat_columns(table)
    stats = [c for c in stats if c in rows.columns]
    rows = apply_rate(rows, rate, [c for c in stats if c not in pct_columns])

    ranges = {}
    for metric in constants.TREND_METRICS_BY_TABLE[table]:
        if metric in rows.columns:
            axis = nice_axis_range(rows[metric].tolist(), zero_based=metric not in pct_columns)
            if axis:
                ranges[metric] = axis
    return ranges


def get_player_history(df: pd.DataFrame, player_id: int, situation: str = '5v5', rate: str = 'per60',
                       table: str = 'skaters', aggregate_teams: bool = True) -> dict:
    """
    Return one skater's or goalie's stats season by season (traded players' teams combined unless aggregate_teams is False), ready to send as JSON.

    :param df: Skater totals table
    :param player_id: NHL player ID
    :param situation: Strength situation
    :param rate: 'total', 'per60', 'per_game', or 'per82'
    :param table: A key of TABLE_SPECS that has trend metrics: 'skaters', 'skaters_on_ice', 'skaters_war', 'goalies' or
        'goalies_war' (the individual, on-ice or WAR stats of a skater or goalie)
    :param aggregate_teams: Sum a traded player's teams into one row per season (False keeps one row per team)
    :return: {'player', 'position_code', 'metrics': [...], 'seasons': [{'season', 'team', 'gp', ...stats}]}, or None if not found
    """
    rows = df[(df['player_id'] == player_id) & (df['situation'] == situation)]
    if rows.empty:
        return None

    history = collapse_teams(rows) if aggregate_teams else rows
    history = add_derived_columns(history)
    stats, pct_columns = _stat_columns(table)
    stats = [c for c in stats if c in history.columns]
    history = apply_rate(history, rate, [c for c in stats if c not in pct_columns]).sort_values(['season'] + (['team_order'] if 'team_order' in history.columns else []), kind='stable')

    has_position = 'position_code' in history.columns
    columns = ['season', 'team'] + (['position_code'] if has_position else []) + stats
    seasons = [{c: _round_value(r[c], c) for c in columns} for _, r in history.iterrows()]

    # Career totals: sum the seasons first, then calculate percentages
    career = add_derived_columns(aggregate_rows(rows, ['player_id'], aggregate_seasons=True))
    career = apply_rate(career, rate, [c for c in stats if c not in pct_columns]).iloc[0]
    totals = {c: _round_value(career[c], c) for c in stats if c in career.index}
    player_history = {
        'player': history['player'].iloc[-1],
        'player_id': int(player_id),
        'position_code': history['position_code'].iloc[-1] if has_position else None,
        'metrics': [{'field': c, 'title': column_label(c, table), 'name': column_name(c, table)} for c in constants.TREND_METRICS_BY_TABLE[table] if c in stats],
        'columns': _column_defs(stats, pct_columns, table),
        'seasons': seasons,
        'totals': totals,
        'season_axis': season_axis([row['season'] for row in seasons]),
        'meta': {'situation': situation, 'rate': rate},
    }
    return player_history


def get_team_history(df: pd.DataFrame, team: str, situation: str = '5v5', rate: str = 'total') -> dict:
    """
    Return one team's stats season by season, ready to send as JSON.

    :param df: Team totals table
    :param team: Team abbreviation
    :param situation: Strength situation
    :param rate: 'total', 'per60', 'per_game', or 'per82'
    :return: {'team', 'metrics': [...], 'seasons': [{'season', 'team', ...stats}]}, or None if not found
    """
    rows = df[(df['team'] == team) & (df['situation'] == situation)]
    if rows.empty:
        return None

    history = add_derived_columns(rows)
    stats, pct_columns = _stat_columns('teams')
    stats = [c for c in stats if c in history.columns]
    history = apply_rate(history, rate, [c for c in stats if c not in pct_columns]).sort_values('season')

    columns = ['season', 'team'] + stats

    # Totals row: sum the seasons first, then calculate percentages
    career = add_derived_columns(aggregate_rows(rows, ['team'], aggregate_seasons=True))
    career = apply_rate(career, rate, [c for c in stats if c not in pct_columns]).iloc[0]
    totals = {c: _round_value(career[c], c) for c in stats if c in career.index}
    team_history = {
        'team': team,
        'metrics': [{'field': c, 'title': column_label(c, 'teams'), 'name': column_name(c, 'teams')} for c in constants.TREND_METRICS_BY_TABLE['teams'] if c in stats],
        'columns': _column_defs(stats, pct_columns, 'teams'),
        'seasons': [{c: _round_value(r[c], c) for c in columns} for _, r in history.iterrows()],
        'totals': totals,
        'season_axis': season_axis(sorted(history['season'])),
        'meta': {'situation': situation, 'rate': rate},
    }
    return team_history


def arrange_line(line_type: str, ids: list, info: dict) -> list:
    """
    Put a line's players in order the way the lineup cards do. A forward line goes left wing, center, right wing: the center is the player who takes the
    most faceoffs per game (a listed center first when tied, then the earliest in the line's usual order), and the wings go by their listed position, with
    the shooting hand only deciding between two of the same. A defense pair is the left shot, then the right shot. A power play or penalty kill unit is in
    order of ice time per game, highest first.

    :param line_type: 'F', 'D', 'PP' or 'PK'
    :param ids: The line's player IDs in their usual order
    :param info: {player_id: {'position', 'hand', 'faceoffs', 'toi'}} from read_line_player_info (players it doesn't have keep their usual order)
    :return: The player IDs in order
    """
    if not info:
        return list(ids)
    hand_order = {'L': 0, 'R': 2}
    slots = ['L', 'C', 'R']
    get = lambda player_id, key, default=None: (info.get(player_id) or {}).get(key) or default
    if line_type == 'F' and len(ids) == 3:
        center = max(enumerate(ids), key=lambda item: (get(item[1], 'faceoffs', 0), get(item[1], 'position') == 'C', -item[0]))[1]
        wings = sorted((i for i in ids if i != center),
                       key=lambda i: (slots.index(get(i, 'position')) if get(i, 'position') in slots else 1, hand_order.get(get(i, 'hand'), 1)))
        return [wings[0], center, wings[1]]
    if line_type == 'D':
        return sorted(ids, key=lambda i: hand_order.get(get(i, 'hand'), 1))
    if line_type in ('PP', 'PK'):
        return sorted(ids, key=lambda i: -get(i, 'toi', 0))
    return list(ids)


def get_lines_table(df: pd.DataFrame, season: str, team_scope: str = 'all', line_type: str = 'F',
                    situation: str = '5v5', rate: str = 'total', team_meta: pd.DataFrame = None, min_gp: int = 1, *,
                    season_end: str = None, min_toi: float = 0, aggregate_seasons: bool = True, player_info: dict = None) -> dict:
    """
    Return the on-ice stats of forward lines (trios), defense pairs, power play units (five skaters) or penalty kill
    units (four skaters), ready to send as JSON. It is the same block a single player gets in the on-ice table, summed
    over the time that exact group was on the ice together.

    :param df: Line totals table (one row per team, line, season, and situation)
    :param season: First season of the range, in 'YYYY-YYYY' format
    :param team_scope: 'all', 'none', 'team:TOR', 'teams:TOR,BOS', 'division:Atlantic', or 'conference:East'
    :param line_type: A key of LINE_TYPES: 'F' (forward lines), 'D' (defense pairs), 'PP' or 'PK'
    :param situation: The line type's situation (LINE_TYPE_SITUATIONS)
    :param rate: 'total', 'per60', 'per_game', 'per82', or 'per84'
    :param team_meta: Team lookup with season, team, division, conference columns
    :param min_gp: Minimum games on the ice together
    :param season_end: Last season of the range (defaults to the first season)
    :param min_toi: Minimum total time on ice together in minutes
    :param aggregate_seasons: Sum the season range into one row per line (a line on two teams stays two lines)
    :return: Payload dict from build_table_payload, with each row's 'player_ids' for linking
    """
    if line_type not in constants.LINE_TYPES:
        raise ValueError(f"Invalid line type: {line_type!r}")
    season_end = season_end or season
    if season_end < season:
        raise ValueError('The ending season is before the starting season')

    rows = df[(df['season'] >= season) & (df['season'] <= season_end) & (df['situation'] == situation)
              & (df['line_type'] == line_type)]
    rows = filter_by_team_scope(rows, team_scope, team_meta)

    # Up to five players (a power play unit); a pair or four-skater unit leaves the later slots empty
    players = [f'player_{number}' for number in range(1, 6) if f'player_{number}' in rows.columns]
    ids = [f'{p}_id' for p in players]
    # The same group of players is one line however they are listed, so lines are matched on their sorted ids; the names and
    # ids shown are the latest season's, in its order (forwards, then defensemen, on the special teams units)
    rows = rows.copy()
    rows['unit_key'] = rows[ids].apply(lambda r: '-'.join(str(i) for i in sorted(int(x) for x in r if pd.notna(x) and x)), axis=1)
    rows = aggregate_rows(rows, ['team', 'unit_key'], aggregate_seasons, text_columns=players + ids + ['line_type'])
    rows = rows[(rows['gp'] >= min_gp) & (rows['toi'] >= min_toi)].copy()

    # Show a line as its players' names, with the ids kept alongside so the page can link each player
    if rows.empty:
        rows['line'] = pd.Series(dtype=object)
        rows['player_ids'] = pd.Series(dtype=object)
    else:
        # The players in the order the lineup cards use (see arrange_line), joined with a dash
        lines, id_lists = [], []
        for name_values, id_values in zip(rows[players].itertuples(index=False), rows[ids].itertuples(index=False)):
            pairs = {int(i): n for i, n in zip(id_values, name_values) if pd.notna(i) and i and isinstance(n, str) and n}
            ordered = arrange_line(line_type, list(pairs), player_info)
            lines.append(' - '.join(pairs[i] for i in ordered))
            id_lists.append(ordered)
        rows['line'] = lines
        rows['player_ids'] = id_lists

    meta = {'season': season, 'season_end': season_end, 'team_scope': team_scope, 'line_type': line_type,
            'situation': situation, 'aggregate_seasons': aggregate_seasons}
    payload = build_table_payload(rows, 'lines', rate, meta, include_season=not aggregate_seasons,
                                  extra_columns=['player_ids'])
    return payload


def bio_columns(kind: str) -> list:
    """
    The columns of a kind of player's bio table.

    :param kind: 'skaters' or 'goalies'
    :return: BIO_COLUMNS for skaters; for goalies the Position column is dropped and Shoots is Catches
    """
    if kind == 'skaters':
        columns = list(constants.BIO_COLUMNS)
        return columns
    columns = [('shoots_catches', 'Catches', 'Catches', 'text') if column[0] == 'shoots_catches' else column
               for column in constants.BIO_COLUMNS if column[0] != 'position_code']
    return columns


def get_bios_table(bios: pd.DataFrame, players: pd.DataFrame, season: str, team_scope: str = 'all',
                   position: str = 'all', shoots: str = 'all', country: str = 'all', *, season_end: str = None,
                   team_meta: pd.DataFrame = None, kind: str = 'skaters', min_gp: int = 1, min_toi: float = 0) -> dict:
    """
    Return the bios of every skater (or goalie) who played in the chosen seasons (for the chosen teams and position),
    ready to send as JSON. Only players who actually played count: at least one game and some time on ice, so a goalie
    who only dressed as a backup is left out. A player's teams are joined in the order played, and age is the whole
    number of years on October 1 of the last selected season.

    :param bios: The kind's bios table (skaters_bios or goalies_bios), one row per player
    :param players: That kind's rows (all situations) with season, player_id, player, team, position_code, gp, toi
    :param season: First season of the range, in 'YYYY-YYYY' format
    :param team_scope: 'all', 'none', 'team:TOR', 'teams:TOR,BOS', 'division:Atlantic', or 'conference:East'
    :param position: A key of constants.POSITION_GROUPS
    :param shoots: 'Left', 'Right', or 'all' (the hand a skater shoots or a goalie catches with)
    :param country: A birth country code (e.g. 'CAN'), or 'all'
    :param season_end: Last season of the range (defaults to the first season)
    :param team_meta: Team lookup, required for division and conference scopes
    :param kind: 'skaters' or 'goalies'
    :param min_gp: Minimum games played over the whole range
    :param min_toi: Minimum time on ice over the whole range, in minutes
    :return: {'columns': [...], 'rows': [...], 'meta': {...}}
    """
    season_end = season_end or season
    if season_end < season:
        raise ValueError('The ending season is before the starting season')
    if shoots not in ('all', 'Left', 'Right'):
        raise ValueError(f"Invalid shoots/catches: {shoots!r}")
    if kind not in constants.BIO_KINDS:
        raise ValueError(f"Invalid kind of player: {kind!r}")

    rows = players[(players['season'] >= season) & (players['season'] <= season_end)]
    rows = rows[(rows['gp'] > 0) & (rows['toi'] > 0)]
    rows = filter_by_position(rows, position)
    rows = filter_by_team_scope(rows, team_scope, team_meta)
    rows = aggregate_rows(rows, ['player_id'], aggregate_seasons=True, aggregate_teams=True)
    rows = rows[(rows['gp'] >= min_gp) & (rows['toi'] >= min_toi)]

    merged = rows.rename(columns={'gp': 'gp_in_range'}).merge(
        bios.drop(columns=['player', 'specific_position'], errors='ignore'), on='player_id', how='left')
    if shoots != 'all':
        merged = merged[merged['shoots_catches'] == shoots]
    if country != 'all':
        merged = merged[merged['birth_country'] == country]

    # Whole years on October 1 of the last selected season (a birthday later in the year hasn't happened yet)
    reference_year = int(season_end[:4])
    born = pd.to_datetime(merged['birth_date'], errors='coerce')
    birthday_pending = (born.dt.month > 10) | ((born.dt.month == 10) & (born.dt.day > 1))
    merged['age'] = (reference_year - born.dt.year - birthday_pending.astype(int)).astype('Int64')
    if 'birth_country' in merged.columns:
        merged['birth_country'] = merged['birth_country'].map(lambda c: constants.COUNTRY_NAMES.get(c, c) if isinstance(c, str) else c)

    # Only the awards this kind of player has won get a column (the bios table has one per award, as a count of wins)
    award_fields = [field for field, _ in constants.AWARDS.values()]
    columns = [{'field': f, 'title': t, 'name': n, 'kind': k} for f, t, n, k in bio_columns(kind)
               if f not in award_fields or f in bios.columns]
    fields = [c['field'] for c in columns]
    for field in award_fields:
        if field in merged.columns:
            merged[field] = merged[field].fillna(0).astype(int)
    row_fields = fields + constants.BIO_METRIC_FIELDS + ['player_id']
    for field in row_fields:
        if field not in merged.columns:
            merged[field] = None

    records = []
    for _, record in merged[row_fields].iterrows():
        row = {}
        for field in row_fields:
            value = record[field]
            if value is None or (not isinstance(value, str) and pd.isna(value)):
                row[field] = None
            elif isinstance(value, (np.integer,)):
                row[field] = int(value)
            elif isinstance(value, (float, np.floating)):
                row[field] = int(value) if float(value).is_integer() else round(float(value), 2)
            else:
                row[field] = value if not hasattr(value, 'item') else value.item()
        records.append(row)

    payload = {'columns': columns, 'rows': records, 'meta': {
        'season': season, 'season_end': season_end, 'team_scope': team_scope, 'position': position,
        'shoots': shoots, 'country': country, 'stat_type': 'bios', 'n': len(records)}}
    return payload


def special_teams_pcts(row) -> dict:
    """
    A standings row's power play and penalty kill percentages (None for a team that has had no power play or penalty).

    :param row: A standings row with pp_goals, pp_opportunities, pp_goals_against and times_shorthanded
    :return: {'pp_pct': ..., 'pk_pct': ...}
    """
    pp = round(row.pp_goals / row.pp_opportunities, 3) if row.pp_opportunities else None
    pk = round(1 - row.pp_goals_against / row.times_shorthanded, 3) if row.times_shorthanded else None
    return {'pp_pct': pp, 'pk_pct': pk}


def get_standings_table(df: pd.DataFrame, season: str, group_by: str = 'division',
                        team_meta: pd.DataFrame = None) -> dict:
    """
    Return a season's final standings: the whole league, by conference, by division, or in the wild card format
    (each division's top three teams, then the rest of the conference ranked for the wild card spots), ordered by the
    league's own ranks.

    :param df: Standings table (one row per team-season, see build_standings_table)
    :param season: Season in 'YYYY-YYYY' format
    :param group_by: A key of STANDINGS_GROUPS
    :param team_meta: Team lookup with season, team, division, conference columns
    :return: {'columns': [...], 'rows': [...], 'meta': {...}}; every row carries its 'group', and meta lists the groups
        in order and may hold a 'note' (a view that is not available in a season is shown another way and says so)
    """
    if group_by not in constants.STANDINGS_GROUPS:
        raise ValueError(f"Invalid standings grouping: {group_by!r}")

    meta = team_meta[team_meta['season'] == season][['team', 'division', 'conference']]
    table = df[df['season'] == season].merge(meta, on='team', how='left')
    table['conference_name'] = table['conference'].map(lambda c: f"{constants.CONFERENCE_NAMES.get(c, c)} Conference")
    note = None

    # Conferences and wild cards did not exist in every season (2020-21 had no conferences, and the wild card format
    # ran 2013-14 to 2018-19 and from 2021-22); a view the season lacks falls back to the closest one
    if group_by == 'conference' and not (table['conference_rank'] > 0).any():
        note = "This season had no conferences, so teams are ranked within their usual conference by the league ranking."
    if group_by == 'wildcard' and not (table['wildcard_rank'] > 0).any():
        group_by = 'conference'
        note = "This season had no wild card format, so the standings are shown by conference."
        if not (table['conference_rank'] > 0).any():
            note += " (It had no conferences either, so teams are ranked within their usual conference by the league ranking.)"

    table['playoff_line'] = False
    if group_by == 'league':
        table['group'] = 'League'
        table['rank'] = table['league_rank']
        order = [('League',)]
    elif group_by == 'conference':
        table['group'] = table['conference_name']
        table['rank'] = table['conference_rank']
        order = [(g,) for g in sorted(table['group'].unique())]
    elif group_by == 'division':
        table['group'] = table['division'].map(lambda d: f"{d} Division")
        table['rank'] = table['division_rank']
        order = [(g,) for g in table.sort_values(['conference', 'division'])['group'].drop_duplicates()]
    else:
        # Each division's top three, then the rest of the conference by wild card rank (the first two are in)
        top = table[table['division_rank'] <= 3].copy()
        top['group'] = top['division'].map(lambda d: f"{d} Division")
        top['rank'] = top['division_rank']
        rest = table[table['wildcard_rank'] > 0].copy()
        rest['group'] = rest['conference'].map(lambda c: f"{constants.CONFERENCE_NAMES.get(c, c)} Wild Card")
        rest['rank'] = rest['wildcard_rank']
        rest['playoff_line'] = rest['rank'] == 2
        table = pd.concat([top, rest], ignore_index=True)
        order = []
        for conference in sorted(table['conference'].unique()):
            part = table[table['conference'] == conference]
            order += [(g,) for g in part[~part['group'].str.endswith('Wild Card')].sort_values('division')['group'].drop_duplicates()]
            order.append((f"{constants.CONFERENCE_NAMES.get(conference, conference)} Wild Card",))

    # A season without the league's rank (2020-21 conferences) is ranked by the league ranking inside each group
    if (table['rank'] <= 0).all():
        table['rank'] = table.groupby('group')['league_rank'].rank(method='first').astype(int)

    groups = [g[0] for g in order]
    table['group_order'] = table['group'].map({g: i for i, g in enumerate(groups)})
    table = table.sort_values(['group_order', 'rank'])

    def record(w, l, otl):
        """Format a record as 'W-L-OTL'."""
        record_text = f"{int(w)}-{int(l)}-{int(otl)}"
        return record_text

    rows = []
    for r in table.itertuples():
        games = int(r.gp)
        rows.append({
            'group': r.group, 'rank': int(r.rank), 'team': r.team, 'gp': games, 'w': int(r.w), 'l': int(r.l),
            'otl': int(r.otl), 'points': int(r.points),
            'point_pct': round(r.points / (2 * games), 3) if games else None,
            'win_pct': round(r.w / games, 3) if games else None, 'all_l': int(r.l + r.otl),
            'rw': int(r.rw), 'row': int(r.row), 'gf': int(r.gf), 'ga': int(r.ga), 'diff': int(r.gf - r.ga),
            'home': record(r.home_w, r.home_l, r.home_otl), 'away': record(r.away_w, r.away_l, r.away_otl),
            'playoff_line': bool(r.playoff_line),
            'otw': int(r.row - r.rw), 'sow': int(r.w - r.row), 'sol': int(min(r.sol, r.otl)),
            **special_teams_pcts(r),
        })
        rows[-1]['reg_points'] = 2 * int(r.rw)
        rows[-1]['ot_points'] = rows[-1]['points'] - rows[-1]['reg_points']
        rows[-1]['ol'] = int(r.otl - rows[-1]['sol'])  # the overtime-only losses

    columns = [{'field': f, 'title': t, 'name': n, 'kind': k} for f, t, n, k in constants.STANDINGS_COLUMNS]
    payload = {'columns': columns, 'rows': rows,
               'meta': {'season': season, 'group_by': group_by, 'groups': groups, 'note': note,
                        'n': len(rows)}}
    return payload


def get_team_standings_history(df: pd.DataFrame, team_meta: pd.DataFrame) -> dict:
    """
    One team's final standings in every season, newest first.

    :param df: The team's standings rows (one per season)
    :param team_meta: Team lookup with season, team, division, conference columns
    :return: {'columns': [...], 'rows': [...]}; a rank of 0 (a season without that ranking) is None
    """
    table = df.merge(team_meta[['season', 'team', 'division']], on=['season', 'team'], how='left').sort_values('season', ascending=False)
    rank = lambda value: int(value) if value and value > 0 else None
    rows = []
    for r in table.itertuples():
        games = int(r.gp)
        rows.append({
            'season': r.season, 'division': r.division if isinstance(r.division, str) else None, 'gp': games, 'w': int(r.w),
            'l': int(r.l), 'otl': int(r.otl), 'points': int(r.points),
            'point_pct': round(r.points / (2 * games), 3) if games else None, 'gf': int(r.gf), 'ga': int(r.ga), 'diff': int(r.gf - r.ga),
            'home': f"{int(r.home_w)}-{int(r.home_l)}-{int(r.home_otl)}", 'away': f"{int(r.away_w)}-{int(r.away_l)}-{int(r.away_otl)}",
            'division_rank': rank(r.division_rank), 'conference_rank': rank(r.conference_rank), 'league_rank': rank(r.league_rank),
            **special_teams_pcts(r),
        })
    columns = [{'field': f, 'title': t, 'name': n, 'kind': k} for f, t, n, k in constants.TEAM_STANDINGS_COLUMNS]
    history = {'columns': columns, 'rows': rows}
    return history


def unit_id(player_ids) -> int:
    """
    The number a shot's 'unit' column holds for a line: the CRC-32 of the line's sorted player ids joined with '-' (the collection
    project's process_data.shot_map.unit_id does the same).

    :param player_ids: The Player IDs of the line, in any order
    :return: The number
    """
    line_id = zlib.crc32('-'.join(str(i) for i in sorted(int(p) for p in player_ids)).encode())
    return line_id


def _clip_to_rink(x, y, inset: float = 0.0):
    """
    Clip points to the rink's outline pulled in by `inset` feet (a 200 by 85 foot rink with 28 foot rounded corners).

    :param x: The x coordinates of the points, in feet from centre ice
    :param y: The y coordinates of the points, in feet from the centre line
    :param inset: How far in from the boards to clip, in feet
    :return: The clipped x and y coordinates
    """
    half_length, half_width, radius = constants.RINK_HALF_LENGTH - inset, constants.RINK_HALF_WIDTH - inset, constants.RINK_CORNER_RADIUS - inset
    x = np.clip(x, -half_length, half_length)
    y = np.clip(y, -half_width, half_width)
    # Past a rounded corner: the corner's circle is centred where the straight boards end
    centre_x = np.sign(x) * (half_length - radius)
    centre_y = np.sign(y) * (half_width - radius)
    corner = (np.abs(x) > half_length - radius) & (np.abs(y) > half_width - radius)
    dx, dy = x - centre_x, y - centre_y
    distance = np.hypot(dx, dy)
    pull = np.where(corner & (distance > radius), radius / np.where(distance == 0, 1, distance), 1)
    clipped_point = centre_x + dx * pull * corner + dx * ~corner, centre_y + dy * pull * corner + dy * ~corner
    return clipped_point


def fit_to_rink(x, y):
    """
    Bring event coordinates that the tracking put outside the rink (common in the older seasons) back inside it: a point past the boards or a
    rounded corner is put a little inside the outline (RINK_INSET feet) so it sits within it, not on it. Points already inside are left alone.

    :param x: Lengthwise coordinates (-100 to 100 inside the rink)
    :param y: Widthwise coordinates (-42.5 to 42.5 inside the rink)
    :return: (x, y) as arrays
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    clipped_x, clipped_y = _clip_to_rink(x, y)
    outside = (clipped_x != x) | (clipped_y != y)
    if not outside.any():
        fitted_point = x, y
        return fitted_point
    inner_x, inner_y = _clip_to_rink(x, y, constants.RINK_INSET)
    fitted_point = np.where(outside, inner_x, x), np.where(outside, inner_y, y)
    return fitted_point


def get_shot_map(shots: pd.DataFrame, kind: str, entity: str, situation: str = 'all', side: str = 'for',
                 line_type: str = 'F', team: str = None) -> dict:
    """
    The shots on a skater's, goalie's, line's or team's shot map, ready to send as JSON. A skater's map is the shots they took, a goalie's the
    shots on goal they faced, a team's the shots its players took (or, with side 'against', the shots its opponents took) and a line's the
    shots its own players took while they were on the ice together (a forward line's forwards, never the defensemen). Locations are in the
    shooter's attacking frame, with the net at x = 89.

    :param shots: The shots of the chosen seasons (the shots table, one row per shot attempt)
    :param kind: 'skaters', 'goalies', 'lines' or 'teams'
    :param entity: The Player ID (skaters and goalies), the team abbreviation (teams) or the line's player ids joined with '-' (lines)
    :param situation: 'all', '5v5', '5v4' or '4v5' (lines use their own: 5v5 for forward lines and pairs, 5v4 power play, 4v5 penalty kill)
    :param side: 'for' or 'against' (teams only)
    :param line_type: A key of LINE_TYPES (lines only)
    :param team: The line's team (lines only)
    :return: {'columns': [...], 'shots': [[x, y, result, shooter_id, goalie_or_blocker_id, season, situation], ...], 'seasons', 'situations', 'meta'}
    """
    if kind not in constants.SHOT_KINDS:
        raise ValueError(f"Invalid kind: {kind!r}")
    if situation not in constants.SHOT_SITUATIONS:
        raise ValueError(f"Invalid situation: {situation!r}")
    if side not in ('for', 'against'):
        raise ValueError(f"Invalid side: {side!r}")

    if kind == 'skaters':
        rows = shots[shots['shooter_id'] == int(entity)]
    elif kind == 'goalies':
        # Shots faced: the shots on goal and goals (a miss or a block carries the goalie in net, but never reached them)
        rows = shots[(shots['goalie_id'] == int(entity)) & shots['result'].isin(['Goal', 'Shot'])]
        # The situation is the goalie's own team's, but each shot is tagged with the shooter's, so a goalie's 5v4 (power play) is the shooters' 4v5
        situation = {'5v4': '4v5', '4v5': '5v4'}.get(situation, situation)
    elif kind == 'teams':
        rows = shots[shots['team' if side == 'for' else 'opponent'] == entity]
    else:
        if line_type not in constants.LINE_TYPE_SITUATIONS:
            raise ValueError(f"Invalid line type: {line_type!r}")
        situation = constants.LINE_TYPE_SITUATIONS[line_type]
        rows = shots[(shots['unit'] == unit_id(entity.split('-'))) & (shots['team'] == team)]
    if situation != 'all':
        rows = rows[rows['situation'] == situation]

    seasons = sorted(rows['season'].unique())
    situations = sorted(s for s in rows['situation'].unique() if s)
    season_index = {s: i for i, s in enumerate(seasons)}
    situation_index = {s: i for i, s in enumerate(situations)}
    result_index = {r: i for i, r in enumerate(constants.SHOT_RESULTS)}
    # The player on the other end of a shot: the goalie it was on (or, for a miss, the goalie in net), or for a blocked shot the player who blocked it
    packed = []
    rink_x, rink_y = fit_to_rink(rows['x'], rows['y'])
    xgs = rows['xg'] if 'xg' in rows else [None] * len(rows)   # older databases have no xG
    for x, y, result, shooter, goalie, blocker, season, sit, xg in zip(
            rink_x, rink_y, rows['result'], rows['shooter_id'], rows['goalie_id'], rows['blocker_id'], rows['season'], rows['situation'], xgs):
        other = blocker if result == 'Block' else goalie
        packed.append([int(round(x)), int(round(y)), result_index[result], int(shooter), 0 if pd.isna(other) else int(other), season_index[season],
                       situation_index.get(sit, -1), None if xg is None or pd.isna(xg) else round(float(xg), 3)])   # a blocked shot has no xG
    counts = {r: int((rows['result'] == r).sum()) for r in constants.SHOT_RESULTS}
    shot_map = {
        'columns': ['x', 'y', 'result', 'shooter_id', 'goalie_id', 'season', 'situation', 'xg'],
        'shots': packed, 'seasons': seasons, 'situations': situations, 'results': constants.SHOT_RESULTS,
        'meta': {'kind': kind, 'entity': entity, 'situation': situation, 'side': side, 'line_type': line_type, 'n': len(packed),
                     'counts': counts, 'outside_half': int((rows['x'] < 0).sum())},
    }
    return shot_map


def get_event_map(shots: pd.DataFrame, events: pd.DataFrame, event: str, kind: str, entity: str, situation: str = 'all',
                  side: str = 'for', line_type: str = 'F', team: str = None) -> dict:
    """
    The events on a skater's, line's or team's event map, ready to send as JSON. Shots are get_shot_map's. The other events have two parts each,
    which the map can switch on and off: hits and hits taken, giveaways and takeaways, penalties and penalties drawn. A map is of the player (line
    or team) who did the thing; for hits taken and penalties drawn, of the one on the other end of it. Each is in the attacking frame of the team the
    map is of (the net being attacked at x = 89), so a hit taken is shown turned around from where the hitter's own frame has it.

    :param shots: The shots table of the chosen seasons
    :param events: The events table of the chosen seasons
    :param event: A key of EVENT_MAP_NAMES
    :param kind: 'skaters', 'goalies' (shots only), 'lines' or 'teams'
    :param entity: The Player ID, the team abbreviation or the line's player ids joined with '-'
    :param situation: 'all', '5v5', '5v4' or '4v5' (lines use their own)
    :param side: 'for' or 'against' (teams only)
    :param line_type: A key of LINE_TYPES (lines only)
    :param team: The line's team (lines only)
    :return: {'event', 'columns', 'shots', 'seasons', 'situations', 'details', 'results', 'meta'}; each row is [x, y, result, player, other player,
        season, situation, detail], where the result is the index of the part in 'results'
    """
    if event not in constants.EVENT_MAP_NAMES:
        raise ValueError(f"Invalid event: {event!r}")
    if event == 'shots':
        payload = get_shot_map(shots, kind, entity, situation, side, line_type, team)
        payload['event'] = 'shots'
        payload['details'] = []
        for row in payload['shots']:
            row.append(-1)
        return payload
    if kind == 'goalies':
        raise ValueError('Goalies only have shot maps')
    if kind not in constants.SHOT_KINDS or situation not in constants.SHOT_SITUATIONS or side not in ('for', 'against'):
        raise ValueError('Invalid kind, situation or side')
    if kind == 'lines' and line_type not in constants.LINE_TYPE_SITUATIONS:
        raise ValueError(f"Invalid line type: {line_type!r}")

    parts = constants.EVENT_MAP_PARTS[event]
    views = []
    for index, (name, _, other_end) in enumerate(parts):
        rows = events[events['event'] == name]
        if other_end:
            rows = rows[rows['other_id'].notna()]
            view = pd.DataFrame({
                'season': rows['season'], 'team': rows['opponent'], 'opponent': rows['team'], 'player': rows['other_id'], 'other': rows['player_id'],
                'x': -rows['x'], 'y': -rows['y'], 'situation': rows['other_situation'], 'unit': rows['other_unit'], 'detail': rows['detail']})
        else:
            view = pd.DataFrame({
                'season': rows['season'], 'team': rows['team'], 'opponent': rows['opponent'], 'player': rows['player_id'], 'other': rows['other_id'],
                'x': rows['x'], 'y': rows['y'], 'situation': rows['situation'], 'unit': rows['unit'], 'detail': rows['detail']})
        views.append(view.assign(result=index))
    view = pd.concat(views, ignore_index=True)

    if kind == 'skaters':
        view = view[view['player'] == int(entity)]
    elif kind == 'teams':
        view = view[view['team' if side == 'for' else 'opponent'] == entity]
    else:
        situation = constants.LINE_TYPE_SITUATIONS[line_type]
        view = view[(view['unit'] == unit_id(entity.split('-'))) & (view['team'] == team)]
    if situation != 'all':
        view = view[view['situation'] == situation]

    seasons = sorted(view['season'].unique())
    situations = sorted(s for s in view['situation'].unique() if s)
    details = sorted(d for d in view['detail'].unique() if d)
    season_index = {s: i for i, s in enumerate(seasons)}
    situation_index = {s: i for i, s in enumerate(situations)}
    detail_index = {d: i for i, d in enumerate(details)}
    rink_x, rink_y = fit_to_rink(view['x'], view['y'])
    packed = [[int(round(x)), int(round(y)), int(result), int(player), 0 if pd.isna(other) else int(other), season_index[season], situation_index.get(sit, -1),
               detail_index.get(detail, -1)]
              for x, y, result, player, other, season, sit, detail in zip(
                  rink_x, rink_y, view['result'], view['player'], view['other'], view['season'], view['situation'], view['detail'])]
    names = [part[1] for part in parts]
    event_map = {
        'event': event, 'columns': ['x', 'y', 'result', 'player_id', 'other_id', 'season', 'situation', 'detail'],
        'shots': packed, 'seasons': seasons, 'situations': situations, 'details': details, 'results': names,
        'meta': {'kind': kind, 'entity': entity, 'situation': situation, 'side': side, 'line_type': line_type, 'n': len(packed),
                      'counts': {name: int((view['result'] == i).sum()) for i, name in enumerate(names)}, 'outside_half': 0},
    }
    return event_map


def games_axis(games: pd.DataFrame) -> int:
    """
    How many games a season's trend chart spans: the games played so far, or the full 84 for an 84-game season still
    in progress, so the chart's axis doesn't stretch as the season goes on.

    :param games: A season's game table (with season and game_no columns)
    :return: Number of games for the chart's x-axis
    """
    if games.empty:
        return 0
    played = int(games['game_no'].max())
    if str(games['season'].iloc[0]) >= constants.FIRST_84_GAME_SEASON:
        game_count = max(played, 84)
        return game_count
    return played


def add_team_standing_columns(games: pd.DataFrame, team_meta: pd.DataFrame, standings: pd.DataFrame = None) -> pd.DataFrame:
    """
    Add the standings columns the team season trends chart: each game's result (win, loss, overtime or shootout loss), the points a
    game could earn (2, so a running total of them is the points available), and the league, conference and division rank of the team
    as of the end of the day it played (every team's games up to that date, ranked by points percentage, then points, then goal
    differential, which can differ from the league's own tie-breakers in the middle of the season). Only the all-situations rows have them.
    When a team's season is over, its last game takes the league's final rank from the standings, so the chart ends where the standings do.

    :param games: A season's team game table (game_teams)
    :param team_meta: Team lookup with season, team, division, conference columns
    :param standings: The season's final standings (rows with team, gp, league_rank, conference_rank, division_rank), if known
    :return: Copy of the table with win, loss, otl, points_possible, league_rank, conference_rank and division_rank columns
    """
    games = games.copy()
    if games.empty:
        return games
    pts = games['points']
    has = pts.notna()
    games['win'] = (pts == 2).astype(float).where(has)
    games['loss'] = (pts == 0).astype(float).where(has)
    games['otl'] = (pts == 1).astype(float).where(has)
    games['points_possible'] = 2.0 * has.astype(float).where(has)

    rows = games[has].sort_values(['team', 'game_no'])[['team', 'date', 'points', 'gf', 'ga']].copy()
    rows['gd'] = rows['gf'] - rows['ga']
    rows['gp'] = 1
    by_team = rows.groupby('team')
    for name, source in (('pts_cum', 'points'), ('gp_cum', 'gp'), ('gd_cum', 'gd')):
        rows[name] = by_team[source].cumsum()
    dates = sorted(rows['date'].unique())
    wide = {c: rows.pivot_table(index='date', columns='team', values=c, aggfunc='last').reindex(dates).ffill()
            for c in ('pts_cum', 'gp_cum', 'gd_cum')}
    points_total, played, diff = wide['pts_cum'], wide['gp_cum'], wide['gd_cum']
    teams = list(points_total.columns)

    def ranks_of(members: list) -> pd.DataFrame:
        """Rank the given teams each day by points percentage (ties broken by points, then goal difference)."""
        out = pd.DataFrame(np.nan, index=points_total.index, columns=members)
        for day in points_total.index:
            p = points_total.loc[day, members].to_numpy(float)
            n = played.loc[day, members].to_numpy(float)
            d = diff.loc[day, members].to_numpy(float)
            ok = ~np.isnan(n) & (n > 0)
            if not ok.any():
                continue
            pct = np.where(ok, p / (2 * np.where(ok, n, 1)), -1.0)
            order = np.lexsort((-np.nan_to_num(d), -np.nan_to_num(p), -pct))
            place = np.empty(len(members))
            place[order] = np.arange(1, len(members) + 1)
            place[~ok] = np.nan
            out.loc[day] = place
        return out

    season = str(games['season'].iloc[0])
    meta = team_meta[team_meta['season'] == season].set_index('team')
    league = ranks_of(teams)
    parts = {'league_rank': league}
    for column, key in (('conference_rank', 'conference'), ('division_rank', 'division')):
        frame = pd.DataFrame(np.nan, index=points_total.index, columns=teams)
        for _, members in meta[meta.index.isin(teams)].groupby(key):
            members = list(members.index)
            frame[members] = ranks_of(members)
        parts[column] = frame
    for column, frame in parts.items():
        long = frame.stack(future_stack=True).rename(column).reset_index()
        long.columns = ['date', 'team', column]
        games = games.merge(long, on=['date', 'team'], how='left')
        games[column] = games[column].where(games['points'].notna())
    if standings is not None and not standings.empty:
        official = standings[standings['season'] == season].set_index('team')
        done = games[games['points'].notna()].groupby('team')['game_no'].max()
        for team, last_game in done.items():
            if team not in official.index or int(official.loc[team, 'gp']) != int(last_game):
                continue
            row = (games['team'] == team) & (games['game_no'] == last_game) & games['points'].notna()
            for column in parts:
                if official.loc[team, column] > 0:
                    games.loc[row, column] = float(official.loc[team, column])
    return games


def get_game_series(games: pd.DataFrame, kind: str, ids: list, situation: str = 'all') -> dict:
    """
    The game-by-game rows of the chosen skaters, goalies or teams in one season, ready to send as JSON.

    :param games: The season's game table for the kind (game_skaters, game_goalies or game_teams)
    :param kind: 'skaters', 'goalies' or 'teams'
    :param ids: Player IDs (skaters and goalies) or team abbreviations (teams)
    :param situation: 'all', '5v5', '5v4' or '4v5'
    :return: {'fields': [...], 'entities': [{'id', 'team', 'rows': [[...], ...], 'through'}, ...], 'games': the number of games on the axis};
        'through' is the latest game the entity's current team has played while the season is still in progress (the line stops there), else None
    """
    if kind not in constants.GAME_KINDS:
        raise ValueError(f"Invalid kind: {kind!r}")
    if situation not in constants.GAME_SITUATIONS:
        raise ValueError(f"Invalid situation: {situation!r}")
    key = 'team' if kind == 'teams' else 'player_id'
    axis = games_axis(games)
    # While a season is in progress each team has played only some of the axis's games, so a line stops at its team's latest game
    team_games = games.groupby('team')['game_no'].max() if not games.empty and int(games['game_no'].max()) < axis else None
    if 'situation' in games.columns:
        games = games[games['situation'] == situation]
    skip = {'season', 'game_id', 'situation', key, 'home_road'}   # each row keeps its team, so a traded player's line can change colour at the trade
    fields = [c for c in games.columns if c not in skip]
    chosen = games[games[key].astype(str).isin([str(i) for i in ids])].sort_values('game_no')
    entities = []
    for entity_id, group in chosen.groupby(key, sort=False):
        packed = [[None if pd.isna(v) else (v if isinstance(v, str) else float(v)) for v in values] for values in group[fields].itertuples(index=False)]
        teams = list(dict.fromkeys(group['team']))
        # A traded player's line stops at the latest game of the team they are on now, not of a team they left (which may have played more games)
        through = int(team_games.get(group['team'].iloc[-1], 0)) if team_games is not None else None
        entities.append({'id': str(entity_id), 'team': '/'.join(teams) if kind != 'teams' else str(entity_id), 'rows': packed, 'through': through})
    series = {'fields': fields, 'entities': entities, 'games': axis}
    return series
