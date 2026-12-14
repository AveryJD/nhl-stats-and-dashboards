# ====================================================================================================
# GET PROJECT FILE LOCATION
# ====================================================================================================

# Imports
import os


def find_project_dir(start_dir: str) -> str:
    """
    Traverse upward until a directory containing 'data' is found.

    :param start_dir: Directory where the search starts
    :return: Project root directory
    """

    while True:
        potential_data_dir = os.path.join(start_dir, "data")

        if os.path.exists(potential_data_dir):
            return start_dir

        parent = os.path.dirname(start_dir)

        if parent == start_dir:
            raise FileNotFoundError('Could not find "data" folder')

        start_dir = parent


# Directory of the current file
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

# Root project directory
PROJECT_DIR = find_project_dir(CURRENT_DIR)

# Data directories
DATA_DIR = os.path.join(PROJECT_DIR, "data")


# The analytics pipeline's clean export of everything this project reads. This project keeps its own copy of it in
# data/stats_and_dashboards_data (refresh it by copying the analytics pipeline's folder over); set the
# STATS_DASHBOARD_DATA_DIR environment variable to read from somewhere else
STATS_DASHBOARD_DATA_DIR = os.environ.get(
    "STATS_DASHBOARD_DATA_DIR",
    os.path.join(DATA_DIR, "stats_and_dashboards_data"),
)


# ====================================================================================================
# SEASONS, SITUATIONS, AND POSITIONS
# ====================================================================================================

# Seasons available in the data (2009-2010 through 2026-2027). Add the next season here (and to the last era in
# team_meta.ERAS) when its data arrives.
DATA_SEASONS = [f"{year}-{year + 1}" for year in range(2009, 2027)]

# The season the league moved from 82 to 84 games
FIRST_84_GAME_SEASON = "2026-2027"


# Each position filter and the position codes it groups. The codes are stored in the data
# and grouped only at query time.
POSITION_GROUPS = {
    "all": ["C", "LW", "RW", "D", "F"],
    "forward": ["C", "LW", "RW", "F"],
    "center": ["C"],
    "winger": ["LW", "RW"],
    "left_wing": ["LW"],
    "right_wing": ["RW"],
    "defenseman": ["D"],
    "goalie": ["G"],
}

# Rate options: how a total is turned into a rate at query time
RATES = ["total", "per60", "per_game", "per82", "per84"]


# ====================================================================================================
# TEAM COLOURS (FOR THE DASHBOARDS' CHART LINES)
# ====================================================================================================

# Each team's (primary, secondary) colours as RGB
TEAM_COLORS = {
    'ANA': ((252, 76, 2), (185, 151, 91)),
    'ARI': ((140, 38, 51), (21, 71, 52)),
    'ATL': ((4, 30, 66), (184, 97, 37)),
    'BOS': ((252, 181, 20), (17, 17, 17)),
    'BUF': ((0, 48, 135), (255, 184, 28)),
    'CAR': ((206, 17, 38), (0, 0, 0)),
    'CBJ': ((0, 38, 84), (206, 17, 38)),
    'CGY': ((210, 0, 28), (250, 175, 25)),
    'CHI': ((207, 10, 44), (0, 0, 0)),
    'COL': ((111, 38, 61), (35, 97, 146)),
    'DAL': ((0, 104, 71), (143, 143, 140)),
    'DET': ((206, 17, 38), (0, 0, 0)),
    'EDM': ((252, 76, 0), (4, 30, 66)),
    'FLA': ((200, 16, 46), (4, 30, 66)),
    'LAK': ((162, 170, 173), (17, 17, 17)),
    'MIN': ((2, 73, 48), (175, 35, 36)),
    'MTL': ((175, 30, 45), (25, 33, 104)),
    'NJD': ((206, 17, 38), (0, 0, 0)),
    'NSH': ((255, 184, 28), (4, 30, 66)),
    'NYI': ((244, 125, 48), (0, 83, 155)),
    'NYR': ((0, 56, 168), (206, 17, 38)),
    'OTT': ((218, 26, 50), (0, 0, 0)),
    'PHI': ((247, 73, 2), (0, 0, 0)),
    'PHX': ((140, 38, 51), (21, 71, 52)),
    'PIT': ((252, 181, 20), (0, 0, 0)),
    'SEA': ((153, 217, 217), (0, 22, 40)),
    'SJS': ((0, 109, 117), (0, 0, 0)),
    'STL': ((0, 47, 135), (252, 181, 20)),
    'TBL': ((0, 40, 104), (0, 0, 0)),
    'TOR': ((0, 32, 91), (0, 0, 0)),
    'UTA': ((105, 179, 231), (0, 0, 0)),
    'VAN': ((0, 32, 91), (0, 132, 61)),
    'VGK': ((185, 151, 91), (51, 63, 72)),
    'WPG': ((4, 30, 66), (172, 22, 44)),
    'WSH': ((4, 30, 66), (200, 16, 46)),
}


# ====================================================================================================
# TEAM NAMES
# ====================================================================================================

# Every team abbreviation the data uses and its full name
TEAM_NAMES = {
    'ANA': 'Anaheim Ducks',         'BOS': 'Boston Bruins',         'BUF': 'Buffalo Sabres',        'CGY': 'Calgary Flames',
    'CAR': 'Carolina Hurricanes',   'CHI': 'Chicago Blackhawks',    'COL': 'Colorado Avalanche',    'CBJ': 'Columbus Blue Jackets',
    'DAL': 'Dallas Stars',          'DET': 'Detroit Red Wings',     'EDM': 'Edmonton Oilers',       'FLA': 'Florida Panthers',
    'LAK': 'Los Angeles Kings',     'MIN': 'Minnesota Wild',        'MTL': 'Montreal Canadiens',    'NSH': 'Nashville Predators',
    'NJD': 'New Jersey Devils',     'NYI': 'New York Islanders',    'NYR': 'New York Rangers',      'OTT': 'Ottawa Senators',
    'PHI': 'Philadelphia Flyers',   'PIT': 'Pittsburgh Penguins',   'SJS': 'San Jose Sharks',       'SEA': 'Seattle Kraken',
    'STL': 'St. Louis Blues',       'TBL': 'Tampa Bay Lightning',   'TOR': 'Toronto Maple Leafs',   'VAN': 'Vancouver Canucks',
    'UTA': 'Utah Mammoth',          'VGK': 'Vegas Golden Knights',  'WSH': 'Washington Capitals',   'WPG': 'Winnipeg Jets',
    'ARI': 'Arizona Coyotes',       'PHX': 'Phoenix Coyotes',       'ATL': 'Atlanta Thrashers',
    'WIN': 'Winnipeg Jets (1972–96)', 'QUE': 'Quebec Nordiques', 'HFD': 'Hartford Whalers', 'MNS': 'Minnesota North Stars',
}


# ====================================================================================================
# TEAM -> DIVISION -> CONFERENCE ERAS (THE TEAM LOOKUP IS BUILT FROM THESE IN database.py)
# ====================================================================================================

# Each era is (first start-year, last start-year, {division: (conference, [teams])}). Realignment means
# a team's division and conference depend on the season, so the lookup is built one row per team-season.
TEAM_ERAS = [
    (2009, 2010, {
        'Atlantic': ('East', ['NJD', 'NYI', 'NYR', 'PHI', 'PIT']),
        'Northeast': ('East', ['BOS', 'BUF', 'MTL', 'OTT', 'TOR']),
        'Southeast': ('East', ['ATL', 'CAR', 'FLA', 'TBL', 'WSH']),
        'Central': ('West', ['CHI', 'CBJ', 'DET', 'NSH', 'STL']),
        'Northwest': ('West', ['CGY', 'COL', 'EDM', 'MIN', 'VAN']),
        'Pacific': ('West', ['ANA', 'DAL', 'LAK', 'PHX', 'SJS']),
    }),
    (2011, 2012, {
        'Atlantic': ('East', ['NJD', 'NYI', 'NYR', 'PHI', 'PIT']),
        'Northeast': ('East', ['BOS', 'BUF', 'MTL', 'OTT', 'TOR']),
        'Southeast': ('East', ['WPG', 'CAR', 'FLA', 'TBL', 'WSH']),
        'Central': ('West', ['CHI', 'CBJ', 'DET', 'NSH', 'STL']),
        'Northwest': ('West', ['CGY', 'COL', 'EDM', 'MIN', 'VAN']),
        'Pacific': ('West', ['ANA', 'DAL', 'LAK', 'PHX', 'SJS']),
    }),
    (2013, 2013, {
        'Atlantic': ('East', ['BOS', 'BUF', 'DET', 'FLA', 'MTL', 'OTT', 'TBL', 'TOR']),
        'Metropolitan': ('East', ['CAR', 'CBJ', 'NJD', 'NYI', 'NYR', 'PHI', 'PIT', 'WSH']),
        'Central': ('West', ['CHI', 'COL', 'DAL', 'MIN', 'NSH', 'STL', 'WPG']),
        'Pacific': ('West', ['ANA', 'PHX', 'CGY', 'EDM', 'LAK', 'SJS', 'VAN']),
    }),
    (2014, 2016, {
        'Atlantic': ('East', ['BOS', 'BUF', 'DET', 'FLA', 'MTL', 'OTT', 'TBL', 'TOR']),
        'Metropolitan': ('East', ['CAR', 'CBJ', 'NJD', 'NYI', 'NYR', 'PHI', 'PIT', 'WSH']),
        'Central': ('West', ['CHI', 'COL', 'DAL', 'MIN', 'NSH', 'STL', 'WPG']),
        'Pacific': ('West', ['ANA', 'ARI', 'CGY', 'EDM', 'LAK', 'SJS', 'VAN']),
    }),
    (2017, 2019, {
        'Atlantic': ('East', ['BOS', 'BUF', 'DET', 'FLA', 'MTL', 'OTT', 'TBL', 'TOR']),
        'Metropolitan': ('East', ['CAR', 'CBJ', 'NJD', 'NYI', 'NYR', 'PHI', 'PIT', 'WSH']),
        'Central': ('West', ['CHI', 'COL', 'DAL', 'MIN', 'NSH', 'STL', 'WPG']),
        'Pacific': ('West', ['ANA', 'ARI', 'CGY', 'EDM', 'LAK', 'SJS', 'VAN', 'VGK']),
    }),
    # 2020-21 was a one-off realignment with no conferences, so conference is None here and filled in
    # from each team's usual conference (see build_team_meta in database.py)
    (2020, 2020, {
        'East': (None, ['BOS', 'BUF', 'NJD', 'NYI', 'NYR', 'PHI', 'PIT', 'WSH']),
        'Central': (None, ['CAR', 'FLA', 'TBL', 'DET', 'CHI', 'CBJ', 'DAL', 'NSH']),
        'North': (None, ['MTL', 'OTT', 'TOR', 'CGY', 'EDM', 'VAN', 'WPG']),
        'West': (None, ['ANA', 'ARI', 'COL', 'LAK', 'MIN', 'SJS', 'STL', 'VGK']),
    }),
    (2021, 2023, {
        'Atlantic': ('East', ['BOS', 'BUF', 'DET', 'FLA', 'MTL', 'OTT', 'TBL', 'TOR']),
        'Metropolitan': ('East', ['CAR', 'CBJ', 'NJD', 'NYI', 'NYR', 'PHI', 'PIT', 'WSH']),
        'Central': ('West', ['CHI', 'COL', 'DAL', 'MIN', 'NSH', 'STL', 'WPG']),
        'Pacific': ('West', ['ANA', 'ARI', 'CGY', 'EDM', 'LAK', 'SEA', 'SJS', 'VAN', 'VGK']),
    }),
    (2024, 2026, {
        'Atlantic': ('East', ['BOS', 'BUF', 'DET', 'FLA', 'MTL', 'OTT', 'TBL', 'TOR']),
        'Metropolitan': ('East', ['CAR', 'CBJ', 'NJD', 'NYI', 'NYR', 'PHI', 'PIT', 'WSH']),
        'Central': ('West', ['CHI', 'COL', 'DAL', 'MIN', 'NSH', 'STL', 'UTA', 'WPG']),
        'Pacific': ('West', ['ANA', 'CGY', 'EDM', 'LAK', 'SEA', 'SJS', 'VAN', 'VGK']),
    }),
]


