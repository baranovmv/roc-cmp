"""Audio loading and normalisation."""

import os
from math import gcd
from typing import Tuple

import numpy as np
import soundfile
from scipy.signal import resample_poly


class Audio:
    """Float samples in [-1, 1], shape (n_samples, n_channels), and the sample rate."""

    def __init__(self, samples: np.ndarray, rate: int):
        self.samples = samples
        self.rate = rate

    @property
    def duration(self) -> float:
        return len(self.samples) / self.rate

    @property
    def channels(self) -> int:
        return self.samples.shape[1]


def load_wav(path) -> Audio:
    if not os.path.exists(str(path)):
        raise FileNotFoundError("No such file: {}".format(path))
    try:
        x, rate = soundfile.read(str(path), dtype="float32", always_2d=True)
    except soundfile.LibsndfileError as e:
        raise ValueError("{}: {}".format(path, e))
    return Audio(x, int(rate))


def resample(samples: np.ndarray, src_rate: int, dst_rate: int) -> np.ndarray:
    if src_rate == dst_rate:
        return samples
    g = gcd(src_rate, dst_rate)
    out = resample_poly(samples, dst_rate // g, src_rate // g, axis=0)
    return out.astype(np.float32)


def match_channels(ref: np.ndarray, dump: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Make channel counts equal by downmixing both to mono if they differ."""
    if ref.shape[1] == dump.shape[1]:
        return ref, dump
    return ref.mean(axis=1, keepdims=True), dump.mean(axis=1, keepdims=True)
