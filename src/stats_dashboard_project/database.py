# ====================================================================================================
# FUNCTIONS FOR BUILDING AND READING THE STATS DASHBOARD DATABASE
# ====================================================================================================

# Imports
import os
import sqlite3
import sys
from contextlib import contextmanager

import pandas as pd

from stats_dashboard_project.queries import constants
from stats_dashboard_project.queries.query_functions import to_fields

# Where the finished tables are read from and where the SQLite copy of them lives; a site that embeds this project points both
# at its own folders with configure()
DATABASE_NAME = os.path.join(constants.PROJECT_DIR, 'database', 'stats_dashboard_data.db')
CSV_FOLDER = constants.STATS_DASHBOARD_DATA_DIR


def configure(database_path=None, csv_folder=None):
    """
    Point the database at different locations than the project's own.

    :param database_path: The SQLite file to build and read, or None to leave it as is
    :param csv_folder: The folder of finished tables (the analytics pipeline's stats_and_dashboards_data), or None to leave it as is
    :return: None
    """
    global DATABASE_NAME, CSV_FOLDER
    if database_path:
        DATABASE_NAME = database_path
    if csv_folder:
        CSV_FOLDER = csv_folder

# SQLite table -> folder of per-season CSVs inside data/stats_dashboard_data
STATS_TABLES = {
    'skater_individual': 'skaters_individual',
    'skater_on_ice': 'skaters_on_ice',
    'skater_war': 'skaters_war',
    'goalie_war': 'goalies_war',
    'lines': 'lines',
    'goalie_stats': 'goalies',
    'goalie_record': 'goalies_record',
    'team_stats': 'teams',
}


# The big per-season tables (compressed CSVs): SQLite table -> folder, with the files named {season}_{folder}.csv.gz. Their text columns that
# can be empty are read as strings and filled with '' (not NULL), so they come back from the database as the same empty strings.
BIG_TABLES = {
    'shots': ('shots', {'Situation': 'string'}),
    'events': ('events', {'Situation': 'string', 'Other Situation': 'string', 'Detail': 'string'}),
    'game_skaters': ('game_skaters', {}),
    'game_goalies': ('game_goalies', {}),
    'game_teams': ('game_teams', {}),
}


# Each kind of player's bios: SQLite table, and the folder (and file) in the data folder
BIO_TABLES = {'skaters': ('skater_bios', 'skaters_bios'), 'goalies': ('goalie_bios', 'goalies_bios')}


def delete_stats_dashboard_tables():
    """
    Drop every table this project puts in the database (including the old combined bios table), so the import can rebuild them.

    :return: None
    """
    os.makedirs(os.path.dirname(DATABASE_NAME), exist_ok=True)
    with sqlite3.connect(DATABASE_NAME) as conn:
        for table in [*STATS_TABLES, *BIG_TABLES, 'team_meta', *(t for t, _ in BIO_TABLES.values()), 'standings', 'bios']:  # 'bios' is the old combined table
            conn.execute(f'DROP TABLE IF EXISTS {table}')


@contextmanager
def get_stats_dashboard_db():
    """
    Open the SQLite database for a with block; rows come back as sqlite3.Row, and the connection is committed and closed on exit.

    :return: A sqlite3 connection (as a context manager)
    """
    if not os.path.exists(DATABASE_NAME):
        raise RuntimeError('Stats dashboard database not found. Build it first (`flask --app app init-db` on the site).')
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.commit()
        conn.close()