# ====================================================================================================
# COLUMN TITLES: THE SHORT HEADINGS AND THE FULL STAT NAMES EVERY TABLE CAN SHOW
#
# Every stats table has a choice of abbreviated column headings (COLUMN_LABELS, e.g. 'xGF') or full names (COLUMN_NAMES,
# e.g. 'Expected Goals For'). The CSVs only hold the short snake_case column names, so both sets live here with the
# builders: change a heading or a full name here and every table (and its tooltip) follows. A column missing from
# COLUMN_LABELS falls back to its name in capitals, and one missing from COLUMN_NAMES falls back to its abbreviation.
# ====================================================================================================

# Headings of the advanced WAR table's columns
WAR_STATE_LABELS = {'5v5': '5v5', '5v4': '5v4', '4v5': '4v5', 'oes': 'Other ES', 'opp': 'Other PP', 'opk': 'Other PK'}
WAR_COLUMN_LABELS = {}  # abbreviated: Offensive -> Off, Defensive -> Def, Finishing -> Fin, Penalties -> Pen
WAR_COLUMN_NAMES = {}  # full names
for _state, _label in WAR_STATE_LABELS.items():
    for _code, _abbreviation, _word in (('off', 'Off', 'Offensive'), ('def', 'Def', 'Defensive'),
                                        ('fin', 'Fin', 'Finishing'), ('pen', 'Pen', 'Penalties')):
        WAR_COLUMN_LABELS[f'war_{_code}_{_state}'] = f'{_label} {_abbreviation} WAR'
        WAR_COLUMN_NAMES[f'war_{_code}_{_state}'] = f'{_label} {_word} WAR'

# Column headings; anything missing falls back to the upper-cased column name (see column_label)
COLUMN_LABELS = {
    'player': 'Player', 'team': 'Team', 'position_code': 'Pos', 'gp': 'GP', 'gs': 'GS', 'toi': 'TOI', 'line': 'Line',
    'assists': 'A', 'assists_primary': 'A1', 'assists_secondary': 'A2', 'primary_points': 'P1',
    'goals': 'G', 'points': 'P', 'ipp': 'IPP', 'shots': 'S', 'sh_pct': 'SH%', 'fo_pct': 'FO%', 'xg': 'xG', 'cf': 'CF',
    'ff': 'FF', 'hds': 'HDS', 'mds': 'MDS', 'lds': 'LDS', 'rush_attempts': 'Rush SF', 'rebounds_created': 'Reb SF',
    'rebound_shots': 'Reb S', 'rush_goals': 'Rush GF', 'rebound_goals': 'Reb GF', 'gax': 'GAx', 'ld_xg_against': 'LD xGA', 'md_xg_against': 'MD xGA', 'hd_xg_against': 'HD xGA',
    'rebound_xg_against': 'Reb xGA', 'rebound_goals_against': 'Reb GA', 'rush_xg_against': 'Rush xGA', 'rush_goals_against': 'Rush GA',
    'blocks': 'Blk', 'hits': 'Ht', 'faceoff_wins': 'FOW', 'faceoff_losses': 'FOL', 'hits_taken': 'Ht Tk',
    'giveaways': 'Give', 'takeaways': 'Take', 'penalties_taken': 'Pen', 'penalties_drawn': 'Pen D', 'pim': 'PIM', 'pim_drawn': 'PIM D',
    'sv_pct': 'SV%', 'gsax': 'GSAx', 'xg_against': 'xGA', 'shots_against': 'SA', 'saves': 'SV',
    'goals_against': 'GA', 'w': 'W', 'rw': 'RW', 'otw': 'OTW', 'sow': 'SOW', 'l': 'L', 'ol': 'OTL', 'sol': 'SOL', 'otl': 'OTL/SOL', 'all_l': 'AL', 'pts': 'PTS', 'pts_pct': 'P%', 'win_pct': 'W%', 'so': 'SO',
    'hd_sv_pct': 'HDSV%', 'md_sv_pct': 'MDSV%', 'ld_sv_pct': 'LDSV%',
    'hd_shots_against': 'HDSA', 'hd_saves': 'HDSV', 'hd_goals_against': 'HDGA',
    'md_shots_against': 'MDSA', 'md_saves': 'MDSV', 'md_goals_against': 'MDGA',
    'ld_shots_against': 'LDSA', 'ld_saves': 'LDSV', 'ld_goals_against': 'LDGA',
    'xgf': 'xGF', 'xga': 'xGA', 'xgf_pct': 'xGF%',
    'mdgf': 'MDGF', 'mdga': 'MDGA', 'ldgf': 'LDGF', 'ldga': 'LDGA',
    'rebound_attempts_against': 'Reb SA', 'rush_attempts_against': 'Rush SA', 'pdo': 'PDO', 'oz_starts': 'OZS', 'nz_starts': 'NZS',
    'dz_starts': 'DZS', 'ozs_pct': 'OZS%', 'nzs_pct': 'NZS%', 'dzs_pct': 'DZS%', 'gar': 'Total GAR', 'war': 'Total WAR', 'war_es_offense': 'ES Off WAR',
    'war_es_defense': 'ES Def WAR', 'war_pp_offense': 'PP Off WAR', 'war_pp_defense': 'PP Def WAR',
    'war_pk_offense': 'PK Off WAR', 'war_pk_defense': 'PK Def WAR',
    'war_finishing': 'Total Fin WAR', 'war_penalties': 'Total Pen WAR',
    'war_es': 'ES WAR', 'war_pk': 'PK WAR', 'war_pp': 'PP WAR',
    **WAR_COLUMN_LABELS,
    'war_5v5': '5v5 WAR', 'war_4v5': '4v5 WAR', 'war_5v4': '5v4 WAR', 'war_oes': 'Other ES WAR',
    'war_opk': 'Other PK WAR', 'war_opp': 'Other PP WAR', 'sogf': 'SF', 'soga': 'SA', 'sogf_pct': 'SF%', 'season': 'Season',
}


# Full names for the column headings, shown as a tooltip when hovering a heading. Anything missing falls back to the heading.
COLUMN_NAMES = {
    # Identity
    'player': 'Player', 'team': 'Team', 'position_code': 'Position', 'season': 'Season', 'line': 'Line',
    # Shared
    'gp': 'Games Played', 'gs': 'Games Started', 'toi': 'Time on Ice', 'points': 'Points',
    # Individual skater
    'goals': 'Goals', 'assists': 'Assists', 'assists_primary': 'Primary Assists',
    'assists_secondary': 'Secondary Assists', 'primary_points': 'Primary Points', 'ipp': 'Individual Point Percentage',
    'shots': 'Shots', 'sh_pct': 'Shooting Percentage', 'rush_attempts': 'Rush Shots For', 'rebounds_created': 'Rebound Shots For',
    'blocks': 'Shots Blocked', 'faceoff_wins': 'Faceoff Wins', 'faceoff_losses': 'Faceoff Losses',
    'fo_pct': 'Faceoff Win Percentage', 'hits': 'Hits Given', 'hits_taken': 'Hits Taken', 'giveaways': 'Giveaways',
    'takeaways': 'Takeaways', 'penalties_drawn': 'Penalties Drawn', 'penalties_taken': 'Penalties Taken',
    'pim': 'Penalty Minutes', 'pim_drawn': 'Penalty Minutes Drawn',
    # On-ice and team
    'oz_starts': 'Offensive Zone Starts', 'nz_starts': 'Neutral Zone Starts', 'dz_starts': 'Defensive Zone Starts',
    'ozs_pct': 'Offensive Zone Start Percentage', 'nzs_pct': 'Neutral Zone Start Percentage',
    'dzs_pct': 'Defensive Zone Start Percentage',
    'cf': 'Corsi For', 'ca': 'Corsi Against', 'cf_pct': 'Corsi Share',
    'ff': 'Fenwick For', 'fa': 'Fenwick Against', 'ff_pct': 'Fenwick Share',
    'sf': 'Shots For', 'sa': 'Shots Against', 'sf_pct': 'Shot Share',
    'sogf': 'Shots For', 'soga': 'Shots Against', 'sogf_pct': 'Shot Share',
    'gf': 'Goals For', 'ga': 'Goals Against', 'gf_pct': 'Goal Share',
    'xgf': 'Expected Goals For', 'xga': 'Expected Goals Against', 'xgf_pct': 'Expected Goal Share',
    'hdgf': 'High-Danger Goals For', 'hdga': 'High-Danger Goals Against',
    'mdgf': 'Medium-Danger Goals For', 'mdga': 'Medium-Danger Goals Against',
    'ldgf': 'Low-Danger Goals For', 'ldga': 'Low-Danger Goals Against',
    'hdsf': 'High-Danger Shots For', 'hdsa': 'High-Danger Shots Against', 'hdsf_pct': 'High-Danger Shot Share',
    'mdsf': 'Medium-Danger Shots For', 'mdsa': 'Medium-Danger Shots Against',
    'mdsf_pct': 'Medium-Danger Shot Share',
    'ldsf': 'Low-Danger Shots For', 'ldsa': 'Low-Danger Shots Against', 'ldsf_pct': 'Low-Danger Shot Share',
    'sv_pct': 'Save Percentage', 'pdo': 'PDO',
    'w': 'All Wins', 'l': 'Regulation Losses', 'otl': 'Overtime Losses', 'row': 'Regulation and Overtime Wins',
    # Goalies
    'shots_against': 'Shots Against', 'saves': 'Saves', 'goals_against': 'Goals Against',
    'xg_against': 'Expected Goals Against', 'gsax': 'Goals Saved Above Expected',
    'hd_shots_against': 'High-Danger Shots Against', 'hd_saves': 'High-Danger Saves',
    'hd_goals_against': 'High-Danger Goals Against', 'hd_sv_pct': 'High-Danger Save Percentage',
    'md_shots_against': 'Medium-Danger Shots Against', 'md_saves': 'Medium-Danger Saves',
    'md_goals_against': 'Medium-Danger Goals Against', 'md_sv_pct': 'Medium-Danger Save Percentage',
    'ld_shots_against': 'Low-Danger Shots Against', 'ld_saves': 'Low-Danger Saves',
    'ld_goals_against': 'Low-Danger Goals Against', 'ld_sv_pct': 'Low-Danger Save Percentage',
    'rebound_attempts_against': 'Rebound Shots Against',
    'rush_attempts_against': 'Rush Shots Against',
    'ld_xg_against': 'Low-Danger Expected Goals Against', 'md_xg_against': 'Medium-Danger Expected Goals Against',
    'hd_xg_against': 'High-Danger Expected Goals Against', 'rebound_xg_against': 'Rebound Expected Goals Against',
    'rebound_goals_against': 'Rebound Goals Against', 'rush_xg_against': 'Rush Expected Goals Against', 'rush_goals_against': 'Rush Goals Against',
    # Finishing: goals minus expected goals (a skater's own, or the team's with a line on the ice)
    'rebound_shots': 'Rebound Shots Taken', 'rush_goals': 'Rush Goals For', 'rebound_goals': 'Rebound Goals For', 'gax': 'Goals Above Expected',
    # Goalie record
    'rw': 'Regulation Wins', 'otw': 'Overtime Wins', 'sow': 'Shootout Wins', 'ol': 'Overtime Losses', 'sol': 'Shootout Losses',
    'otl': 'Overtime and Shootout Losses', 'all_l': 'All Losses', 'pts': 'Points', 'pts_pct': 'Points Percentage', 'win_pct': 'Win Percentage', 'so': 'Shutouts',
    # WAR
    'gar': 'Total GAR', 'war': 'Total WAR', 'war_es_offense': 'Even Strength Offensive WAR', 'war_es_defense': 'Even Strength Defensive WAR',
    'war_pp_offense': 'Power Play Offensive WAR', 'war_pp_defense': 'Power Play Defensive WAR',
    'war_pk_offense': 'Penalty Kill Offensive WAR', 'war_pk_defense': 'Penalty Kill Defensive WAR',
    'war_finishing': 'Total Finishing WAR', 'war_penalties': 'Total Penalties WAR',
    'war_es': 'Even Strength WAR', 'war_pk': 'Penalty Kill WAR', 'war_pp': 'Power Play WAR',
    **WAR_COLUMN_NAMES,
}


