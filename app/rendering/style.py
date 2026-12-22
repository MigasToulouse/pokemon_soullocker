"""Layout sizes and colours of the rendered images (config.json -> "style")."""
from ..core.settings import STYLE

COL_W = STYLE["col_w"]
W = sum(COL_W)
ROW_H = STYLE["row_h"]                    # row height (the sprite fits whole inside SPRITE_BOX)
SPRITE_BOX = STYLE["sprite_box"]
HEADER_H = STYLE["header_h"]
TITLE_H = STYLE["title_h"]                # height of the strip above the blocks, with the name of the game
TITLE_SIZE = STYLE["title_size"]          # maximum text size of the name
LEVEL_CAP_H = STYLE["level_cap_h"]        # what the strip grows to hold the level cap (box and gym_start)
LEVEL_CAP_SIZE = STYLE["level_cap_size"]  # level cap text size
ROWS_PER_BLOCK = STYLE["rows_per_block"]  # a new set of columns starts every this many rows
BLOCKS_PER_ROW = STYLE["blocks_per_row"]  # a new row of blocks starts below every this many blocks
BLOCK_GAP = STYLE["block_gap"]            # gap between blocks
NICK_SIZE = STYLE["nick_size"]            # maximum nickname text size
TOMBSTONE_H = STYLE["tombstone_h"]        # height of the tombstone above a dead pair's nickname
WINNER_H = STYLE["winner_h"]              # height of the image above a winner's nickname
OVERDRIVE_W = STYLE["overdrive_w"]        # the most the image above a soul overdrive pair's nickname takes: wider
OVERDRIVE_H = STYLE["overdrive_h"]        # than the column, and this high
OVERDRIVE_OUTLINE = STYLE["overdrive_outline"]   # thickness of the line around its Pokémon (0 = none)
OVERDRIVE_GLOW = STYLE["overdrive_glow"]  # the glow around that line
MEDAL_SIZE = STYLE["medal_size"]          # largest side of the leader's medal in the VS banner
LOC_SIZE = STYLE["loc_size"]              # maximum location text size
TEXT_MARGIN = STYLE["text_margin"]        # margin on each side of the text inside its column
STARS = STYLE["shiny_stars"]              # [angle, size] of each star around a shiny Pokémon
STAR_GAP = STYLE["shiny_star_gap"]        # minimum space between the stars and the sprite
MAP_W = STYLE["map_w"]                    # maximum width of the map image
MAP_MARGIN = STYLE["map_margin"]          # space around the maps and the legend
MAP_MARKER = STYLE["map_marker"]          # diameter of the numbers on the map
MAP_GREY_SHADE = STYLE["map_grey_shade"]  # how much what the game doesn't have is darkened, besides losing its colour
MAP_SHADE = STYLE["map_shade"]            # how much the map is darkened around the places lit up
LEGEND_COLUMN_W = STYLE["legend_column_w"]   # minimum width of each column of the legend
LEGEND_ROW_H = STYLE["legend_row_h"]
LEGEND_NOTE_H = STYLE["legend_note_h"]    # each line of the notes below the numbers
LEGEND_SIZE = STYLE["legend_size"]        # maximum text size of the legend
VS_H = STYLE["vs_h"]                      # height of the VS banner (gym_start and gym_finish)
NOTE_H = STYLE["note_h"]                  # each line below the VS banner (gym_finish: the tributes)
NOTE_SIZE = STYLE["note_size"]            # maximum text size of those lines
SUMMARY_H = STYLE["summary_h"]            # height of the tallest gym image in summary.png (end_run)
SUMMARY_COLUMNS = STYLE["summary_columns"]
SUMMARY_GAP = STYLE["summary_gap"]

_colors = STYLE["colors"]
DARK_GREEN = tuple(_colors["dark_green"])
TEXT_COLOR = tuple(_colors["text"])
BLOOD_RED = tuple(_colors["blood_red"])    # nickname colour of a dead pair
CUT_YELLOW = tuple(_colors["cut_yellow"])    # lines of the VS banner, outlined in white
EMBLEM_COLORS = [tuple(c) for c in _colors["emblem"]]   # top and bottom of the medal's disc
WINNER_GOLD = tuple(_colors["winner_gold"])  # nickname colour of a pair that has won a gym
OVERDRIVE_VIOLET = tuple(_colors["overdrive_violet"])   # nickname colour of a soul overdrive pair
OUTLINE_COLORS = [tuple(c) for c in _colors["overdrive_outline"]]   # the line around Pokémon 1, Pokémon 2
MISSED_GREY = tuple(_colors["missed_grey"])
STAR_GOLD = tuple(_colors["star_gold"])
STAR_SHADOW = tuple(_colors["star_shadow"])
