"""Second layer of the Street of the Turks: what piles up in rooms people have lived in for years. Called after all buildings stand.
Every room is given as its free cells (x0, z0, x1, z1, y) in the frame of its house; W(...) hangs or stands a thing against one of its walls."""
from . import arch as A, furn as F
from .blocks import S
from .turks_kit import *


def W(c, r, side, u, name, k=None, y=0.):
    """Thing with its back against the wall `side` ('n','s','w','e') of room r, middle at u along it, y above the floor."""
    x0, z0, x1, z1, y0 = r
    x, z, yw = {'n': (u, z0 + .02, 0), 's': (u, z1 + .98, 180), 'w': (x0 + .02, u, 270), 'e': (x1 + .98, u, 90)}[side]
    P(c, x, y0 + y, z, name, yw, k, on='wall')
    if name.startswith(('rack', 'vitrine')):                                        # solid to walk against
        dx, dz = {'n': (0, .4), 's': (0, -.4), 'w': (.4, 0), 'e': (-.4, 0)}[side]
        for d in (-.55, .55):
            X, Z = (x + d, z + dz) if side in 'ns' else (x + dx, z + d)
            X, Z = math.floor(X), math.floor(Z)
            for Y in (y0, y0 + 1): c.is_air(X, Y, Z) and c.set(X, Y, Z, 'barrier')


def build(w):
    first_leg(w); north(w); north_west(w); south(w); south_west(w); crespi(w); roofs(w); backs(w); street(w)


def first_leg(w):
    c = w.frame(-5, 69, -100, 1)                                                     # sweets
    W(c, (1, -12, 7, -9, 2), 's', 3.4, 'rack_kitchen', .95); P(c, 5.6, 5.9, -9.6, 'herbs', 10, .7, on='ceiling'); P(c, 6.5, 2, -11.6, 'broom', 90, .9)
    W(c, (1, -7, 7, -2, 7), 'e', -3.2, 'puppets', .85, 1.2); P(c, 1.6, 7, -4.4, 'laundry', 0, .8); W(c, (1, -12, 7, -9, 7), 'e', -10.4, 'rack_junk', .9)
    c = w.frame(-5, 69, -116, 1)                                                     # coffee house
    P(c, 4, 5.9, -14.7, 'herbs', 0, .9, on='ceiling'); P(c, 1.7, 2, -13.6, 'broom', 0, .9); r = (9, -18, 14, -14, 2); W(c, r, 'e', -15.4, 'rack_pawn', .95); P(c, 9.9, 2, -14.5, 'cushions', 40, .75); P(c, 13.2, 2, -14.1, 'boxes', 200, .7)
    r = (1, -18, 7, -11, 7); W(c, r, 'e', -12.0, 'rack_cloth', .95); P(c, 3.2, 7, -11.7, 'laundry', 0, .8); P(c, 2.2, 7, -16.0, 'screen', 5, .75); W(c, r, 'n', 6.6, 'mirror', .8, .6)
    r = (9, -18, 14, -11, 7); W(c, r, 'w', -15.6, 'washstand', 1.); P(c, 13.4, 7, -11.9, 'screen', 200, .8); P(c, 9.7, 7, -11.6, 'laundry', 30, .75)
    W(c, (1, -12, 8, -5, 2), 'e', -11.5, 'vitrine_scent', .9); P(c, 8.2, 5.95, -9.6, 'herbs', 90, .6, on='ceiling')
    c = w.frame(-18, 69, -117, 0)                                                    # bath
    r = (3, -16, 13, -7, 2); P(c, 11.9, 2, -14.6, 'laundry', 10, .8); P(c, 4.7, 2, -14.2, 'broom', 40, .9); P(c, 10.8, 2.5, -10.6, 'cushions', 20, .55); P(c, 5.8, 2, -12.8, 'bathset', 330, .55)
    W(c, (12, -5, 15, -2, 2), 'n', 14.6, 'hang_c', .7, .8); W(c, (1, -5, 4, -2, 2), 'n', 1.9, 'hang_e', .7, .8); c.set(1, 2, -2, 'potted_fern'); c.set(15, 2, -2, 'potted_flowering_azalea_bush'); c.set(15, 2, -5, S('candle', candles=3, lit=True))