# The player's own shot stats share their short names with the on-ice and team stats (CF, FF, ...), so the individual
# table's full names are kept apart
INDIVIDUAL_COLUMN_NAMES = {
    'xg': 'Expected Goals', 'cf': 'Corsi', 'ff': 'Fenwick', 'hds': 'High-Danger Shots',
    'mds': 'Medium-Danger Shots', 'lds': 'Low-Danger Shots', 'rush_attempts': 'Rush Shots', 'rebounds_created': 'Rebound Shots Created',
    'rush_goals': 'Rush Goals', 'rebound_goals': 'Rebound Goals',
}

# Headings that read differently on the individual table: a player's own shots rather than the shots for
INDIVIDUAL_COLUMN_LABELS = {'rush_attempts': 'Rush S', 'rebounds_created': 'Reb SC', 'rush_goals': 'Rush G', 'rebound_goals': 'Reb G'}

# ====================================================================================================
# TABLE COLUMNS
# ====================================================================================================
# THE COLUMNS OF THE STATS AND DASHBOARDS TABLES, AND THE FIELD EACH ONE BECOMES
# nhl-analytics-pipeline builds every table finished, with the full stat names (the same names the site shows under
# "Full Names") as its column headers. This is the one place the dashboards project knows them: EXPORT_FIELDS turns each
# header into the short snake_case field the queries use (Games Played -> gp, Total Assists -> assists), and back. A
# header that is not listed is an error, so a column added to the export has to be added here too.

# The awards the bios count, in column order: export header -> (field, full name). The bios have a column per award
# (only for the awards that kind of player has won) holding how many times the player won it.
AWARDS = {
    'Stanley Cup': ('stanley_cup', 'Stanley Cup'),
    'Hart Trophy': ('hart', 'Hart Memorial Trophy'),
    'Art Ross Trophy': ('art_ross', 'Art Ross Trophy'),
    'Rocket Richard Trophy': ('rocket_richard', 'Maurice “Rocket” Richard Trophy'),
    'Ted Lindsay Award': ('ted_lindsay', 'Ted Lindsay Award'),
    'Norris Trophy': ('norris', 'James Norris Memorial Trophy'),
    'Vezina Trophy': ('vezina', 'Vezina Trophy'),
    'Calder Trophy': ('calder', 'Calder Memorial Trophy'),
    'Selke Trophy': ('selke', 'Frank J. Selke Trophy'),
    'Lady Byng Trophy': ('lady_byng', 'Lady Byng Memorial Trophy'),
    'Conn Smythe Trophy': ('conn_smythe', 'Conn Smythe Trophy'),
    'Jennings Trophy': ('jennings', 'William M. Jennings Trophy'),
    'Masterton Trophy': ('masterton', 'Bill Masterton Memorial Trophy'),
    'King Clancy Trophy': ('king_clancy', 'King Clancy Memorial Trophy'),
    'Messier Award': ('messier', 'Mark Messier NHL Leadership Award'),
    'NHL Foundation Award': ('nhl_foundation', 'NHL Foundation Player Award'),
    'McGuire Award': ('mcguire', 'E.J. McGuire Award of Excellence'),
}

