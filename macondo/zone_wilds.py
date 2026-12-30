"""The places between and beyond: the founders' trail over the sierra with the great waterfall, old Riohacha on the east coast,
the ceiba of Neerlandia, the great swamp."""
import importlib
import os

PARTS = ('coast', 'trail', 'tree', 'swamp')


def build(w):
    w.tag = 'wilds'
    for p in os.environ.get('WILDS', ','.join(PARTS)).split(','): importlib.import_module('macondo.wilds_' + p).build(w)