def north(w):
    c = w.frame(-31, 69, -117, 0)                                                    # lamps
    r = (1, -16, 6, -12, 2); W(c, r, 'w', -14.2, 'rack_ware', .95); W(c, r, 's', 5.3, 'toolboard', .7, 1.2); P(c, 5.0, 2, -12.5, 'boxes', 150, .7); r = (8, -16, 11, -12, 2); W(c, r, 'e', -13.6, 'rack_junk', .9); P(c, 8.6, 2, -15.2, 'broom', 200, .9)
    r = (1, -10, 11, -2, 2); P(c, 9.9, 2, -4.6, 'tabouret', 0, 1.); P(c, 9.9, 2.7, -4.6, 'lamp_table', 0, .7); P(c, 1.8, 2, -3.4, 'boxes', 60, .75)
    c = w.frame(-42, 69, -117, 0)                                                    # goldsmith
    r = (1, -8, 9, -2, 7); P(c, 7.4, 7, -3.0, 'screen', 185, .85); P(c, 6.7, 7, -5.2, 'tabouret', 0, 1.05); P(c, 6.7, 7.72, -5.2, 'chess_board', 0, .3); P(c, 5.8, 7, -5.3, 'bentwood_chair', 270); P(c, 7.7, 7, -5.0, 'bentwood_chair', 95); W(c, r, 'n', 2.2, 'vitrine_clocks', .95); P(c, 6.6, 7, -5.2, 'rug_c', 90, .85); P(c, 1.7, 7, -2.6, 'vase_mixed', 0, 1.2); c.set(9, 7, -8, 'potted_fern') if c.is_air(9, 7, -8) else None
    r = (1, -16, 6, -10, 7); W(c, r, 'e', -12.2, 'rack_pawn', .95); W(c, r, 'w', -14.8, 'washstand'); P(c, 2.4, 7, -10.5, 'boxes', 180, .75); P(c, 1.7, 7, -13.2, 'slippers', 260); P(c, 5.9, 7, -13.8, 'laundry', 0, .75); W(c, r, 's', 5.2, 'hang_d', .75, .9)
    r = (7, -16, 9, -10, 2); W(c, r, 'w', -14.6, 'rack_ware', .85)
    r = (1, -16, 5, -10, 2); P(c, 1.7, 2, -11.6, 'boxes', 80, .7); P(c, 4.7, 2, -15.0, 'broom', 300, .9)
    c = w.frame(-56, 69, -117, 0)                                                    # carpets and the flat
    W(c, (1, -16, 6, -12, 2), 'e', -14.0, 'rack_cloth', .95); W(c, (1, -16, 6, -12, 2), 'w', -15.2, 'broom'); r = (8, -16, 12, -12, 2); W(c, r, 's', 11.4, 'rack_cloth', .9); P(c, 9.0, 2, -14.9, 'boxes', 0, .8)
    r = (1, -8, 7, -2, 7); W(c, r, 'n', 5.0, 'vitrine_powder', .95); P(c, 1.8, 7, -2.7, 'laundry', 0, .75); P(c, 1.7, 7, -7.4, 'vase_mixed', 0, 1.2); W(c, r, 'w', -3.2, 'dial', .5, 1.3); P(c, 6.5, 10.9, -5.6, 'bird_cage_small', 0, None, on='ceiling'); P(c, 5.0, 7, -3.0, 'toy_monkey_drum', 200, .45)
    r = (9, -8, 12, -2, 7); W(c, r, 'w', -6.9, 'rack_kitchen', .9); P(c, 10.8, 10.9, -4.6, 'herbs', 90, .8, on='ceiling'); P(c, 12.4, 7, -3.4, 'broom', 90, .9); c.set(9, 7, -2, 'decorated_pot')
    r = (1, -16, 5, -10, 7); W(c, r, 'w', -13.6, 'washstand'); P(c, 4.6, 7, -15.4, 'boxes', 0, .7); W(c, r, 's', 1.9, 'hang_b', .6, 1.)
    r = (7, -13, 12, -10, 7); W(c, r, 's', 8.0, 'puppets', .8, 1.2); P(c, 11.0, 10.9, -11.2, 'aeroplane_toy', 40, .35, on='ceiling'); P(c, 7.6, 7, -10.6, 'clown', 200, .6)
    c = w.frame(-70, 69, -117, 0)                                                    # booths
    P(c, 2.2, 5.9, -8.0, 'herbs', 20, .6, on='ceiling'); W(c, (9, -10, 12, -7, 2), 'n', 11.4, 'rack_junk', .8); P(c, 9.6, 2, -2.6, 'cushions', 180, .6); W(c, (9, -16, 12, -12, 2), 's', 11.0, 'hand', .7, 1.2)