EXPORT_FIELDS = {
    'goalies': {
        'Season': 'season',
        'Player ID': 'player_id',
        'Player': 'player',
        'Team(s)': 'team',
        'Position': 'position_code',
        'Situation': 'situation',
        'Games Played': 'gp',
        'Time on Ice': 'toi',
        'Shots Against': 'shots_against',
        'Saves': 'saves',
        'Goals Against': 'goals_against',
        'Expected Goals Against': 'xg_against',
        'High-Danger Shots Against': 'hd_shots_against',
        'High-Danger Saves': 'hd_saves',
        'High-Danger Goals Against': 'hd_goals_against',
        'Medium-Danger Shots Against': 'md_shots_against',
        'Medium-Danger Saves': 'md_saves',
        'Medium-Danger Goals Against': 'md_goals_against',
        'Low-Danger Shots Against': 'ld_shots_against',
        'Low-Danger Saves': 'ld_saves',
        'Low-Danger Goals Against': 'ld_goals_against',
        'Rebound Attempts Against': 'rebound_attempts_against',
        'Rush Attempts Against': 'rush_attempts_against',
        'Low-Danger Expected Goals Against': 'ld_xg_against',
        'Medium-Danger Expected Goals Against': 'md_xg_against',
        'High-Danger Expected Goals Against': 'hd_xg_against',
        'Rebound Expected Goals Against': 'rebound_xg_against',
        'Rebound Goals Against': 'rebound_goals_against',
        'Rush Expected Goals Against': 'rush_xg_against',
        'Rush Goals Against': 'rush_goals_against',
        'Team Order': 'team_order',
    },
    'goalies_bios': {
        'Player ID': 'player_id',
        'Catches': 'shoots_catches',
        'Height (Inches)': 'height_in',
        'Height (Centimeters)': 'height_cm',
        'Weight (Pounds)': 'weight_lb',
        'Weight (Kilograms)': 'weight_kg',
        'Birth Date': 'birth_date',
        'Birth City': 'birth_city',
        'Birth State/Province': 'birth_state_province',
        'Birth Country': 'birth_country',
        'Draft Year': 'draft_year',
        'Draft Round': 'draft_round',
        'Draft Round Pick': 'draft_pick_in_round',
        'Draft Pick': 'draft_overall_pick',
        'Draft Team': 'draft_team',
        'Jersey Number': 'sweater_number',
        **{header: field for header, (field, _) in AWARDS.items()},
    },
    'goalies_war': {
        'Season': 'season',
        'Player ID': 'player_id',
        'Player': 'player',
        'Team(s)': 'team',
        'Team Order': 'team_order',
        'Position': 'position_code',
        'Situation': 'situation',
        'Games Played': 'gp',
        'Time on Ice': 'toi',
        'Total GAR': 'gar',
        'Total WAR': 'war',
        '5v5 WAR': 'war_5v5',
        '4v5 WAR': 'war_4v5',
        '5v4 WAR': 'war_5v4',
        'Other ES WAR': 'war_oes',
        'Other PK WAR': 'war_opk',
        'Other PP WAR': 'war_opp',
    },
    'goalies_record': {
        'Season': 'season',
        'Player ID': 'player_id',
        'Player': 'player',
        'Team(s)': 'team',
        'Position': 'position_code',
        'Situation': 'situation',
        'Games Played': 'gp',
        'Games Started': 'gs',
        'Time on Ice': 'toi',
        'Regulation Wins': 'rw',
        'Overtime Wins': 'otw',
        'Shootout Wins': 'sow',
        'Regulation Losses': 'l',
        'Overtime Losses': 'ol',
        'Shootout Losses': 'sol',
        'Shutouts': 'so',
        'Team Order': 'team_order',
    },
    'lines': {
        'Season': 'season',
        'Team': 'team',
        'Line Type': 'line_type',
        'Situation': 'situation',
        'Player 1 ID': 'player_1_id',
        'Player 1': 'player_1',
        'Player 2 ID': 'player_2_id',
        'Player 2': 'player_2',
        'Player 3 ID': 'player_3_id',
        'Player 3': 'player_3',
        'Player 4 ID': 'player_4_id',
        'Player 4': 'player_4',
        'Player 5 ID': 'player_5_id',
        'Player 5': 'player_5',
        'Games Played': 'gp',
        'Time on Ice': 'toi',
        'Offensive Zone Starts': 'oz_starts',
        'Neutral Zone Starts': 'nz_starts',
        'Defensive Zone Starts': 'dz_starts',
        'Corsi For': 'cf',
        'Corsi Against': 'ca',
        'Fenwick For': 'ff',
        'Fenwick Against': 'fa',
        'Shots For': 'sogf',
        'Shots Against': 'soga',
        'Goals For': 'gf',
        'Goals Against': 'ga',
        'Expected Goals For': 'xgf',
        'Expected Goals Against': 'xga',
        'High-Danger Shots For': 'hdsf',
        'High-Danger Shots Against': 'hdsa',
        'High-Danger Goals For': 'hdgf',
        'High-Danger Goals Against': 'hdga',
        'Medium-Danger Shots For': 'mdsf',
        'Medium-Danger Shots Against': 'mdsa',
        'Medium-Danger Goals For': 'mdgf',
        'Medium-Danger Goals Against': 'mdga',
        'Low-Danger Shots For': 'ldsf',
        'Low-Danger Shots Against': 'ldsa',
        'Low-Danger Goals For': 'ldgf',
        'Low-Danger Goals Against': 'ldga',
        'Rush Attempts': 'rush_attempts', 'Rebounds Created': 'rebounds_created', 'Shots Blocked': 'blocks',
        'Penalties Drawn': 'penalties_drawn', 'Penalties Taken': 'penalties_taken',
        'Hits': 'hits', 'Giveaways': 'giveaways', 'Takeaways': 'takeaways', 'Penalty Minutes': 'pim',
        'Faceoff Wins': 'faceoff_wins', 'Faceoff Losses': 'faceoff_losses',
        'Off-Ice Goals For': 'off_gf', 'Off-Ice Goals Against': 'off_ga',
        'Off-Ice Expected Goals For': 'off_xgf', 'Off-Ice Expected Goals Against': 'off_xga',
        'Off-Ice Corsi For': 'off_cf', 'Off-Ice Corsi Against': 'off_ca',
        'Off-Ice Fenwick For': 'off_ff', 'Off-Ice Fenwick Against': 'off_fa',
        'Off-Ice Shots For': 'off_sogf', 'Off-Ice Shots Against': 'off_soga',
        'Off-Ice Low-Danger Shots For': 'off_ldsf', 'Off-Ice Low-Danger Shots Against': 'off_ldsa',
        'Off-Ice Medium-Danger Shots For': 'off_mdsf', 'Off-Ice Medium-Danger Shots Against': 'off_mdsa',
        'Off-Ice High-Danger Shots For': 'off_hdsf', 'Off-Ice High-Danger Shots Against': 'off_hdsa',
        'Rush Goals': 'rush_goals', 'Rebound Goals': 'rebound_goals',
        'Rush Attempts Against': 'rush_attempts_against',
        'Rebound Attempts Against': 'rebound_attempts_against',
        'Rush Goals Against': 'rush_goals_against',
        'Rebound Goals Against': 'rebound_goals_against',
        'Hits Taken': 'hits_taken',
    },
    'skaters_bios': {
        'Player ID': 'player_id',
        'Shoots': 'shoots_catches',
        'Height (Inches)': 'height_in',
        'Height (Centimeters)': 'height_cm',
        'Weight (Pounds)': 'weight_lb',
        'Weight (Kilograms)': 'weight_kg',
        'Birth Date': 'birth_date',
        'Birth City': 'birth_city',
        'Birth State/Province': 'birth_state_province',
        'Birth Country': 'birth_country',
        'Draft Year': 'draft_year',
        'Draft Round': 'draft_round',
        'Draft Round Pick': 'draft_pick_in_round',
        'Draft Pick': 'draft_overall_pick',
        'Draft Team': 'draft_team',
        'Jersey Number': 'sweater_number',
        **{header: field for header, (field, _) in AWARDS.items()},
    },
    'skaters_individual': {
        'Season': 'season',
        'Player ID': 'player_id',
        'Player': 'player',
        'Team(s)': 'team',
        'Position': 'position_code',
        'Situation': 'situation',
        'Games Played': 'gp',
        'Time on Ice': 'toi',
        'Goals': 'goals',
        'Total Assists': 'assists',
        'Primary Assists': 'assists_primary',
        'Secondary Assists': 'assists_secondary',
        'Points': 'points',
        'Primary Points': 'primary_points',
        'Expected Goals': 'xg',
        'Corsi': 'cf',
        'Fenwick': 'ff',
        'Shots': 'shots',
        'High-Danger Shots': 'hds',
        'Medium-Danger Shots': 'mds',
        'Low-Danger Shots': 'lds',
        'Rush Attempts': 'rush_attempts',
        'Rebounds Created': 'rebounds_created',
        'Rebound Shots Taken': 'rebound_shots',
        'Rush Goals': 'rush_goals',
        'Rebound Goals': 'rebound_goals',
        'Shots Blocked': 'blocks',
        'Faceoff Wins': 'faceoff_wins',
        'Faceoff Losses': 'faceoff_losses',
        'Hits': 'hits',
        'Hits Taken': 'hits_taken',
        'Giveaways': 'giveaways',
        'Takeaways': 'takeaways',
        'Penalties Drawn': 'penalties_drawn',
        'Penalties Taken': 'penalties_taken',
        'Penalty Minutes': 'pim',
        'Penalty Minutes Drawn': 'pim_drawn',
        'Team Order': 'team_order',
        'On-Ice Goals For': 'on_ice_gf',
    },
    'skaters_on_ice': {
        'Season': 'season',
        'Player ID': 'player_id',
        'Player': 'player',
        'Team(s)': 'team',
        'Position': 'position_code',
        'Situation': 'situation',
        'Games Played': 'gp',
        'Time on Ice': 'toi',
        'Offensive Zone Starts': 'oz_starts',
        'Neutral Zone Starts': 'nz_starts',
        'Defensive Zone Starts': 'dz_starts',
        'Corsi For': 'cf',
        'Corsi Against': 'ca',
        'Fenwick For': 'ff',
        'Fenwick Against': 'fa',
        'Shots For': 'sogf',
        'Shots Against': 'soga',
        'Goals For': 'gf',
        'Goals Against': 'ga',
        'Expected Goals For': 'xgf',
        'Expected Goals Against': 'xga',
        'High-Danger Shots For': 'hdsf',
        'High-Danger Shots Against': 'hdsa',
        'High-Danger Goals For': 'hdgf',
        'High-Danger Goals Against': 'hdga',
        'Medium-Danger Shots For': 'mdsf',
        'Medium-Danger Shots Against': 'mdsa',
        'Medium-Danger Goals For': 'mdgf',
        'Medium-Danger Goals Against': 'mdga',
        'Low-Danger Shots For': 'ldsf',
        'Low-Danger Shots Against': 'ldsa',
        'Low-Danger Goals For': 'ldgf',
        'Low-Danger Goals Against': 'ldga',
        'Team Order': 'team_order',
        'Off-Ice Goals For': 'off_gf', 'Off-Ice Goals Against': 'off_ga',
        'Off-Ice Expected Goals For': 'off_xgf', 'Off-Ice Expected Goals Against': 'off_xga',
        'Off-Ice Corsi For': 'off_cf', 'Off-Ice Corsi Against': 'off_ca',
        'Off-Ice Fenwick For': 'off_ff', 'Off-Ice Fenwick Against': 'off_fa',
        'Off-Ice Shots For': 'off_sogf', 'Off-Ice Shots Against': 'off_soga',
        'Off-Ice Low-Danger Shots For': 'off_ldsf', 'Off-Ice Low-Danger Shots Against': 'off_ldsa',
        'Off-Ice Medium-Danger Shots For': 'off_mdsf', 'Off-Ice Medium-Danger Shots Against': 'off_mdsa',
        'Off-Ice High-Danger Shots For': 'off_hdsf', 'Off-Ice High-Danger Shots Against': 'off_hdsa',
        'Rush Attempts': 'rush_attempts',
        'Rebounds Created': 'rebounds_created',
        'Rush Goals': 'rush_goals',
        'Rebound Goals': 'rebound_goals',
        'Rush Attempts Against': 'rush_attempts_against',
        'Rebound Attempts Against': 'rebound_attempts_against',
        'Rush Goals Against': 'rush_goals_against',
        'Rebound Goals Against': 'rebound_goals_against',
    },
    'skaters_war': {
        'Season': 'season',
        'Player ID': 'player_id',
        'Player': 'player',
        'Team(s)': 'team',
        'Team Order': 'team_order',
        'Position': 'position_code',
        'Situation': 'situation',
        'Games Played': 'gp',
        'Time on Ice': 'toi',
        'Total GAR': 'gar',
        'Total WAR': 'war',
        '5v5 Offensive WAR': 'war_off_5v5',
        '5v5 Defensive WAR': 'war_def_5v5',
        '5v4 Offensive WAR': 'war_off_5v4',
        '5v4 Defensive WAR': 'war_def_5v4',
        '4v5 Offensive WAR': 'war_off_4v5',
        '4v5 Defensive WAR': 'war_def_4v5',
        'Other ES Offensive WAR': 'war_off_oes',
        'Other ES Defensive WAR': 'war_def_oes',
        'Other PP Offensive WAR': 'war_off_opp',
        'Other PP Defensive WAR': 'war_def_opp',
        'Other PK Offensive WAR': 'war_off_opk',
        'Other PK Defensive WAR': 'war_def_opk',
        '5v5 Finishing WAR': 'war_fin_5v5',
        '5v4 Finishing WAR': 'war_fin_5v4',
        '4v5 Finishing WAR': 'war_fin_4v5',
        'Other ES Finishing WAR': 'war_fin_oes',
        'Other PP Finishing WAR': 'war_fin_opp',
        'Other PK Finishing WAR': 'war_fin_opk',
        '5v5 Penalties WAR': 'war_pen_5v5',
        '5v4 Penalties WAR': 'war_pen_5v4',
        '4v5 Penalties WAR': 'war_pen_4v5',
        'Other ES Penalties WAR': 'war_pen_oes',
        'Other PP Penalties WAR': 'war_pen_opp',
        'Other PK Penalties WAR': 'war_pen_opk',
    },
    'standings': {
        'Season': 'season',
        'Team': 'team',
        'Games Played': 'gp',
        'Wins': 'w',
        'Regulation Losses': 'l',
        'Overtime and Shootout Losses': 'otl',
        'Points': 'points',
        'Regulation Wins': 'rw',
        'Regulation and Overtime Wins': 'row',
        'Goals For': 'gf',
        'Goals Against': 'ga',
        'Home Wins': 'home_w',
        'Home Losses': 'home_l',
        'Home Overtime Losses': 'home_otl',
        'Away Wins': 'away_w',
        'Away Losses': 'away_l',
        'Away Overtime Losses': 'away_otl',
        'League Rank': 'league_rank',
        'Conference Rank': 'conference_rank',
        'Division Rank': 'division_rank',
        'Wild Card Rank': 'wildcard_rank',
        'Power Play Goals': 'pp_goals',
        'Power Play Opportunities': 'pp_opportunities',
        'Power Play Goals Against': 'pp_goals_against',
        'Times Shorthanded': 'times_shorthanded',
        'Shootout Losses': 'sol',
    },
    'teams': {
        'Season': 'season',
        'Team': 'team',
        'Situation': 'situation',
        'Games Played': 'gp',
        'Time on Ice': 'toi',
        'Corsi For': 'cf',
        'Corsi Against': 'ca',
        'Fenwick For': 'ff',
        'Fenwick Against': 'fa',
        'Shots For': 'sf',
        'Shots Against': 'sa',
        'Goals For': 'gf',
        'Goals Against': 'ga',
        'Expected Goals For': 'xgf',
        'Expected Goals Against': 'xga',
        'High-Danger Shots For': 'hdsf',
        'High-Danger Shots Against': 'hdsa',
        'High-Danger Goals For': 'hdgf',
        'High-Danger Goals Against': 'hdga',
        'Medium-Danger Shots For': 'mdsf',
        'Medium-Danger Shots Against': 'mdsa',
        'Medium-Danger Goals For': 'mdgf',
        'Medium-Danger Goals Against': 'mdga',
        'Low-Danger Shots For': 'ldsf',
        'Low-Danger Shots Against': 'ldsa',
        'Low-Danger Goals For': 'ldgf',
        'Low-Danger Goals Against': 'ldga',
        'Hits': 'hits', 'Hits Taken': 'hits_taken',
        'Giveaways': 'giveaways',
        'Takeaways': 'takeaways',
        'Penalty Minutes': 'pim',
        'Faceoff Wins': 'faceoff_wins',
        'Faceoff Losses': 'faceoff_losses',
        'Rush Attempts': 'rush_attempts', 'Rebounds Created': 'rebounds_created', 'Shots Blocked': 'blocks',
        'Penalties Drawn': 'penalties_drawn', 'Penalties Taken': 'penalties_taken',
        'Rebound Attempts Against': 'rebound_attempts_against', 'Rush Attempts Against': 'rush_attempts_against',
        'Offensive Zone Starts': 'oz_starts', 'Neutral Zone Starts': 'nz_starts', 'Defensive Zone Starts': 'dz_starts',
        'Rush Goals': 'rush_goals', 'Rebound Goals': 'rebound_goals',
        'Rush Goals Against': 'rush_goals_against',
        'Rebound Goals Against': 'rebound_goals_against',
    },
    # One row per shot attempt, for the shot map (the shooter's attacking frame, the net at x = 89)
    'shots': {
        'Season': 'season', 'Team': 'team', 'Opponent': 'opponent', 'Shooter ID': 'shooter_id', 'Goalie ID': 'goalie_id',
        'Blocking Player ID': 'blocker_id', 'Result': 'result', 'xG': 'xg', 'X': 'x', 'Y': 'y', 'Situation': 'situation', 'Unit': 'unit',
    },
    # One row per hit, giveaway, takeaway and penalty, for the event map (the doing team's attacking frame, the net at x = 89)
    'events': {
        'Season': 'season', 'Team': 'team', 'Opponent': 'opponent', 'Player ID': 'player_id', 'Other Player ID': 'other_id',
        'Event': 'event', 'X': 'x', 'Y': 'y', 'Situation': 'situation', 'Unit': 'unit', 'Other Situation': 'other_situation',
        'Other Unit': 'other_unit', 'Detail': 'detail',
    },
    # One row per skater, goalie and team per game, for the season line chart
    'game_skaters': {
        'Season': 'season', 'Game ID': 'game_id', 'Game Number': 'game_no', 'Date': 'date', 'Player ID': 'player_id', 'Team': 'team',
        'Opponent': 'opponent', 'Situation': 'situation', 'Time on Ice': 'toi', 'Goals': 'goals', 'Total Assists': 'assists',
        'Total Points': 'points', 'Plus/Minus': 'plus_minus', 'Shots': 'shots', 'Penalty Minutes': 'pim', 'Goals For': 'gf',
        'Goals Against': 'ga', 'Expected Goals For': 'xgf', 'Expected Goals Against': 'xga', 'Corsi For': 'cf', 'Corsi Against': 'ca',
        'Fenwick For': 'ff', 'Fenwick Against': 'fa', 'Shots For': 'sogf', 'Shots Against': 'soga', 'Offensive Zone Starts': 'oz_starts',
        'Neutral Zone Starts': 'nz_starts', 'Defensive Zone Starts': 'dz_starts',
        'Primary Assists': 'assists_primary',
        'Secondary Assists': 'assists_secondary',
        'Expected Goals': 'i_xg',
        'Corsi': 'i_cf',
        'Fenwick': 'i_ff',
        'Low-Danger Shots': 'i_lds',
        'Medium-Danger Shots': 'i_mds',
        'High-Danger Shots': 'i_hds',
        'Rush Attempts': 'rush_attempts',
        'Rebounds Created': 'rebounds_created',
        'Rebound Shots Taken': 'rebound_shots',
        'Rush Goals': 'rush_goals',
        'Rebound Goals': 'rebound_goals',
        'Shots Blocked': 'blocks',
        'Faceoff Wins': 'faceoff_wins',
        'Faceoff Losses': 'faceoff_losses',
        'Hits': 'hits',
        'Hits Taken': 'hits_taken',
        'Giveaways': 'giveaways',
        'Takeaways': 'takeaways',
        'Penalties Drawn': 'penalties_drawn',
        'Penalties Taken': 'penalties_taken',
        'Low-Danger Shots For': 'ldsf',
        'Low-Danger Shots Against': 'ldsa',
        'Low-Danger Goals For': 'ldgf',
        'Low-Danger Goals Against': 'ldga',
        'Medium-Danger Shots For': 'mdsf',
        'Medium-Danger Shots Against': 'mdsa',
        'Medium-Danger Goals For': 'mdgf',
        'Medium-Danger Goals Against': 'mdga',
        'High-Danger Shots For': 'hdsf',
        'High-Danger Shots Against': 'hdsa',
        'High-Danger Goals For': 'hdgf',
        'High-Danger Goals Against': 'hdga',
        'On-Ice Rush Attempts': 'rusf',
        'On-Ice Rebounds Created': 'rbsf',
        'On-Ice Rush Goals': 'rugf',
        'On-Ice Rebound Goals': 'rbgf',
        'On-Ice Rush Attempts Against': 'rusa',
        'On-Ice Rebound Attempts Against': 'rbsa',
        'On-Ice Rush Goals Against': 'ruga',
        'On-Ice Rebound Goals Against': 'rbga',
    },
    'game_goalies': {
        'Season': 'season', 'Game ID': 'game_id', 'Game Number': 'game_no', 'Date': 'date', 'Player ID': 'player_id', 'Team': 'team',
        'Opponent': 'opponent', 'Situation': 'situation', 'Time on Ice': 'toi', 'Shots Against': 'shots_against', 'Goals Against': 'goals_against',
        'Expected Goals Against': 'xg_against',
        'Low-Danger Shots Against': 'ld_shots_against',
        'Low-Danger Goals Against': 'ld_goals_against',
        'Medium-Danger Shots Against': 'md_shots_against',
        'Medium-Danger Goals Against': 'md_goals_against',
        'High-Danger Shots Against': 'hd_shots_against',
        'High-Danger Goals Against': 'hd_goals_against',
        'Rebound Attempts Against': 'rebound_attempts_against',
        'Rush Attempts Against': 'rush_attempts_against',
        'Low-Danger Expected Goals Against': 'ld_xg_against',
        'Medium-Danger Expected Goals Against': 'md_xg_against',
        'High-Danger Expected Goals Against': 'hd_xg_against',
        'Rebound Expected Goals Against': 'rebound_xg_against',
        'Rebound Goals Against': 'rebound_goals_against',
        'Rush Expected Goals Against': 'rush_xg_against',
        'Rush Goals Against': 'rush_goals_against',
        'Games Started': 'gs', 'Regulation Wins': 'rw', 'Overtime Wins': 'otw', 'Shootout Wins': 'sow', 'Regulation Losses': 'l',
        'Overtime Losses': 'ol', 'Shootout Losses': 'sol', 'Shutouts': 'so',
    },
    'game_teams': {
        'Season': 'season', 'Game ID': 'game_id', 'Game Number': 'game_no', 'Date': 'date', 'Team': 'team', 'Opponent': 'opponent',
        'Home or Road': 'home_road', 'Situation': 'situation', 'Points': 'points', 'Time on Ice': 'toi', 'Goals For': 'gf',
        'Goals Against': 'ga', 'Expected Goals For': 'xgf', 'Expected Goals Against': 'xga', 'Corsi For': 'cf', 'Corsi Against': 'ca',
        'Fenwick For': 'ff', 'Fenwick Against': 'fa', 'Shots For': 'sogf', 'Shots Against': 'soga', 'Offensive Zone Starts': 'oz_starts',
        'Neutral Zone Starts': 'nz_starts', 'Defensive Zone Starts': 'dz_starts',
        'Low-Danger Shots For': 'ldsf',
        'Low-Danger Shots Against': 'ldsa',
        'Low-Danger Goals For': 'ldgf',
        'Low-Danger Goals Against': 'ldga',
        'Medium-Danger Shots For': 'mdsf',
        'Medium-Danger Shots Against': 'mdsa',
        'Medium-Danger Goals For': 'mdgf',
        'Medium-Danger Goals Against': 'mdga',
        'High-Danger Shots For': 'hdsf',
        'High-Danger Shots Against': 'hdsa',
        'High-Danger Goals For': 'hdgf',
        'High-Danger Goals Against': 'hdga',
        'Hits': 'hits', 'Hits Taken': 'hits_taken',
        'Giveaways': 'giveaways',
        'Takeaways': 'takeaways',
        'Faceoff Wins': 'faceoff_wins',
        'Faceoff Losses': 'faceoff_losses',
        'Penalty Minutes': 'pim',
        'Rush Attempts': 'rush_attempts', 'Rebounds Created': 'rebounds_created', 'Shots Blocked': 'blocks',
        'Penalties Drawn': 'penalties_drawn', 'Penalties Taken': 'penalties_taken',
        'Rebound Attempts Against': 'rebound_attempts_against', 'Rush Attempts Against': 'rush_attempts_against',
        'Rush Goals': 'rush_goals', 'Rebound Goals': 'rebound_goals',
        'Rush Goals Against': 'rush_goals_against',
        'Rebound Goals Against': 'rebound_goals_against',
    },
    # The team lookup (division and conference by season) is built here, not collected
    'team_meta': {'Season': 'season', 'Team': 'team', 'Division': 'division', 'Conference': 'conference'},
}

