"""Audio effects modules."""
from effects.base import BaseEffect
from effects.normalize import NormalizeEffect
from effects.reverse import ReverseEffect
from effects.lowpass import LowpassEffect
from effects.highpass import HighpassEffect
from effects.delay import DelayEffect
from effects.gain import GainEffect

EFFECTS_REGISTRY = [
    NormalizeEffect,
    ReverseEffect,
    LowpassEffect,
    HighpassEffect,
    DelayEffect,
    GainEffect,
]

__all__ = [
    "BaseEffect",
    "EFFECTS_REGISTRY",
    "NormalizeEffect",
    "ReverseEffect",
    "LowpassEffect",
    "HighpassEffect",
    "DelayEffect",
    "GainEffect",
]