def north_west(w):
    c = w.frame(-86, 69, -117, 0)                                                    # gambling
    r = (7, -9, 14, -2, 2); W(c, r, 'e', -7.9, 'mirror', 1., .9); W(c, r, 'w', -6.8, 'vitrine_scent'); P(c, 13.6, 2, -2.8, 'tabouret', 0, .9); P(c, 13.6, 2.62, -2.8, 'wine', 200, .4); P(c, 12.6, 2, -2.9, 'bentwood_chair', 270); P(c, 9.0, 2, -7.4, 'cockpit_scale', 20, .5)
    r = (9, -16, 14, -11, 2); P(c, 13.6, 2, -11.7, 'screen', 200, .8); P(c, 9.6, 2, -12.4, 'boxes', 90, .7); W(c, r, 'n', 12.2, 'hang_a', .8, .9)
    r = (1, -16, 7, -10, 2); W(c, r, 'e', -15.0, 'rack_ware', .9); P(c, 3.6, 2, -10.6, 'broom', 180, .9)
    r = (7, -9, 14, -2, 7); W(c, r, 'e', -6.6, 'rack_pawn', 1.); P(c, 12.4, 7, -2.8, 'screen', 190, .85); P(c, 8.0, 7, -3.0, 'tabouret', 0, .9); P(c, 8.0, 7.62, -3.0, 'dice', 0, .5); P(c, 8.9, 7, -5.0, 'tabouret', 0, .8); P(c, 8.9, 7.55, -5.0, 'tray', 0, .4); P(c, 13.4, 7, -3.6, 'boxes', 90, .8); P(c, 12.2, 7, -5.4, 'rug_d', 0, .75); c.set(7, 7, -2, 'potted_azalea_bush')
    r = (1, -8, 5, -2, 7); W(c, r, 'w', -5.4, 'washstand'); W(c, r, 'e', -5.6, 'scarves', .7, 1.); P(c, 2.6, 7, -2.8, 'laundry', 0, .8); P(c, 3.4, 7, -7.4, 'dummy_dress', 0, .9); P(c, 1.7, 7, -2.7, 'boxes', 200, .7)
    r = (1, -16, 14, -11, 7); W(c, r, 's', 6.6, 'rack_junk', 1.); W(c, r, 'n', 11.8, 'rack_junk', .95); P(c, 8.4, 7, -14.6, 'dummy_suit', 20, .95); P(c, 5.0, 7, -12.2, 'boxes', 160, .9); P(c, 10.0, 7, -12.0, 'ducks', 170, .55)
    c = w.frame(-96, 69, -117, 0)                                                    # barber
    r = (1, -8, 8, -2, 2); F.hat_stand(c, 8, 2, -7, 'hat_straw'); P(c, 8.3, 2, -2.7, 'tabouret', 0, .8); P(c, 8.3, 2.55, -2.7, 'book_stack', 60, .4); P(c, 1.7, 2, -10.7, 'broom', 200, .9); c.set(5, 2, -13, 'potted_fern')
    P(c, 1.8, 2, -4.6, 'vase_white', 0, 1.2); c.set(1, 2, -2, 'potted_flowering_azalea_bush')
    c = w.frame(-109, 69, -117, 0)                                                   # photographer
    r = (1, -5, 11, -2, 2); P(c, 10.9, 2, -2.6, 'vase_dry', 0, 1.2); P(c, 1.8, 2, -4.4, 'boxes', 0, .7); W(c, r, 's', 9.0 - .6, 'photos', .8, 1.6); r = (1, -16, 7, -7, 2); P(c, 1.9, 2, -15.2, 'screen', 60, .85); P(c, 6.9, 2, -14.6, 'boxes', 330, .8); W(c, r, 'e', -11.0 + .2, 'photos', .8, 2.2); P(c, 2.2, 2, -9.4, 'toy_ballerina', 60, .8); W(c, r, 'w', -7.6, 'dial', .5, 1.6)
    c = w.frame(-118, 69, -117, 0)                                                   # pawnshop
    r = (1, -9, 7, -2, 2); W(c, r, 'w', -6.4 + .2, 'rack_pawn', .95); P(c, 7.2, 2, -5.4, 'boxes', 90, .85); P(c, 4.0, 5.9, -2.8, 'bird_cage_small', 20, None, on='ceiling'); P(c, 6.4, 5.9, -5.6, 'umbrella', 0, .5, on='ceiling')
    r = (1, -16, 7, -11, 2); W(c, r, 'e', -15.2, 'rack_pawn', 1.); W(c, r, 'e', -11.9, 'washstand'); P(c, 5.0, 2, -14.2, 'boxes', 20, .9); P(c, 2.2, 2, -13.4, 'suitcase_gypsy', 40)
    r = (1, -16, 7, -2, 7); W(c, r, 'w', -14.0, 'rack_pawn'); W(c, r, 'e', -13.0 - .2, 'rack_junk'); W(c, r, 'w', -11.0, 'vitrine_clocks'); W(c, r, 'e', -7.9 - .2, 'rack_ware'); W(c, r, 's', 4.0, 'vitrine_boxes', .95); P(c, 5.7, 7, -15.0, 'boxes', 30, .9); P(c, 2.6, 7, -9.0, 'horse', 60, 1.); P(c, 5.4, 7, -11.6, 'screen', 80, .9); P(c, 2.4, 7, -5.2, 'dummy_dress', 200, .95); P(c, 5.6, 7, -6.0, 'boxes', 260, .7); P(c, 4.6, 10.9, -13.2, 'puppets', 10, .8, on='ceiling'); P(c, 3.4, 7, -14.0, 'book_stack', 0, .6); P(c, 4.2, 7, -10.2, 'chamberpot_gold', 20, .4); P(c, 5.0, 7, -8.6, 'music_box', 200); P(c, 3.0, 7, -6.8, 'accordion', 20)
    c = w.frame(-138, 69, -117, 0)                                                   # wreaths
    r = (1, -8, 11, -2, 2); W(c, r, 'e', -6.6 + .2, 'rack_junk', .95); P(c, 7.0, 5.9, -5.6, 'scarves', 0, .8, on='ceiling'); P(c, 3.4, 5.9, -5.8, 'herbs', 20, .7, on='ceiling'); P(c, 2.0, 2, -2.7, 'boxes', 190, .85); P(c, 8.8, 2, -5.6, 'laundry', 0, .8); P(c, 9.4, 2, -2.6, 'vase_dry', 0, 1.2); W(c, r, 'w', -6.2, 'cross_b', .8, .2)
    r = (1, -16, 6, -10, 2); W(c, r, 'e', -11.0 - .6, 'rack_ware', .9); P(c, 1.6, 2, -13.2, 'boxes', 80, .75); W(c, r, 's', 5.6, 'cross_a', .7, 0); W(c, r, 's', 1.6, 'cross_c', .65, 0)
    r = (8, -16, 11, -10, 2); W(c, r, 'e', -12.6 - .6, 'washstand'); P(c, 9.0, 2, -10.7, 'laundry', 0, .8); P(c, 9.6, 2, -15.0, 'boxes', 10, .6)
    c = w.frame(-150, 69, -117, 0)                                                   # tailor
    r = (1, -9, 10, -2, 2); W(c, r, 'w', -6.8, 'rack_junk'); W(c, r, 'e', -3.0 - .1, 'rack_junk', .9); P(c, 2.6, 2, -3.0, 'boxes', 200, .9); P(c, 6.0, 2, -7.6, 'laundry', 0, .8); P(c, 8.6, 5.9, -6.4, 'cobweb', 30, .8, on='ceiling')
    r = (7, -16, 10, -11, 2); W(c, r, 'w', -12.4, 'washstand'); P(c, 9.8, 2, -13.4, 'boxes', 280, .75); W(c, r, 's', 9.6, 'hang_d_old', .7, .7); P(c, 8.4, 2, -13.6, 'rug_f', 0, .8)
    r = (1, -16, 5, -11, 2); W(c, r, 'w', -13.8, 'rack_junk', .95); P(c, 3.0, 2, -11.6, 'umbrella', 40, .6)