# ====================================================================================================
# GAME FILTERS
# ====================================================================================================

VENUES = {'all': None, 'home': 'H', 'away': 'R'}

# The game table's columns each table can rebuild, as {column in the game table: column in the season table}
DANGER_TIERS = ['ld', 'md', 'hd']

SKATER_INDIVIDUAL_COLUMNS = {
    'goals': 'goals', 'assists': 'assists', 'assists_primary': 'assists_primary', 'assists_secondary': 'assists_secondary',
    'points': 'points', 'shots': 'shots', 'pim': 'pim', 'pim_drawn': 'pim_drawn', 'i_xg': 'xg', 'i_cf': 'cf', 'i_ff': 'ff', 'i_lds': 'lds', 'i_mds': 'mds',
    'i_hds': 'hds', 'rush_attempts': 'rush_attempts', 'rebounds_created': 'rebounds_created', 'blocks': 'blocks',
    'rebound_shots': 'rebound_shots', 'rush_goals': 'rush_goals', 'rebound_goals': 'rebound_goals', 'faceoff_wins': 'faceoff_wins', 'faceoff_losses': 'faceoff_losses', 'hits': 'hits', 'hits_taken': 'hits_taken',
    'giveaways': 'giveaways', 'takeaways': 'takeaways', 'penalties_drawn': 'penalties_drawn', 'penalties_taken': 'penalties_taken',
    'gf': 'on_ice_gf',
}

ON_ICE_COLUMNS = {name: name for name in ['gf', 'ga', 'xgf', 'xga', 'cf', 'ca', 'ff', 'fa', 'sogf', 'soga']
                  + [f'{tier}{suffix}' for tier in DANGER_TIERS for suffix in ('sf', 'sa', 'gf', 'ga')]}

ZONE_START_COLUMNS = {name: name for name in ['oz_starts', 'nz_starts', 'dz_starts']}