def import_stats_dashboard_data(csv_folder=None):
    """
    Load the per-season stats CSVs (totals only, no rates) and the team lookup into SQLite.

    :param csv_folder: The folder of finished tables, or None to use the project's own (see configure)
    :return: None
    """
    csv_folder = csv_folder or CSV_FOLDER
    os.makedirs(os.path.dirname(DATABASE_NAME), exist_ok=True)
    with sqlite3.connect(DATABASE_NAME) as conn:
        for table, folder in STATS_TABLES.items():
            folder_path = os.path.join(csv_folder, folder)
            if not os.path.isdir(folder_path):
                print(f'Skipping {table}: no {folder} folder in the vendored data')
                continue
            files = sorted(f for f in os.listdir(folder_path) if f.endswith('.csv'))
            df = pd.concat((pd.read_csv(os.path.join(folder_path, f)) for f in files), ignore_index=True)
            # The vendored CSVs have full-name headers; the database holds the short fields the queries use
            to_fields(df, folder).to_sql(table, conn, index=False)
            conn.execute(f'CREATE INDEX idx_{table}_season_situation ON {table} (season, situation, team)')

        conn.execute('CREATE INDEX idx_skater_individual_player ON skater_individual (player_id, situation)')
        conn.execute('CREATE INDEX idx_goalie_stats_player ON goalie_stats (player_id, situation)')

        # The team -> division -> conference lookup comes from the dashboards package, not from a file
        build_team_meta().to_sql('team_meta', conn, index=False)

        for table, folder in BIO_TABLES.values():
            to_fields(pd.read_csv(os.path.join(csv_folder, folder, f'{folder}.csv')), folder).to_sql(table, conn, index=False)
            conn.execute(f'CREATE INDEX idx_{table}_player ON {table} (player_id)')

        for table, (folder, string_columns) in BIG_TABLES.items():
            folder_path = os.path.join(csv_folder, folder)
            if not os.path.isdir(folder_path):
                print(f'Skipping {table}: no {folder} folder in the vendored data')
                continue
            # One season's file at a time, so the biggest tables never sit in memory whole
            for name in sorted(f for f in os.listdir(folder_path) if f.endswith('.csv.gz')):
                frame = pd.read_csv(os.path.join(folder_path, name), dtype=string_columns)
                frame = frame.fillna({column: '' for column in string_columns})
                to_fields(frame, folder).to_sql(table, conn, index=False, if_exists='append', chunksize=50000)
            conn.execute(f'CREATE INDEX idx_{table}_season ON {table} (season)')

        standings_folder = os.path.join(csv_folder, 'standings')
        if os.path.isdir(standings_folder):
            files = sorted(f for f in os.listdir(standings_folder) if f.endswith('.csv'))
            to_fields(pd.concat((pd.read_csv(os.path.join(standings_folder, f)) for f in files), ignore_index=True),
                      'standings').to_sql('standings', conn, index=False)
            conn.execute('CREATE INDEX idx_standings_season ON standings (season)')
        else:
            print('Skipping standings: no standings folder in the vendored data')


def _share_strings(chunk):
    """
    Make every repeated text value in a chunk of rows one shared string, so a big table (a season of shots is 150,000 rows) keeps one copy of
    'Shot' or 'BOS' instead of one for every row. Missing values stay None.

    :param chunk: A DataFrame of rows read from the database
    :return: The same DataFrame
    """
    for column in chunk.columns:
        if chunk[column].dtype == object:
            chunk[column] = [sys.intern(value) if isinstance(value, str) else value for value in chunk[column]]
    return chunk


def _read_season(table, season):
    """
    One season of a big table (an empty DataFrame if the database has none of it). The rows are read in pieces, and the text in them shared,
    because reading a whole season in one go takes several times the memory of the table itself, which a small server doesn't have.

    :param table: The SQLite table to read
    :param season: Season string in 'YYYY-YYYY' format
    :return: DataFrame of the season's rows
    """
    with get_stats_dashboard_db() as conn:
        try:
            pieces = [_share_strings(piece) for piece in
                      pd.read_sql_query(f'SELECT * FROM {table} WHERE season = ?', conn, params=[season], chunksize=20000)]
            if not pieces:
                return pd.read_sql_query(f'SELECT * FROM {table} WHERE season = ?', conn, params=[season])
            return pd.concat(pieces, ignore_index=True)
        except (sqlite3.OperationalError, pd.errors.DatabaseError):
            empty_season_data = pd.DataFrame()
            return empty_season_data


def _seasons_of(table):
    """
    The seasons a big table holds, oldest first (empty if the table is not in the database).

    :param table: The SQLite table to look in
    :return: A list of season strings
    """
    with get_stats_dashboard_db() as conn:
        try:
            seasons = [row[0] for row in conn.execute(f'SELECT DISTINCT season FROM {table} ORDER BY season')]
            return seasons
        except sqlite3.OperationalError:
            empty_seasons = []
            return empty_seasons


def read_season_shots(season):
    """
    One season's shot attempts (one row per shot). Read from the database every time, nothing is kept between requests.

    :param season: Season string in 'YYYY-YYYY' format
    :return: DataFrame with the shots table's fields (empty if there are no shots for the season)
    """
    shots = _read_season('shots', season)
    return shots


def read_shots(season_start, season_end):
    """
    Every shot attempt of a range of seasons.

    :param season_start: First season of the range, in 'YYYY-YYYY' format
    :param season_end: Last season of the range
    :return: DataFrame of shots (empty if no season in the range has shots)
    """
    frames = [read_season_shots(s) for s in shot_seasons() if season_start <= s <= season_end]
    frames = [f for f in frames if not f.empty]
    shots = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    return shots


def shot_seasons():
    """
    The seasons that have shots, oldest first.

    :return: A list of season strings
    """
    seasons = _seasons_of('shots')
    return seasons


def read_season_events(season):
    """
    One season's hits, giveaways, takeaways and penalties.

    :param season: Season string in 'YYYY-YYYY' format
    :return: DataFrame with the events table's fields (empty if there are no events for the season)
    """
    events = _read_season('events', season)
    return events