def south(w):
    c = w.frame(-53, 69, -107, 2)                                                    # hardware
    r = (1, -7, 12, -2, 2); W(c, r, 'w', -2.9 + .1, 'broom'); W(c, r, 'e', -5.2, 'rack_ware'); P(c, 6.2, 2, -3.4, 'handcart', 40, .85); r = (1, -14, 7, -9, 2); W(c, r, 'w', -10.8, 'rack_ware'); W(c, r, 'n', 4.2, 'rack_ware', .95); W(c, r, 'e', -10.0, 'toolboard', .8, 1.); r = (9, -14, 12, -9, 2); W(c, r, 'w', -13.0, 'rack_junk', .9); P(c, 12.3, 2, -10.4, 'boxes', 100, .7)
    r = (1, -14, 12, -4, -3); W(c, r, 's', 2.4, 'rack_junk'); W(c, r, 'w', -5.2 - .4, 'rack_ware', .95); W(c, r, 'e', -7.0, 'rack_junk', .95); P(c, 6.0, -3, -9.0, 'boxes', 30, .9); P(c, 3.6, -3, -11.6, 'crate_toys', 60, 1.)
    c = w.frame(-67, 69, -107, 2)                                                    # birds against clocks
    r = (1, -9, 9, -2, 2); W(c, r, 'e', -7.0 + .2, 'cuckoo_clock', None, 2.0); W(c, r, 'e', -5.4, 'wall_clock', None, 1.8); W(c, r, 'w', -3.4, 'necklaces', .8, .9); P(c, 5.4, 2, -7.6, 'boxes', 20, .8); r = (1, -14, 5, -11, 2); P(c, 1.8, 2, -11.7, 'boxes', 200, .7); W(c, r, 'e', -12.6 - .3, 'vitrine_clocks', .9); P(c, 3.0, 2, -12.4, 'rug_b', 90, .8); r = (7, -14, 9, -11, 2); W(c, r, 'w', -12.0 + .4, 'broom', .9)
    c = w.frame(-78, 69, -107, 2)                                                    # shoes
    r = (1, -8, 8, -2, 2); P(c, 7.6, 2, -7.2, 'boxes', 90, .8); P(c, 6.6, 2, -7.3, 'boxes', 0, .7); P(c, 2.8, 2, -4.6, 'boots', 60, .6); P(c, 5.6, 2, -2.8, 'slippers', 160, .6)
    r = (1, -14, 8, -10, 2); W(c, r, 's', 4.6, 'rack_junk', .95); P(c, 7.6, 2, -12.6, 'boxes', 80, .8)
    r = (1, -8, 8, -2, 7); W(c, r, 'w', -4.0, 'washstand'); P(c, 1.7, 7, -2.8, 'laundry', 0, .8); P(c, 6.2, 7, -7.4, 'boxes', 10, .7); W(c, r, 's', 4.6, 'hang_c', .6, 1.); P(c, 5.7, 7, -4.2, 'bentwood_chair', 90); P(c, 3.2, 7, -4.3, 'bentwood_chair', 270); r = (1, -14, 8, -10, 7); W(c, r, 's', 4.4, 'rack_junk'); P(c, 5.6, 7, -11.0, 'boxes', 40, .8); P(c, 2.6, 7, -10.9, 'boots', 30, .7)
    c = w.frame(-88, 69, -107, 2)                                                    # spices
    r = (1, -8, 10, -2, 2); W(c, r, 'e', -3.0, 'rack_kitchen', .95); W(c, r, 'w', -7.2, 'broom', .9); P(c, 7.6, 5.9, -5.0, 'herbs', 0, 1., on='ceiling'); P(c, 3.6, 5.9, -6.8, 'herbs', 90, .8, on='ceiling'); P(c, 8.0, 2, -4.4, 'cushions', 20, .7); P(c, 7.4, 2, -3.2, 'sacks', 200, .8); r = (1, -14, 6, -10, 2); W(c, r, 's', 1.9, 'rack_kitchen', .9); P(c, 5.4, 2, -10.5, 'laundry', 0, .8); c.set(3, 2, -14, 'potted_azalea_bush'); c.set(1, 2, -12, 'potted_flowering_azalea_bush') if c.is_air(1, 2, -12) else None; r = (8, -14, 10, -10, 2); P(c, 8.6, 2, -10.6, 'boxes', 160, .6)