# Rebound and rush shots and goals with a skater on the ice: the game table keeps them apart from the skater's own
ON_ICE_RUSH_REBOUND_COLUMNS = {
    'rbsf': 'rebounds_created', 'rbgf': 'rebound_goals', 'rbsa': 'rebound_attempts_against', 'rbga': 'rebound_goals_against',
    'rusf': 'rush_attempts', 'rugf': 'rush_goals', 'rusa': 'rush_attempts_against', 'ruga': 'rush_goals_against',
}

GOALIE_COLUMNS = {name: name for name in ['shots_against', 'goals_against', 'xg_against', 'rebound_attempts_against', 'rush_attempts_against',
                                          'rebound_xg_against', 'rebound_goals_against', 'rush_xg_against', 'rush_goals_against']
                  + [f'{tier}_xg_against' for tier in DANGER_TIERS]
                  + [f'{tier}_{suffix}' for tier in DANGER_TIERS for suffix in ('shots_against', 'goals_against')]}

TEAM_COLUMNS = {**ON_ICE_COLUMNS, **ZONE_START_COLUMNS, 'sogf': 'sf', 'soga': 'sa',
                **{name: name for name in ['hits', 'hits_taken', 'giveaways', 'takeaways', 'pim', 'faceoff_wins', 'faceoff_losses', 'rush_attempts',
                                           'rebounds_created', 'blocks', 'penalties_taken', 'penalties_drawn', 'rebound_attempts_against',
                                           'rush_attempts_against', 'rush_goals', 'rebound_goals', 'rush_goals_against', 'rebound_goals_against']}}

GAME_COLUMNS = {
    ('skaters', 'individual'): SKATER_INDIVIDUAL_COLUMNS,
    ('skaters', 'on_ice'): {**ON_ICE_COLUMNS, **ZONE_START_COLUMNS, **ON_ICE_RUSH_REBOUND_COLUMNS},
    ('goalies', 'individual'): GOALIE_COLUMNS,
    ('goalies', 'record'): {name: name for name in ['gs', 'rw', 'otw', 'sow', 'l', 'ol', 'sol', 'so']},
    ('teams', 'individual'): TEAM_COLUMNS,
}

# ====================================================================================================
# QUERY SETTINGS
# ====================================================================================================

# Every rate except 'total' divides a total by one of these
PER_60_MINUTES = 60

PER_82_GAMES = 82

PER_84_GAMES = 84

# (for, against) column pairs that get a "for %" column when both exist, e.g. cf + ca -> cf_pct
FOR_AGAINST_PAIRS = [
    ('cf', 'ca'), ('ff', 'fa'), ('sf', 'sa'), ('gf', 'ga'), ('xgf', 'xga'),
    ('sogf', 'soga'), ('hdgf', 'hdga'),
    ('mdgf', 'mdga'), ('ldgf', 'ldga'), ('hdsf', 'hdsa'), ('mdsf', 'mdsa'), ('ldsf', 'ldsa'),
]

# Stats offered for the season-over-season trend and the grouped comparison bars
TREND_METRICS = ['points', 'goals', 'assists', 'shots', 'sh_pct', 'xg', 'gax', 'cf', 'hds', 'hits', 'blocks',
                 'giveaways', 'takeaways', 'penalties_taken', 'penalties_drawn', 'toi']

TREND_METRICS_BY_TABLE = {
    'skaters': TREND_METRICS,
    'goalies': ['sv_pct', 'gsax', 'saves', 'shots_against', 'goals_against', 'ld_sv_pct', 'md_sv_pct',
                'hd_sv_pct', 'xg_against', 'toi'],
    'goalies_record': ['w', 'l', 'otl', 'all_l', 'win_pct', 'pts_pct', 'pts', 'so', 'gs'],
    'teams': ['gf', 'ga', 'gax', 'cf_pct', 'ff_pct', 'xgf_pct', 'hdsf_pct', 'gf_pct', 'sh_pct',
              'sv_pct', 'pdo', 'pim'],
    'skaters_on_ice': ['gf', 'ga', 'gf_pct', 'gf_pct_rel', 'xgf', 'xga', 'xgf_pct', 'xgf_pct_rel', 'cf', 'ca', 'cf_pct', 'cf_pct_rel', 'ff', 'fa', 'ff_pct', 'ff_pct_rel', 'sogf',
                       'soga', 'sogf_pct', 'sogf_pct_rel', 'hdsf', 'hdsa', 'hdsf_pct', 'hdsf_pct_rel', 'sh_pct', 'sv_pct', 'pdo',
                       'rebounds_created', 'rebound_goals', 'rebound_attempts_against', 'rebound_goals_against', 'rush_attempts', 'rush_goals',
                       'rush_attempts_against', 'rush_goals_against', 'ozs_pct', 'nzs_pct', 'dzs_pct', 'toi'],
    'skaters_war': ['gar', 'war', 'war_es_offense', 'war_es_defense', 'war_pp_offense', 'war_pp_defense', 'war_pk_offense',
                    'war_pk_defense', 'war_finishing', 'war_penalties', 'toi'],
    'goalies_war': ['gar', 'war', 'war_es', 'war_pk', 'war_pp', 'toi'],
}

# The tables that list a player's team; their team column is titled 'Team(s)' since a traded player can have several
PLAYER_TABLES = ['skaters', 'skaters_on_ice', 'skaters_war', 'skaters_war_advanced', 'skaters_war_all', 'goalies', 'goalies_record', 'goalies_war',
                 'goalies_war_advanced', 'goalies_war_all']

# Per-table column setup. 'identity' columns label a row, 'stats' are shown in order, 'labels' are
# the table headings, and 'lower_is_better' flips percentile colouring. Column kinds:
#   count -> scaled by the chosen rate;  pct -> a ratio that is never scaled;  time -> TOI
# Strength states of the advanced WAR table, in display order ('o' + ES/PP/PK = the rarer 4v4/3v3, 5v3/4v3, 3v5/3v4)
WAR_STATES = ['5v5', '5v4', '4v5', 'oes', 'opp', 'opk']

# The simple WAR columns, each the sum of the split columns of the same rating (4v4/3v3, 5v3/4v3 and 3v5/3v4 are grouped
# with 5v5, 5v4 and 4v5), so the stored table only holds the split columns
SIMPLE_WAR_COLUMNS = {
    'war_es_offense': ['war_off_5v5', 'war_off_oes'],
    'war_es_defense': ['war_def_5v5', 'war_def_oes'],
    'war_pp_offense': ['war_off_5v4', 'war_off_opp'],
    'war_pp_defense': ['war_def_5v4', 'war_def_opp'],
    'war_pk_offense': ['war_off_4v5', 'war_off_opk'],
    'war_pk_defense': ['war_def_4v5', 'war_def_opk'],
    'war_finishing': [f'war_fin_{state}' for state in WAR_STATES],
    'war_penalties': [f'war_pen_{state}' for state in WAR_STATES],
    # Goalies: one column per situation
    'war_es': ['war_5v5', 'war_oes'],
    'war_pk': ['war_4v5', 'war_opk'],
    'war_pp': ['war_5v4', 'war_opp'],
}

# The rebound and rush columns of the on-ice, line and team tables
RUSH_REBOUND_STATS = ['rebounds_created', 'rebound_goals', 'rebound_attempts_against', 'rebound_goals_against',
                      'rush_attempts', 'rush_goals', 'rush_attempts_against', 'rush_goals_against']
RUSH_REBOUND_AGAINST = ['rebound_attempts_against', 'rebound_goals_against', 'rush_attempts_against', 'rush_goals_against']

