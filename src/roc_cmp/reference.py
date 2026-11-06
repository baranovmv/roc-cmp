"""The reference WAV shipped with the package."""

import os
import sys
from typing import List, Tuple
import soundfile
import numpy as np

REFERENCE_NAME = "test_shot_sonata_no_14.mp3"


def reference_path(
    out_path: str | None = None, start: float | None = None, end: float | None = None
) -> bool:
    """Path of the bundled reference file; stream it and compare the received dump against it.

    With a .wav `out_path` the reference is decoded there; `start`/`end` (seconds) cut that piece out.
    """
    ref_file = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "sonata_no_14_moonlight.mp3"
    )
    ref_file = os.path.normpath(ref_file)
    if out_path is not None and out_path.endswith(".wav"):
        data, sr = soundfile.read(ref_file, dtype=np.float32, always_2d=True)  # keep channels and rate
        first = 0 if start is None else int(round(start * sr))
        last = len(data) if end is None else int(round(end * sr))
        if not 0 <= first < last:
            print(f"Empty or invalid cut: start={start}, end={end} (reference is {len(data) / sr:.3f}s)", file=sys.stderr)
            return False
        data = data[first:last]
        soundfile.write(out_path, data, sr, subtype="FLOAT")
        print(f"Saved {out_path} ({sr} Hz, {data.shape[1]} ch, {len(data) / sr:.3f}s)", file=sys.stderr)
        print(f"{os.path.abspath(out_path)}")
        return True
    elif out_path is not None:
        print(
            f"Reference file can be only saved in wav format (original channels and sample-rate, float32)", 
            file=sys.stderr
        )
        return False
    else:
        print(f"{ref_file}")
        return True