def south_west(w):
    c = w.frame(-100, 69, -107, 2)                                                   # swimmers
    r = (1, -9, 10, -2, 2); W(c, r, 'e', -5.4, 'rack_junk'); W(c, r, 'w', -7.8, 'broom'); P(c, 3.6, 2, -7.4, 'boxes', 30, .8); P(c, 6.4, 5.9, -3.6, 'herbs', 0, .8, on='ceiling'); r = (1, -14, 10, -11, 2); W(c, r, 's', 8.0 - .2, 'rack_junk', .9); P(c, 2.2, 2, -11.4 + .2, 'boxes', 190, .8)
    r = (1, -7, 6, -2, 7); P(c, 1.8, 7, -3.0, 'laundry', 0, .8); W(c, r, 'w', -6.0, 'dial', .5, 1.4); P(c, 5.6, 10.9, -5.8, 'bird_cage_small', 0, None, on='ceiling'); r = (8, -7, 10, -2, 7); P(c, 9.4, 10.9, -5.4, 'herbs', 0, .7, on='ceiling'); W(c, r, 'w', -2.9, 'rack_kitchen', .85)
    r = (1, -14, 6, -9, 7); W(c, r, 'w', -11.0, 'washstand'); P(c, 4.6, 7, -9.7, 'laundry', 0, .75); W(c, r, 'e', -13.0, 'hang_f', .5, 1.2); r = (8, -14, 10, -9, 7); W(c, r, 'e', -10.4, 'rack_ware', .9); P(c, 8.7, 7, -9.7, 'boxes', 170, .6)
    c = w.frame(-112, 69, -107, 2)                                                   # mouldy cloth
    r = (1, -9, 11, -2, 2); W(c, r, 'w', -6.8, 'rack_junk'); W(c, r, 'e', -5.6 - .2, 'rack_junk', .95); P(c, 3.6, 2, -7.4, 'boxes', 20, .8); P(c, 9.6, 5.9, -5.4, 'cobweb', 60, 1., on='ceiling'); r = (1, -14, 5, -11, 2); W(c, r, 'e', -11.9, 'washstand'); P(c, 3.0, 2, -13.4, 'boxes', 0, .6); W(c, r, 's', 4.6, 'hang_b_old', .6, .9); r = (7, -14, 11, -11, 2); W(c, r, 'w', -13.2, 'rack_junk', .9); P(c, 9.2, 2, -11.5, 'boxes', 200, .75)
    c = w.frame(-134, 69, -107, 2)                                                   # the last bar
    r = (1, -7, 8, -2, 2); P(c, 7.8, 2, -2.8, 'boxes', 220, .8); P(c, 2.4, 2, -5.4 - .8, 'broom', 0, .9); P(c, 4.4, 5.9, -3.4, 'herbs', 0, .8, on='ceiling'); F.table_round(c, 4, 2, -3, 'spruce'); P(c, 4.5, 2.95, -2.5, 'coffee_cup'); P(c, 5.5, 2, -2.6, 'bentwood_chair', 80)
    r = (1, -14, 4, -9, 2); W(c, r, 'e', -12.2, 'washstand'); P(c, 1.7, 2, -9.7, 'laundry', 0, .7); r = (6, -14, 8, -9, 2); W(c, r, 'w', -11.0, 'rack_kitchen', .9)