TABLE_SPECS = {
    'skaters': {
        'identity': ['player', 'team', 'position_code'],
        'stats': ['gp', 'toi', 'goals', 'assists', 'assists_primary', 'assists_secondary', 'points', 'primary_points',
                  'ipp', 'shots', 'sh_pct', 'xg', 'gax', 'cf', 'ff', 'lds', 'mds', 'hds', 'rebounds_created', 'rebound_shots', 'rebound_goals', 'rush_attempts', 'rush_goals', 'blocks', 'hits', 'hits_taken', 'giveaways',
                  'takeaways', 'penalties_taken', 'penalties_drawn', 'pim', 'pim_drawn', 'faceoff_wins', 'faceoff_losses', 'fo_pct'],
        'pct_columns': ['ipp', 'sh_pct', 'fo_pct'],
        'lower_is_better': ['hits_taken', 'giveaways', 'penalties_taken', 'pim'],
    },
    'skaters_on_ice': {
        'identity': ['player', 'team', 'position_code'],
        # Goals, expected goals, shots, shot attempts, the danger tiers and the shooting and save percentages, then the zone starts last
        'stats': ['gp', 'toi', 'gf', 'ga', 'gf_pct', 'gf_pct_rel', 'xgf', 'xga', 'xgf_pct', 'xgf_pct_rel', 'sogf', 'soga', 'sogf_pct', 'sogf_pct_rel', 'cf', 'ca', 'cf_pct', 'cf_pct_rel', 'ff', 'fa', 'ff_pct', 'ff_pct_rel',
                  'ldsf', 'ldsa', 'ldsf_pct', 'ldsf_pct_rel', 'ldgf', 'ldga', 'mdsf', 'mdsa', 'mdsf_pct', 'mdsf_pct_rel',
                  'mdgf', 'mdga', 'hdsf', 'hdsa', 'hdsf_pct', 'hdsf_pct_rel', 'hdgf', 'hdga', 'sh_pct', 'sv_pct', 'pdo', *RUSH_REBOUND_STATS,
                  'oz_starts', 'nz_starts', 'dz_starts', 'ozs_pct', 'nzs_pct', 'dzs_pct'],
        'pct_columns': ['ozs_pct', 'nzs_pct', 'dzs_pct', 'cf_pct', 'cf_pct_rel', 'ff_pct', 'ff_pct_rel', 'sogf_pct', 'sogf_pct_rel', 'gf_pct', 'gf_pct_rel', 'xgf_pct', 'xgf_pct_rel', 'hdsf_pct', 'hdsf_pct_rel', 'mdsf_pct', 'mdsf_pct_rel',
                        'ldsf_pct', 'ldsf_pct_rel', 'sh_pct', 'sv_pct', 'pdo'],
        'lower_is_better': ['ca', 'fa', 'soga', 'ga', 'xga', 'hdsa', 'hdga', 'mdsa', 'mdga', 'ldsa', 'ldga', *RUSH_REBOUND_AGAINST, 'dz_starts', 'dzs_pct'],
    },
    'skaters_war': {
        'identity': ['player', 'team', 'position_code'],
        'stats': ['gp', 'toi', 'gar', 'war', 'war_es_offense', 'war_es_defense', 'war_pp_offense', 'war_pp_defense',
                  'war_pk_offense', 'war_pk_defense', 'war_finishing', 'war_penalties'],
        'pct_columns': [],
        'lower_is_better': [],
    },
    'skaters_war_advanced': {
        'identity': ['player', 'team', 'position_code'],
        'stats': ['gp', 'toi', 'gar', 'war'] + [f'war_{side}_{state}' for state in WAR_STATES for side in ('off', 'def')]
                 + [f'war_fin_{state}' for state in WAR_STATES] + [f'war_pen_{state}' for state in WAR_STATES],
        'pct_columns': [],
        'lower_is_better': [],
    },
    'goalies_war': {
        'identity': ['player', 'team'],
        'stats': ['gp', 'toi', 'gar', 'war', 'war_es', 'war_pk', 'war_pp'],
        'pct_columns': [],
        'lower_is_better': [],
    },
    'goalies_war_advanced': {
        'identity': ['player', 'team'],
        'stats': ['gp', 'toi', 'gar', 'war', 'war_5v5', 'war_oes', 'war_4v5', 'war_opk', 'war_5v4', 'war_opp'],
        'pct_columns': [],
        'lower_is_better': [],
    },
    # Every WAR column, the simple ones then the advanced ones: the page picks which to show with its column presets
    'skaters_war_all': {
        'identity': ['player', 'team', 'position_code'],
        'stats': ['gp', 'toi', 'gar', 'war', 'war_es_offense', 'war_es_defense', 'war_pp_offense', 'war_pp_defense',
                  'war_pk_offense', 'war_pk_defense', 'war_finishing', 'war_penalties']
                 + [f'war_{side}_{state}' for state in WAR_STATES for side in ('off', 'def')]
                 + [f'war_fin_{state}' for state in WAR_STATES] + [f'war_pen_{state}' for state in WAR_STATES],
        'pct_columns': [],
        'lower_is_better': [],
    },
    'goalies_war_all': {
        'identity': ['player', 'team'],
        'stats': ['gp', 'toi', 'gar', 'war', 'war_es', 'war_pk', 'war_pp', 'war_5v5', 'war_oes', 'war_4v5', 'war_opk', 'war_5v4', 'war_opp'],
        'pct_columns': [],
        'lower_is_better': [],
    },
    'goalies': {
        'identity': ['player', 'team'],
        'stats': ['gp', 'toi', 'shots_against', 'saves', 'goals_against', 'sv_pct', 'xg_against', 'gsax',
                  'ld_shots_against', 'ld_saves', 'ld_goals_against', 'ld_xg_against', 'ld_sv_pct', 'md_shots_against', 'md_saves',
                  'md_goals_against', 'md_xg_against', 'md_sv_pct', 'hd_shots_against', 'hd_saves', 'hd_goals_against', 'hd_xg_against', 'hd_sv_pct',
                  'rebound_attempts_against', 'rebound_xg_against', 'rebound_goals_against', 'rush_attempts_against', 'rush_xg_against',
                  'rush_goals_against'],
        'pct_columns': ['sv_pct', 'ld_sv_pct', 'md_sv_pct', 'hd_sv_pct'],
        'lower_is_better': ['shots_against', 'goals_against', 'xg_against', 'hd_shots_against',
                            'hd_goals_against', 'md_shots_against', 'md_goals_against', 'ld_shots_against',
                            'ld_goals_against', 'rebound_attempts_against', 'rush_attempts_against', 'ld_xg_against', 'md_xg_against', 'hd_xg_against',
                            'rebound_xg_against', 'rebound_goals_against', 'rush_xg_against', 'rush_goals_against'],
    },
    # A goalie's record, laid out like the standings: games, wins, losses and points
    'goalies_record': {
        'identity': ['player', 'team'],
        'stats': ['gp', 'gs', 'toi', 'w', 'rw', 'otw', 'sow', 'l', 'ol', 'sol', 'otl', 'all_l', 'win_pct', 'pts_pct', 'pts', 'so'],
        'pct_columns': ['win_pct', 'pts_pct'],
        'lower_is_better': ['l', 'ol', 'sol', 'otl'],
    },
    'teams': {
        'identity': ['team'],
        # The same order as the on-ice and line tables (goals, expected goals, shots, shot attempts, the danger tiers, the percentages, rebounds and rush, zone starts, then the other events)
        'stats': ['gp', 'toi', 'gf', 'ga', 'gf_pct', 'xgf', 'xga', 'xgf_pct', 'gax', 'sf', 'sa', 'sf_pct', 'cf', 'ca', 'cf_pct', 'ff', 'fa', 'ff_pct',
                  'ldsf', 'ldsa', 'ldsf_pct', 'ldgf', 'ldga', 'mdsf', 'mdsa', 'mdsf_pct', 'mdgf', 'mdga', 'hdsf', 'hdsa', 'hdsf_pct', 'hdgf', 'hdga',
                  'sh_pct', 'sv_pct', 'pdo', *RUSH_REBOUND_STATS, 'oz_starts', 'nz_starts', 'dz_starts', 'ozs_pct', 'nzs_pct', 'dzs_pct',
                  'blocks', 'hits', 'hits_taken', 'giveaways', 'takeaways', 'penalties_taken', 'penalties_drawn', 'pim', 'faceoff_wins', 'faceoff_losses', 'fo_pct'],
        'pct_columns': ['cf_pct', 'ff_pct', 'sf_pct', 'gf_pct', 'xgf_pct', 'hdsf_pct', 'mdsf_pct', 'ldsf_pct', 'sh_pct',
                        'sv_pct', 'pdo', 'fo_pct', 'ozs_pct', 'nzs_pct', 'dzs_pct'],
        'lower_is_better': ['hits_taken', 'ca', 'fa', 'sa', 'ga', 'xga', 'hdsa', 'hdga', 'mdsa', 'mdga', 'ldsa', 'ldga', 'giveaways', 'pim',
                            'penalties_taken', *RUSH_REBOUND_AGAINST, 'dz_starts', 'dzs_pct'],
    },
}

# Forward lines, defense pairs and special teams units show the same on-ice stats as a single player (in the same order),
# under a 'line' name column, then the team's other events while they were on the ice together
LINE_EVENT_STATS = ['blocks', 'hits', 'hits_taken', 'giveaways', 'takeaways', 'penalties_taken', 'penalties_drawn',
                    'pim', 'faceoff_wins', 'faceoff_losses', 'fo_pct']
_ON_ICE_STATS = TABLE_SPECS['skaters_on_ice']['stats']
TABLE_SPECS['lines'] = {
    'identity': ['line', 'team'],
    'stats': _ON_ICE_STATS + LINE_EVENT_STATS,
    'pct_columns': TABLE_SPECS['skaters_on_ice']['pct_columns'] + ['fo_pct'],
    'lower_is_better': TABLE_SPECS['skaters_on_ice']['lower_is_better'] + ['hits_taken', 'giveaways', 'penalties_taken', 'pim'],
}

# Minimum games for a season to count when setting a chart axis (a handful of games makes wild rates)
TREND_RANGE_MIN_GP = {'goalies_record': 5, 'skaters': 10, 'goalies': 5, 'teams': 1, 'skaters_on_ice': 10, 'skaters_war': 10, 'goalies_war': 5}

# ==================================================================================================
# PENALTY CATEGORIES (the NHL's: minor, major, match, misconduct, plus fighting and bench)
# ==================================================================================================

# Each category gets four columns (penalties taken and drawn, penalty minutes taken and drawn) named {category}_pen, {category}_pen_drawn,
# {category}_pim and {category}_pim_drawn, plus one net penalties column. Fighting is a subset of major. A skater never draws a misconduct
# or a bench penalty; a team can, since it draws the ones its opponent takes, and a line shows its team's.
PENALTY_CATEGORIES = {'minor': 'Minor', 'major': 'Major', 'match': 'Match', 'misconduct': 'Misconduct', 'fighting': 'Fighting', 'bench': 'Bench'}
# The short names used in column headers
PENALTY_CATEGORY_SHORT = {'minor': 'Min', 'major': 'Maj', 'match': 'Match', 'misconduct': 'Mis', 'fighting': 'Fight', 'bench': 'Bench'}
SKATER_PENALTY_CATEGORIES = ['minor', 'major', 'match', 'misconduct', 'fighting']
SKATER_PENALTY_CATEGORIES_WITHOUT_DRAWN = ['misconduct']


def penalty_stat_names(categories: list, without_drawn: list) -> list:
    """The column names of net penalties and of every given category's taken/drawn counts and minutes, in display order."""
    names = ['net_pen']
    for key in categories:
        names.append(f'{key}_pen')
        if key not in without_drawn:
            names.append(f'{key}_pen_drawn')
        names.append(f'{key}_pim')
        if key not in without_drawn:
            names.append(f'{key}_pim_drawn')
    return names + ['penalty_shots', 'penalty_shot_goals']


def _register_penalty_columns() -> None:
    """Add the penalty category columns' labels, full names, export fields and table-spec entries."""
    COLUMN_LABELS['net_pen'] = 'Net Pen'
    COLUMN_NAMES['net_pen'] = 'Net Penalties'
    COLUMN_LABELS['penalty_shots'] = 'Pen S'
    COLUMN_NAMES['penalty_shots'] = 'Penalty Shots'
    COLUMN_LABELS['penalty_shot_goals'] = 'Pen S G'
    COLUMN_NAMES['penalty_shot_goals'] = 'Penalty Shot Goals'
    export = {'Net Penalties': 'net_pen', 'Penalty Shots': 'penalty_shots', 'Penalty Shot Goals': 'penalty_shot_goals'}
    for key, name in PENALTY_CATEGORIES.items():
        for column, label, full in (
                (f'{key}_pen', f'{PENALTY_CATEGORY_SHORT[key]} Pen', f'{name} Penalties Taken'),
                (f'{key}_pen_drawn', f'{PENALTY_CATEGORY_SHORT[key]} Pen D', f'{name} Penalties Drawn'),
                (f'{key}_pim', f'{PENALTY_CATEGORY_SHORT[key]} PIM', f'{name} Penalty Minutes'),
                (f'{key}_pim_drawn', f'{PENALTY_CATEGORY_SHORT[key]} PIM D', f'{name} Penalty Minutes Drawn')):
            COLUMN_LABELS[column] = label
            COLUMN_NAMES[column] = full
            export[full] = column
    for table in ('skaters_individual', 'teams', 'lines'):
        EXPORT_FIELDS[table].update(export)
    EXPORT_FIELDS['teams'].setdefault('Penalty Minutes Drawn', 'pim_drawn')
    EXPORT_FIELDS['lines'].setdefault('Penalty Minutes Drawn', 'pim_drawn')

    skater = penalty_stat_names(SKATER_PENALTY_CATEGORIES, SKATER_PENALTY_CATEGORIES_WITHOUT_DRAWN)
    team = penalty_stat_names(list(PENALTY_CATEGORIES), [])

    def insert_after(stats: list, anchor: str, new: list) -> None:
        position = stats.index(anchor) + 1
        stats[position:position] = [c for c in new if c not in stats]

    insert_after(TABLE_SPECS['skaters']['stats'], 'pim_drawn', skater)
    insert_after(TABLE_SPECS['teams']['stats'], 'pim', ['pim_drawn'] + team)
    insert_after(TABLE_SPECS['lines']['stats'], 'pim', ['pim_drawn'] + team)
    for table, names in (('skaters', skater), ('teams', team), ('lines', team)):
        lower = TABLE_SPECS[table]['lower_is_better']
        lower += [c for c in names if c.endswith(('_pen', '_pim')) and c not in lower]


