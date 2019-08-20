#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
PVR Provider Add-on - Channels & Stations Audit Utility (Python 2.7)
Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import json
import os
import uuid

SOURCES_DIR = os.path.join(os.path.dirname(__file__), 'resources', 'lib', 'sources')
CHANNELS_PATH = os.path.join(SOURCES_DIR, 'channels.json')
STATIONS_PATH = os.path.join(SOURCES_DIR, 'stations.json')


# - --  ---   ------------------------------------------------------------
def load_clean_json(filepath):
    """Carga un JSON tolerando líneas comentadas con // al inicio."""
    with open(filepath, 'r') as fp:
        clean_lines = [line for line in fp if not line.lstrip().startswith('//')]
    return json.loads(''.join(clean_lines))


# - --  ---   ------------------------------------------------------------
def audit_channels(channels, global_lcns):
    uuids = {}
    dlcns = {'sd': [], 'hd': []}
    nlcns = {'sd': [], 'hd': []}
    missing_epg = []

    for channel, data in channels.items():
        if not data.get('onid'):
            uuids[channel] = str(uuid.uuid1()).replace('-', '')

        sd = data.get('stream', {}).get('sd', {})
        hd = data.get('stream', {}).get('hd', {})

        sd_lcn = int(sd.get('lcn') or 0)
        hd_lcn = int(hd.get('lcn') or 0)

        if sd_lcn == 0:
            nlcns['sd'].append(channel)
        elif sd_lcn in global_lcns:
            dlcns['sd'].append((channel, sd_lcn))
        else:
            global_lcns.add(sd_lcn)

        if hd_lcn == 0:
            nlcns['hd'].append(channel)
        elif hd_lcn in global_lcns:
            dlcns['hd'].append((channel, hd_lcn))
        else:
            global_lcns.add(hd_lcn)

        has_stream = bool(sd.get('address') or hd.get('address'))
        epg_info = data.get('epg', {})
        has_epg = bool(epg_info.get('id') or epg_info.get('fallback'))
        if has_stream and not has_epg:
            missing_epg.append(channel)

    print ' [1] TELEVISION (channels.json)'
    print ' ---------------------------------'
    print '  - Total de canales      | %d' % len(channels)
    print '  - Canales sin UUID      | %d' % len(uuids)
    for c, new_id in uuids.items():
        print '                          | %s -> %s' % (c, new_id)

    print '  - Canales sin LCN       | %d sd, %d hd' % (len(nlcns['sd']), len(nlcns['hd']))
    for c in nlcns['sd']:
        print '                     [SD] | %s' % c
    for c in nlcns['hd']:
        print '                     [HD] | %s' % c

    print '  - LCN duplicados        | %d sd, %d hd' % (len(dlcns['sd']), len(dlcns['hd']))
    for c, lcn in dlcns['sd']:
        print '                     [SD] | LCN %d (%s)' % (lcn, c)
    for c, lcn in dlcns['hd']:
        print '                     [HD] | LCN %d (%s)' % (lcn, c)

    print '  - Con stream sin EPG    | %d' % len(missing_epg)
    for c in missing_epg:
        print '                          | %s' % c
    print ''


# - --  ---   ------------------------------------------------------------
def audit_stations(stations, global_lcns):
    uuids = {}
    dlcns = []
    nlcns = []

    for name, data in stations.items():
        if not data.get('onid'):
            uuids[name] = str(uuid.uuid1()).replace('-', '')

        lcn = int(data.get('lcn') or 0)
        if lcn == 0:
            nlcns.append(name)
        elif lcn in global_lcns:
            dlcns.append((name, lcn))
        else:
            global_lcns.add(lcn)

    print ' [2] RADIO (stations.json)'
    print ' ---------------------------------'
    print '  - Total de emisoras     | %d' % len(stations)
    print '  - Emisoras sin UUID     | %d' % len(uuids)
    for name, new_id in uuids.items():
        print '                          | %s -> %s' % (name, new_id)

    print '  - Emisoras sin LCN      | %d' % len(nlcns)
    for name in nlcns:
        print '                          | %s' % name

    print '  - LCN duplicados        | %d' % len(dlcns)
    for name, lcn in dlcns:
        print '                          | LCN %d (%s)' % (lcn, name)
    print ''


# - --  ---   ------------------------------------------------------------
if __name__ == '__main__':
    print '========================================='
    print ' PVR Provider channel & radio utility'
    print '=========================================\n'

    global_lcns = set()

    if os.path.isfile(CHANNELS_PATH):
        audit_channels(load_clean_json(CHANNELS_PATH), global_lcns)
    else:
        print '[AVISO] No se encontro %s\n' % CHANNELS_PATH

    if os.path.isfile(STATIONS_PATH):
        audit_stations(load_clean_json(STATIONS_PATH), global_lcns)
    else:
        print '[AVISO] No se encontro %s\n' % STATIONS_PATH