def crespi(w):
    P(w, 12.4, 71, -84.6, 'boxes', 190, .9); P(w, 11.6, 71, -85.8, 'broom', 270, .9); P(w, 14.4, 71, -86.0, 'boxes', 100, .7)                                       # packing room
    r = (-3, -90, 4, -84, 77); W(w, r, 'w', -87.9, 'rack_junk', .95); P(w, 1.8, 77, -84.8, 'boxes', 190, .8); P(w, 3.7, 77, -89.4, 'crate_toys', 90, .8); W(w, r, 'n', 3.6, 'dial', .6, 1.4)
    P(w, 2.0, 77, -86.2, 'tabouret', 0, 1.); P(w, 2.0, 77.7, -86.2, 'mantel', 200, .5)
    r = (10, -82, 14, -75, 77); W(w, r, 'w', -80.4, 'washstand'); P(w, 13.9, 77, -76.8, 'boxes', 280, .55)
    r = (6, -90, 14, -84, 77); W(w, r, 'e', -85.6, 'vitrine_boxes', .95); P(w, 13.4, 77, -84.7, 'boxes', 200, .7); P(w, 8.6, 77, -84.7, 'clown', 190, 1.)
    r = (-3, -82, 8, -69, 77); W(w, r, 'e', -77.4, 'violin', .8, 1.2); W(w, r, 'e', -76.6, 'mandolin', .75, 1.2); W(w, r, 'w', -73.0, 'sunburst', .6, 1.3); W(w, r, 's', 7.4, 'dial', .7, 1.3); P(w, -2.3, 77, -77.9, 'vase_white', 0, 1.1)
    r = (10, -90, 14, -84, 71); W(w, (11, -90, 14, -84, 71), 'w', -88.4, 'rack_junk', .9)
    # clockwork in the tower: three wheels that stopped
    for x, y, z, k, yw in ((-2.6, 84.4, -68.2, .9, 30), (-3.6, 84.0, -69.6, .75, 100)): P(w, x, y, z, 'gear', yw, k)
    r = (10, -73, 14, -69, 77); P(w, 12.6, 80.9, -72.2, 'herbs', 0, .8, on='ceiling')