_register_penalty_columns()


# ====================================================================================================
# FORWARD LINES AND DEFENSE PAIRS
# ====================================================================================================

LINE_TYPES = {'F': 'Forward Lines', 'D': 'Defense Pairs', 'PP': 'Power Play Units', 'PK': 'Penalty Kill Units'}

# The situation each kind of line is for: forward lines and defense pairs at 5v5, power play units (five skaters) at 5v4 and
# penalty kill units (four skaters) at 4v5
LINE_TYPE_SITUATIONS = {'F': '5v5', 'D': '5v5', 'PP': '5v4', 'PK': '4v5'}

# ====================================================================================================
# PLAYER BIOS
# ====================================================================================================

COUNTRY_NAMES = {
    'CAN': 'Canada', 'USA': 'United States', 'SWE': 'Sweden', 'RUS': 'Russia', 'FIN': 'Finland', 'CZE': 'Czechia',
    'SVK': 'Slovakia', 'CHE': 'Switzerland', 'DEU': 'Germany', 'LVA': 'Latvia', 'DNK': 'Denmark', 'BLR': 'Belarus',
    'FRA': 'France', 'AUT': 'Austria', 'NOR': 'Norway', 'GBR': 'United Kingdom', 'UKR': 'Ukraine', 'KAZ': 'Kazakhstan',
    'LTU': 'Lithuania', 'POL': 'Poland', 'SVN': 'Slovenia', 'ITA': 'Italy', 'KOR': 'South Korea', 'BHR': 'Bahrain',
    'BRA': 'Brazil', 'BHS': 'Bahamas', 'JPN': 'Japan', 'EST': 'Estonia', 'NGA': 'Nigeria', 'HRV': 'Croatia',
    'NLD': 'Netherlands', 'BEL': 'Belgium', 'BGR': 'Bulgaria', 'UZB': 'Uzbekistan', 'AUS': 'Australia',
    'ZAF': 'South Africa',
}

# Bio table columns, in display order: (field, heading, full name, kind). Kinds: text, number, date, award (a count of wins). (The bios file also
# has career and latest-season stat totals; those are left out, since the stats pages cover stats.)
BIO_COLUMNS = [
    ('player', 'Player', 'Player', 'text'), ('team', 'Team(s)', 'Team(s)', 'text'), ('position_code', 'Position', 'Position', 'text'),
    ('shoots_catches', 'Shoots', 'Shoots', 'text'),
    ('age', 'Age', 'Age', 'number'),
    ('height_in', 'Height', 'Height', 'number'), ('weight_lb', 'Weight', 'Weight', 'number'),
    ('birth_date', 'Birth Date', 'Birth Date', 'date'), ('birth_country', 'Birth Country', 'Birth Country', 'text'),
    ('birth_state_province', 'Birth State/Province', 'Birth State/Province', 'text'),
    ('birth_city', 'Birth City', 'Birth City', 'text'),
    ('draft_year', 'Draft Year', 'Draft Year', 'number'), ('draft_round', 'Draft Round', 'Draft Round', 'number'),
    ('draft_overall_pick', 'Draft Pick', 'Draft Pick', 'number'), ('draft_team', 'Draft Team', 'Draft Team', 'text'),
    ('sweater_number', 'Jersey Number', 'Jersey Number', 'number'),
    *[(field, header, name, 'award') for header, (field, name) in AWARDS.items()],
]

# Height and weight are shown in the unit the viewer picks (imperial or metric): the table has one Height and one Weight
# column, and every row also carries the metric values for the page to swap in
BIO_METRIC_FIELDS = ['height_cm', 'weight_kg']

# The bio table of each kind of player: skaters shoot and have a position, goalies catch and are all goalies
BIO_KINDS = ('skaters', 'goalies')

# ====================================================================================================
# STANDINGS
# ====================================================================================================

CONFERENCE_NAMES = {'East': 'Eastern', 'West': 'Western'}

STANDINGS_GROUPS = {'league': 'League', 'conference': 'Conference', 'division': 'Division', 'wildcard': 'Wild Card'}

# Every standings column (the page's Columns panel shows or hides them, with Basic and Advanced presets). Overtime and shootout wins
# come from the official totals (W minus ROW, ROW minus RW); losses split into regulation (L), shootout (from the game results,
# SOL) and overtime (OTL, the rest of OTL/SOL). Regulation points are the 2 for each regulation win; the other points of the
# total come from games that went to overtime or a shootout (wins in them, and the 1 point for losing in them)
STANDINGS_COLUMNS = [
    ('rank', 'Rk', 'Rank', 'text'),
    ('team', 'Team', 'Team', 'text'),
    ('gp', 'GP', 'Games Played', 'count'),
    ('w', 'W', 'All Wins', 'count'),
    ('otw', 'OTW', 'Overtime Wins', 'count'),
    ('sow', 'SOW', 'Shootout Wins', 'count'),
    ('l', 'L', 'Regulation Losses', 'count'),
    ('ol', 'OTL', 'Overtime Losses', 'count'),
    ('sol', 'SOL', 'Shootout Losses', 'count'),
    ('otl', 'OTL/SOL', 'Overtime and Shootout Losses', 'count'),
    ('all_l', 'AL', 'All Losses', 'count'),
    ('points', 'PTS', 'Points', 'count'),
    ('reg_points', 'Reg PTS', 'Regulation Points', 'count'),
    ('ot_points', 'OTL/SOL PTS', 'Overtime and Shootout Points', 'count'),
    ('win_pct', 'W%', 'Win Percentage', 'pct'),
    ('point_pct', 'P%', 'Points Percentage', 'pct'),
    ('rw', 'RW', 'Regulation Wins', 'count'),
    ('row', 'ROW', 'Regulation and Overtime Wins', 'count'),
    ('gf', 'GF', 'Goals For', 'count'),
    ('ga', 'GA', 'Goals Against', 'count'),
    ('diff', 'Diff', 'Goal Differential', 'diff'),
    ('pp_pct', 'PP%', 'Power Play Percentage', 'pct'),
    ('pk_pct', 'PK%', 'Penalty Kill Percentage', 'pct'),
    ('home', 'Home', 'Home Record', 'text'),
    ('away', 'Away', 'Away Record', 'text'),
]

TEAM_STANDINGS_COLUMNS = [
    ('season', 'Season', 'Season', 'text'),
    ('division', 'Div', 'Division', 'text'),
    ('gp', 'GP', 'Games Played', 'count'),
    ('w', 'W', 'All Wins', 'count'),
    ('l', 'L', 'Regulation Losses', 'count'),
    ('otl', 'OTL/SOL', 'Overtime and Shootout Losses', 'count'),
    ('points', 'PTS', 'Points', 'count'),
    ('point_pct', 'P%', 'Points Percentage', 'ratio'),
    ('gf', 'GF', 'Goals For', 'count'),
    ('ga', 'GA', 'Goals Against', 'count'),
    ('diff', 'Diff', 'Goal Differential', 'diff'),
    ('pp_pct', 'PP%', 'Power Play Percentage', 'ratio'),
    ('pk_pct', 'PK%', 'Penalty Kill Percentage', 'ratio'),
    ('home', 'Home', 'Home Record', 'text'),
    ('away', 'Away', 'Away Record', 'text'),
    ('division_rank', 'Div Rk', 'Division Rank', 'rank'),
    ('conference_rank', 'Conf Rk', 'Conference Rank', 'rank'),
    ('league_rank', 'Lg Rk', 'League Rank', 'rank'),
]

# ====================================================================================================
# SHOT MAP
# ====================================================================================================

SHOT_RESULTS = ['Goal', 'Shot', 'Miss', 'Block']   # a goal, a shot on goal, a missed shot and a blocked shot

SHOT_RESULT_NAMES = {'Goal': 'Goal', 'Shot': 'Shot on Goal', 'Miss': 'Missed Shot', 'Block': 'Blocked Shot'}

SHOT_KINDS = ('skaters', 'goalies', 'lines', 'teams')

SHOT_SITUATIONS = ('all', '5v5', '5v4', '4v5')

RINK_HALF_LENGTH = 100.0

RINK_HALF_WIDTH = 42.5

RINK_CORNER_RADIUS = 28.0

RINK_INSET = 2.0   # feet inside the boards that a point from outside the rink is put, so it sits within the outline and not on it

# ====================================================================================================
# EVENT MAP (HITS, GIVEAWAYS, TAKEAWAYS, PENALTIES; SHOTS ARE get_shot_map)
# ====================================================================================================

# The events the map can show. Each is made of one or two parts the map can switch on and off: (the event as the events table names it, the
# part's name, and whether the part is the player on the other end of it). 'shots' are get_shot_map's.
EVENT_MAP_PARTS = {
    'hits': [('Hit', 'Hit', False), ('Hit', 'Hit Taken', True)],
    'possession': [('Giveaway', 'Giveaway', False), ('Takeaway', 'Takeaway', False)],
    'penalties': [('Penalty', 'Penalty', False), ('Penalty', 'Penalty Drawn', True)],
}

EVENT_MAP_NAMES = {'shots': 'Shots', 'hits': 'Hits', 'possession': 'Possession', 'penalties': 'Penalties'}

# ====================================================================================================
# GAME BY GAME (THE SEASON LINE CHART)
# ====================================================================================================

GAME_KINDS = ('skaters', 'goalies', 'teams')

GAME_SITUATIONS = ('all', '5v5', '5v4', '4v5')

# ====================================================================================================
# RELATIVE SHARES
# ====================================================================================================
# A skater's on-ice share minus the team's share while the skater was off the ice, in the games the skater played
# (for, against) pairs that get a relative share, from the on-ice totals and the off_ totals, e.g. cf, ca, off_cf, off_ca -> cf_pct_rel
REL_SHARE_PAIRS = [
    ('gf', 'ga'), ('xgf', 'xga'), ('cf', 'ca'), ('ff', 'fa'),
    ('sogf', 'soga'), ('ldsf', 'ldsa'), ('mdsf', 'mdsa'), ('hdsf', 'hdsa'),
]

COLUMN_LABELS.update({
    'gf_pct_rel': 'Rel GF%',
    'xgf_pct_rel': 'Rel xGF%',
    'cf_pct_rel': 'Rel CF%',
    'ff_pct_rel': 'Rel FF%',
    'sogf_pct_rel': 'Rel SF%',
    'ldsf_pct_rel': 'Rel LDSF%',
    'mdsf_pct_rel': 'Rel MDSF%',
    'hdsf_pct_rel': 'Rel HDSF%',
})
COLUMN_NAMES.update({
    'gf_pct_rel': 'Relative Goal Share',
    'xgf_pct_rel': 'Relative Expected Goal Share',
    'cf_pct_rel': 'Relative Corsi Share',
    'ff_pct_rel': 'Relative Fenwick Share',
    'sogf_pct_rel': 'Relative Shot Share',
    'ldsf_pct_rel': 'Relative Low-Danger Shot Share',
    'mdsf_pct_rel': 'Relative Medium-Danger Shot Share',
    'hdsf_pct_rel': 'Relative High-Danger Shot Share',
})
