"""Nominal scale and track gauge presets. Layout rules belong to each layout."""

from .model import Profile

OO = Profile("OO", 76.2, 16.5)
EM = Profile("EM", 76.2, 18.2)
P4 = Profile("P4", 76.2, 18.83)
STANDARD_PROFILES = (OO, EM, P4)
