#!/usr/bin/env python
# -*- coding: utf-8 -*-

# Part of the PsychoPy library
# Copyright (C) 2002-2018 Jonathan Peirce (C) 2019-2022 Open Science Tools Ltd.
# Distributed under the terms of the GNU General Public License (GPL).

from pathlib import Path
from psychopy.demos.coder import PluginDemos, scanFolder


class LabjackDemos(PluginDemos):
    """Coder demos provided by the psychopy-labjack plugin."""

    label = "LabJack"
    demos = scanFolder(Path(__file__).parent)