def read_events(season_start, season_end):
    """
    Every hit, giveaway, takeaway and penalty of a range of seasons.

    :param season_start: First season of the range, in 'YYYY-YYYY' format
    :param season_end: Last season of the range
    :return: DataFrame of events (empty if none of the seasons has any)
    """
    frames = [read_season_events(s) for s in shot_seasons() if season_start <= s <= season_end]
    frames = [f for f in frames if not f.empty]
    events = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    return events


def read_game_table(season, kind):
    """
    One season's game-by-game table.

    :param season: Season string in 'YYYY-YYYY' format
    :param kind: 'skaters', 'goalies' or 'teams'
    :return: DataFrame with the game table's fields (empty if there is none for the season)
    """
    games = _read_season(f'game_{kind}', season)
    return games


def game_seasons():
    """
    The seasons that have game-by-game tables, oldest first.

    :return: A list of season strings
    """
    seasons = _seasons_of('game_teams')
    return seasons


def read_player_names():
    """
    Every skater's and goalie's name by Player ID (the name they had in their latest season).

    :return: {player_id: name}
    """
    names = {}
    with get_stats_dashboard_db() as conn:
        for table in ('skater_individual', 'goalie_stats'):
            rows = conn.execute(f'SELECT player_id, player, MAX(season) FROM {table} GROUP BY player_id').fetchall()
            names.update({int(row['player_id']): row['player'] for row in rows})
    return names


def read_stats_range(table, season_start, season_end, situation=None):
    """
    Read a range of seasons of a stats table (optionally one situation) into a DataFrame.

    :param table: A key of STATS_TABLES
    :param season_start: First season of the range, in 'YYYY-YYYY' format
    :param season_end: Last season of the range
    :param situation: Situation to keep, or None for every situation
    :return: DataFrame of totals
    """
    if table not in STATS_TABLES:
        raise ValueError(f'Unknown stats table: {table!r}')

    query = f'SELECT * FROM {table} WHERE season >= ? AND season <= ?'
    params = [season_start, season_end]
    if situation is not None:
        query += ' AND situation = ?'
        params.append(situation)

    with get_stats_dashboard_db() as conn:
        stats = pd.read_sql_query(query, conn, params=params)
        return stats


def build_team_meta() -> pd.DataFrame:
    """
    Build the team lookup, one row per team per season (a team's division and conference depend on the season, because of realignment).

    :return: DataFrame with columns season, team, division, conference
    """
    usual_conference = {team: conf for _, _, divs in constants.TEAM_ERAS for conf, teams in divs.values() if conf for team in teams}

    rows = []
    for first_year, last_year, divisions in constants.TEAM_ERAS:
        for year in range(first_year, last_year + 1):
            season = f"{year}-{year + 1}"
            if season not in constants.DATA_SEASONS:
                continue
            for division, (conference, teams) in divisions.items():
                for team in teams:
                    rows.append((season, team, division, conference or usual_conference[team]))

    team_meta = pd.DataFrame(rows, columns=['season', 'team', 'division', 'conference'])
    return team_meta


def read_team_meta():
    """
    The team lookup (division and conference of every team in every season) from the database.

    :return: DataFrame with columns season, team, division, conference
    """
    with get_stats_dashboard_db() as conn:
        team_meta = pd.read_sql_query('SELECT season, team, division, conference FROM team_meta', conn)
        return team_meta


def read_player_rows(player_id, situation, table='skater_individual'):
    """
    Read every season of one skater's or goalie's rows for a situation.

    :param player_id: NHL player ID
    :param situation: Situation to keep
    :param table: 'skater_individual', 'skater_on_ice', 'skater_war', 'goalie_stats' or 'goalie_war'
    :return: DataFrame of totals (empty if the player is unknown)
    """
    if table not in ('skater_individual', 'skater_on_ice', 'skater_war', 'goalie_stats', 'goalie_record', 'goalie_war'):
        raise ValueError(f'Unknown player table: {table!r}')

    with get_stats_dashboard_db() as conn:
        player_rows = pd.read_sql_query(f'SELECT * FROM {table} WHERE player_id = ? AND situation = ?',
                                        conn, params=[player_id, situation])
        return player_rows


def read_team_rows(team, situation):
    """
    Read every season of one team's rows for a situation.

    :param team: Team abbreviation
    :param situation: Situation to keep
    :return: DataFrame of totals (empty if the team is unknown)
    """
    with get_stats_dashboard_db() as conn:
        team_rows = pd.read_sql_query('SELECT * FROM team_stats WHERE team = ? AND situation = ?',
                                      conn, params=[team, situation])
        return team_rows


