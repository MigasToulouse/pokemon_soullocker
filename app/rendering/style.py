"""Layout sizes and colours of the rendered images (config.json -> "style")."""
from ..core.settings import STYLE

COL_W = STYLE["col_w"]
W = sum(COL_W)
ROW_H = STYLE["row_h"]                    # row height (the sprite fits whole inside SPRITE_BOX)
SPRITE_BOX = STYLE["sprite_box"]
HEADER_H = STYLE["header_h"]
TITLE_H = STYLE["title_h"]                # height of the strip above the blocks, with the name of the game
TITLE_SIZE = STYLE["title_size"]          # maximum text size of the name
LEVEL_CAP_H = STYLE["level_cap_h"]        # what the strip grows to hold the level cap (box and gym modes)
LEVEL_CAP_SIZE = STYLE["level_cap_size"]  # level cap text size
ROWS_PER_BLOCK = STYLE["rows_per_block"]  # a new set of columns starts every this many rows
BLOCKS_PER_ROW = STYLE["blocks_per_row"]  # a new row of blocks starts below every this many blocks
BLOCK_GAP = STYLE["block_gap"]            # gap between blocks
NICK_SIZE = STYLE["nick_size"]            # maximum nickname text size
TOMBSTONE_H = STYLE["tombstone_h"]        # height of the tombstone above a dead pair's nickname
WINNER_H = STYLE["winner_h"]              # height of the image above a winner's nickname
MEDAL_SIZE = STYLE["medal_size"]          # largest side of the leader's medal in the VS banner
LOC_SIZE = STYLE["loc_size"]              # maximum location text size
TEXT_MARGIN = STYLE["text_margin"]        # margin on each side of the text inside its column
STARS = STYLE["shiny_stars"]              # [angle, size] of each star around a shiny Pokémon
STAR_GAP = STYLE["shiny_star_gap"]        # minimum space between the stars and the sprite
VS_H = STYLE["vs_h"]                      # height of the VS banner (gym mode)

_colors = STYLE["colors"]
DARK_GREEN = tuple(_colors["dark_green"])
TEXT_COLOR = tuple(_colors["text"])
BLOOD_RED = tuple(_colors["blood_red"])    # nickname colour of a dead pair
CUT_YELLOW = tuple(_colors["cut_yellow"])    # lines of the VS banner, outlined in white
EMBLEM_COLORS = [tuple(c) for c in _colors["emblem"]]   # top and bottom of the medal's disc
WINNER_GOLD = tuple(_colors["winner_gold"])  # nickname colour of a pair that has won a gym
MISSED_GREY = tuple(_colors["missed_grey"])
STAR_GOLD = tuple(_colors["star_gold"])
STAR_SHADOW = tuple(_colors["star_shadow"])
