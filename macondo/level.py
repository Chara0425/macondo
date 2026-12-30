"""level.dat of the save. spawn = (x, y, z, yaw, pitch)."""
import os
import time

from . import nbt
from .save import DATA_VERSION

B = nbt.Byte
RULES_OFF = ['spawn_wandering_traders', 'spawn_monsters', 'spawn_mobs', 'spawn_phantoms', 'spawn_patrols', 'spawn_wardens', 'raids', 'mob_griefing', 'tnt_explodes', 'spread_vines', 'advance_time',
             'advance_weather', 'show_advancement_messages', 'show_death_messages', 'fall_damage', 'fire_damage', 'drowning_damage', 'freeze_damage', 'command_block_output', 'log_admin_commands',
             'send_command_feedback', 'block_drops', 'mob_drops', 'entity_drops', 'locator_bar', 'projectiles_can_break_blocks', 'water_source_conversion', 'spawner_blocks_work',
             'allow_entering_nether_using_portals']
RULES_ON = ['immediate_respawn', 'keep_inventory', 'forgive_dead_players', 'natural_health_regeneration', 'command_blocks_work', 'global_sound_events', 'spectators_generate_chunks']


def write_level(folder, name, spawn, game_type=2, day_time=23200, packs=('file/macondo',), rules=None):
    r = {f'minecraft:{k}': B(0) for k in RULES_OFF} | {f'minecraft:{k}': B(1) for k in RULES_ON}
    r |= {'minecraft:random_tick_speed': 0, 'minecraft:fire_spread_radius_around_player': 0, 'minecraft:respawn_radius': 0, 'minecraft:max_entity_cramming': 0,
          'minecraft:players_sleeping_percentage': 101, 'minecraft:max_snow_accumulation_height': 0, 'minecraft:max_command_sequence_length': 200000, 'minecraft:max_block_modifications': 400000}
    r |= rules or {}
    layers = [('bedrock', 1), ('deepslate', 63), ('stone', 47), ('gravel', 3), ('water', 13)]            # open sea around the map: y -64 .. 62
    flat = {'features': B(0), 'lakes': B(0), 'biome': 'minecraft:ocean', 'structure_overrides': [], 'layers': [{'block': 'minecraft:' + b, 'height': h} for b, h in layers]}
    noise = lambda k: {'type': f'minecraft:the_{k}', 'generator': {'type': 'minecraft:noise', 'settings': f'minecraft:{k}', 'biome_source': {'type': 'minecraft:multi_noise', 'preset': 'minecraft:nether'} if k == 'nether' else {'type': 'minecraft:the_end'}}}
    d = {'DataVersion': DATA_VERSION, 'version': 19133, 'Version': {'Id': DATA_VERSION, 'Name': '1.21.11', 'Series': 'main', 'Snapshot': B(0)}, 'LevelName': name, 'initialized': B(1),
         'allowCommands': B(1), 'hardcore': B(0), 'Difficulty': B(0), 'DifficultyLocked': B(0), 'GameType': game_type, 'Time': nbt.Long(0), 'DayTime': nbt.Long(day_time), 'raining': B(0), 'thundering': B(0),
         'rainTime': 1000000000, 'thunderTime': 1000000000, 'clearWeatherTime': 0, 'WasModded': B(0), 'ServerBrands': ['vanilla'], 'WanderingTraderSpawnChance': 25, 'WanderingTraderSpawnDelay': 24000,
         'DragonFight': {'NeedsStateScanning': B(1), 'DragonKilled': B(0), 'PreviouslyKilled': B(0)}, 'enabled_features': ['minecraft:vanilla'],
         'ScheduledEvents': [], 'CustomBossEvents': {}, 'game_rules': r, 'LastPlayed': nbt.Long(int(time.time() * 1000)),
         'spawn': {'pos': nbt.IntArray([int(v // 1) for v in spawn[:3]]), 'yaw': nbt.Float(spawn[3]), 'pitch': nbt.Float(spawn[4]), 'dimension': 'minecraft:overworld'},
         'Player': {'DataVersion': DATA_VERSION, 'Dimension': 'minecraft:overworld', 'Pos': [nbt.Double(v) for v in spawn[:3]], 'Rotation': [nbt.Float(spawn[3]), nbt.Float(spawn[4])], 'playerGameType': game_type,
                    'Health': nbt.Float(20), 'foodLevel': 20, 'foodSaturationLevel': nbt.Float(20), 'SelectedItemSlot': 0, 'Inventory': []},
         'DataPacks': {'Enabled': ['vanilla', *packs], 'Disabled': ['minecart_improvements', 'redstone_experiments', 'trade_rebalance']},
         'WorldGenSettings': {'seed': nbt.Long(1967), 'generate_features': B(0), 'bonus_chest': B(0), 'dimensions': {
             'minecraft:overworld': {'type': 'minecraft:overworld', 'generator': {'type': 'minecraft:flat', 'settings': flat}}, 'minecraft:the_nether': noise('nether'), 'minecraft:the_end': noise('end')}}}
    os.makedirs(os.path.join(folder, 'data'), exist_ok=True)
    nbt.save_gz(os.path.join(folder, 'data', 'chunks.dat'), {'DataVersion': DATA_VERSION, 'data': {'tickets': [{'type': 'minecraft:forced', 'level': 31, 'chunk_pos': nbt.IntArray([int(spawn[0]) >> 4, int(spawn[2]) >> 4])}]}})
    nbt.save_gz(os.path.join(folder, 'level.dat'), {'Data': d})