def roofs(w):
    """Flat roofs have a life of their own: washing, pots, a chair for the evening."""
    for ox, oz, t, y, L in ((-31, -117, 0, 9, (('sheets_line', 6, -6, 0), ('bentwood_chair', 3, -3.5, 200), ('boxes', 9.6, -14, 40))), (-42, -117, 0, 12, (('sheets_line', 5.5, -9, 90), ('wicker_rocking_chair', 3, -4, 330))), (-96, -117, 0, 9, (('sheets_line', 5, -7, 0), ('laundry', 7.6, -10, 0))),
                            (-78, -107, 2, 12, (('sheets_line', 5, -8, 90), ('cushions', 3, -4, 0))), (-5, -100, 1, 12, (('sheets_line', 4.5, -8, 0), ('laundry', 2, -10, 0))), (-88, -107, 2, 8, (('wicker_rocking_chair', 9.4, -3, 330), ('water_pipe', 8.4, -3, 0)))):
        c = w.frame(ox, 69, oz, t)
        for n, x, z, yw in L: P(c, x, y, z, n, yw)
        for x, z, p in ((1, -2, 'potted_fern'), (2, -2, 'potted_azalea_bush'), (1, -3, 'potted_cactus')): c.is_air(x, y, z) and not c.is_air(x, y - 1, z) and c.set(x, y, z, p)
    F.dovecote(w, 12, 83, -86, doves=3); P(w, 8, 83, -86.4, 'sheets_line', 20, 1.); P(w, 12.4, 83, -72.4, 'wicker_rocking_chair', 330); P(w, 11.4, 83, -72.2, 'tabouret'); P(w, 11.4, 83.55, -72.2, 'zither', 330, .5)
    A.pergola(w.frame(-3, 82, -84, 0), 7, 5, 3, 'dark_oak')
    P(w, .5, 83, -86.5, 'rug_c', 90, 1.); P(w, .5, 83, -87.6, 'divan_blue', 0, .95); P(w, .5, 83, -86.0, 'tabouret'); P(w, .5, 83.55, -86.0, 'tray', 0, .5)
    for x, z in ((14, -70), (13, -70), (14, -71), (-3, -89), (-3, -88)): w.set(x, 83, z, ('potted_flowering_azalea_bush', 'potted_fern', 'potted_oxeye_daisy')[(x + z) % 3])


