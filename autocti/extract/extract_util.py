import warnings

import numpy as np


def masked_mean_from(array: np.ndarray, mask: np.ndarray, axis: int) -> np.ndarray:
    """
    The mean of an array over an axis, using only its unmasked entries.

    Entries of the result which have no unmasked values to average are NaN. This is an expected outcome (e.g. every
    pixel at the same distance from the charge injection is masked), therefore the `RuntimeWarning` that
    `np.mean` raises for it is suppressed.

    Parameters
    ----------
    array
        The array of values which are averaged.
    mask
        The mask of the array, where `True` entries are omitted from the mean.
    axis
        The axis over which the mean is taken.
    """
    with np.errstate(invalid="ignore"), warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore", message="Mean of empty slice", category=RuntimeWarning
        )
        return np.mean(array, axis=axis, where=np.invert(mask))