def read_team_standings(team):
    """
    Every season's final standings row for one team.

    :param team: Team abbreviation
    :return: DataFrame of standings rows, oldest season first
    """
    with get_stats_dashboard_db() as conn:
        standings = pd.read_sql_query('SELECT * FROM standings WHERE team = ? ORDER BY season', conn, params=[team])
        return standings


def read_standings_range(season_start, season_end):
    """
    The final standings (one row per team and season) from one season to another.

    :param season_start: First season of the range, in 'YYYY-YYYY' format
    :param season_end: Last season of the range
    :return: DataFrame of standings rows
    """
    with get_stats_dashboard_db() as conn:
        standings = pd.read_sql_query('SELECT * FROM standings WHERE season >= ? AND season <= ?', conn, params=[season_start, season_end])
        return standings


def read_standings(season):
    """
    One season's final standings (one row per team).

    :param season: Season string in 'YYYY-YYYY' format
    :return: DataFrame of standings rows
    """
    with get_stats_dashboard_db() as conn:
        standings = pd.read_sql_query('SELECT * FROM standings WHERE season = ?', conn, params=[season])
        return standings


def read_bios(kind):
    """
    Every skater's or goalie's bio (one row per player).

    :param kind: 'skaters' or 'goalies'
    :return: DataFrame of bios
    """
    with get_stats_dashboard_db() as conn:
        bios = pd.read_sql_query(f'SELECT * FROM {BIO_TABLES[kind][0]}', conn)
        return bios


def read_bio(player_id, kind):
    """
    One player's bio as a dict of fields, or None if there is none.

    :param player_id: NHL player ID
    :param kind: 'skaters' or 'goalies'
    :return: A dict of the player's bio fields, or None
    """
    with get_stats_dashboard_db() as conn:
        rows = pd.read_sql_query(f'SELECT * FROM {BIO_TABLES[kind][0]} WHERE player_id = ?', conn, params=[player_id])
    bio = None if rows.empty else rows.iloc[0].to_dict()
    return bio


def read_bio_players(season_start, season_end, kind):
    """
    Every skater (or goalie) who played in a range of seasons (all situations, one row per player-team-season).

    :param season_start: First season of the range, in 'YYYY-YYYY' format
    :param season_end: Last season of the range
    :param kind: 'skaters' or 'goalies'
    :return: DataFrame with season, player_id, player, team, position_code, gp, toi, and team_order (the order a
        player played for their teams that season, when the table has it)
    """
    table = 'skater_individual' if kind == 'skaters' else 'goalie_stats'
    with get_stats_dashboard_db() as conn:
        frame = pd.read_sql_query(
            f"SELECT * FROM {table} WHERE season >= ? AND season <= ? AND situation = 'all'",
            conn, params=[season_start, season_end])

    columns = ['season', 'player_id', 'player', 'team', 'position_code', 'gp', 'toi', 'team_order']
    players = frame[[c for c in columns if c in frame.columns]]
    return players


def read_line_player_info(season_start, season_end):
    """
    What puts a line's players in order (as on the lineup cards): each skater's listed position, shooting hand, faceoffs per game and ice time
    per game over a range of seasons (the position is from the latest season in the range).

    :param season_start: First season of the range, in 'YYYY-YYYY' format
    :param season_end: Last season of the range
    :return: {player_id: {'position': 'L', 'C', 'R' or 'D', 'hand': 'L', 'R' or None, 'faceoffs': per game, 'toi': per game}}
    """
    codes = {'LW': 'L', 'C': 'C', 'RW': 'R', 'D': 'D'}
    info = {}
    with get_stats_dashboard_db() as conn:
        try:
            rows = conn.execute(
                "SELECT player_id, season, position_code, gp, toi, faceoff_wins, faceoff_losses FROM skater_individual "
                "WHERE situation = 'all' AND season >= ? AND season <= ? ORDER BY season", [season_start, season_end]).fetchall()
            hands = dict(conn.execute('SELECT player_id, shoots_catches FROM skater_bios').fetchall())
        except sqlite3.OperationalError:
            return info
    totals = {}
    for player_id, season, position, gp, toi, wins, losses in rows:
        total = totals.setdefault(player_id, {'gp': 0, 'toi': 0, 'faceoffs': 0, 'position': None})
        total['gp'] += gp or 0
        total['toi'] += toi or 0
        total['faceoffs'] += (wins or 0) + (losses or 0)
        total['position'] = codes.get(position, total['position'])   # rows run oldest first, so the latest season's position is kept
    for player_id, total in totals.items():
        games = total['gp'] or 1
        info[player_id] = {'position': total['position'], 'hand': {'Left': 'L', 'Right': 'R'}.get(hands.get(player_id)),
                           'faceoffs': total['faceoffs'] / games, 'toi': total['toi'] / games}
    return info
