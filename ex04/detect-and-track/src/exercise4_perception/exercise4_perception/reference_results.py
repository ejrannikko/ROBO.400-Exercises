"""Load fixed reference data for the recorded scene and small checks."""
from functools import lru_cache
from pathlib import Path
import numpy as np
from ament_index_python.packages import get_package_share_directory


@lru_cache(maxsize=1)
def _data():
    path = Path(get_package_share_directory('exercise4_perception')) / 'config/reference_results.npz'
    with np.load(path, allow_pickle=False) as archive:
        return {name: archive[name] for name in archive.files}


def reference_result(name):
    """Return a copy so notebook edits cannot alter later reference checks."""
    return _data()[name].copy()