def backs(w):
    """The sides nobody advertises: plaster, shut windows, creepers."""
    from . import flora
    r = w.rng
    for ox, W_, D, H, st, sch, wear in ((-31, 13, 18, 8, 'cal', 'turquesa', .3), (-42, 11, 18, 11, 'cal', 'ocre', .4), (-56, 14, 18, 11, 'cal', 'coral', .4), (-70, 14, 18, 7, 'cal', 'malva', .5), (-86, 16, 18, 11, 'clapboard', 'almagre', .4), (-96, 10, 15, 8, 'cal', 'cal_anil', .3), (-109, 13, 18, 7, 'cal', 'cal_tierra', .45), (-118, 9, 18, 11, 'cal', 'oliva', .6), (-138, 13, 18, 7, 'cal', 'cal_verde', .8), (-150, 12, 18, 7, 'clapboard', 'gris', .85)):
        c = w.frame(ox, 69, -117, 0); outer(c, 0, -(D - 1), W_ - 1, -(D - 1), 1, H, 'n', st, sch, wear)
        for x in range(2, W_ - 1, 4):
            for y in (3, 8):
                if y + 1 < H and r.random() < .75: [c.set(x, y + j, -D, S(('spruce_trapdoor', 'warped_trapdoor', 'dark_oak_trapdoor')[(x + y) % 3], facing='north', open=True)) for j in (0, 1)]; c.set(x, y - 1, -D, S('spruce_trapdoor', facing='north', half='top'))
        if sch in ('coral', 'oliva', 'cal_verde', 'gris', 'malva'): flora.wall_vines(w, flora.wall_cells(w, ox, 70, -118 - D + 1, ox + W_ - 1, 69 + H - 1, -118 - D + 1, 'north'), .3, 3)
    for ox, W_, D, H, st, sch, wear in ((-53, 14, 16, 8, 'brick', 'cal_tierra', .4), (-67, 11, 16, 8, 'cal', 'naranja', .45), (-78, 10, 16, 11, 'cal', 'rosa', .5), (-88, 12, 16, 7, 'cal', 'ocre', .5), (-100, 12, 16, 11, 'cal', 'celeste', .7), (-112, 13, 16, 7, 'cal', 'oliva', .85), (-134, 10, 16, 7, 'cal', 'cal_verde', .75)):
        c = w.frame(ox, 69, -107, 2); outer(c, 0, -(D - 1), W_ - 1, -(D - 1), 1, H, 'n', st, sch, wear)
    c = w.frame(-118, 69, -117, 0); outer(c, 0, -17, 0, 0, 1, 11, 'w', 'cal', 'oliva', .6)                 # along the cemetery path
    c = w.frame(-138, 69, -117, 0); outer(c, 12, -17, 12, 0, 1, 7, 'e', 'cal', 'cal_verde', .7)
    c = w.frame(-150, 69, -117, 0); outer(c, 0, -17, 0, 0, 1, 7, 'w', 'clapboard', 'gris', .85)
    c = w.frame(-134, 69, -107, 2); outer(c, 9, -15, 9, 0, 1, 7, 'e', 'cal', 'cal_verde', .7)
    c = w.frame(-5, 69, -100, 1); outer(c, 0, -13, 8, -13, 1, 11, 'n', 'cal', 'cal_almagre', .25)
    c = w.frame(-5, 69, -116, 1); outer(c, 0, -19, 15, -19, 1, 11, 'n', 'cal', 'crema', .3); outer(c, 0, -19, 0, -9, 1, 11, 'w', 'cal', 'crema', .25); outer(c, 15, -19, 15, -9, 1, 11, 'e', 'cal', 'crema', .25)


def street(w):
    G = 69
    P(w, -12.4, G + 1, -92.6, 'handcart', 80, 1.); P(w, -70.4, G + 1, -113.6, 'handcart', 350, 1.); P(w, -111.0, G + 1, -113.4, 'boxes', 200, 1.)
    for x, z, n, yw, k in ((-52.6, -115.4, 'rolls', 10, .9), (-46.2, -115.4, 'cushions', 30, .9), (-90, -108.6 + .2, 'sacks', 180, .9), (-96.4, -108.6, 'sacks', 170, .8), (-82.4, -108.5, 'slipper_rack', 180, .72), (-64.4, -108.5, 'rack_ware', 180, .9), (-29.4, -115.4, 'lamp_table', 0, 1.), (-115.2, -115.4, 'boxes', 20, .9), (-107.6, -108.5, 'mango_basket', 0, None), (-22.6, -115.3, 'vase_mixed', 0, 1.3), (-15.0, -115.3, 'vase_white', 0, 1.3)):
        P(w, x, G + 1.5, z, n, yw, k)
