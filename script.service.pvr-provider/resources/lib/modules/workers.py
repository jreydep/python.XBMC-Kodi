#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
PVR Provider Add-on - Thread Worker
Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import threading


# - --  ---   ------------------------------------------------------------
class Thread(threading.Thread):
    """Hilo ligero para ejecutar tareas concurrentes del grabber EPG."""

    def __init__(self, target, *args):
        self._target = target
        self._args = args
        threading.Thread.__init__(self)

    def run(self):
        self._target(*self._args)
