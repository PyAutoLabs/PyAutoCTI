import numpy as np


def masked_mean_from(array: np.ndarray, mask: np.ndarray, axis: int) -> np.ndarray:
    """
    The mean of an array over an axis, using only its unmasked entries.

    Entries of the result which have no unmasked values to average are NaN. This is an expected outcome (e.g. every
    pixel at the same distance from the charge injection is masked), therefore unlike `np.mean` it does not raise a
    `RuntimeWarning`.

    Parameters
    ----------
    array
        The array of values which are averaged.
    mask
        The mask of the array, where `True` entries are omitted from the mean.
    axis
        The axis over which the mean is taken.
    """
    unmasked = np.invert(mask)

    # As in `np.mean`, floats keep their precision and all other types are averaged as float64.
    dtype = array.dtype if np.issubdtype(array.dtype, np.floating) else float

    total = np.sum(array, axis=axis, where=unmasked, dtype=dtype)
    total_unmasked = np.sum(unmasked, axis=axis)

    # `total_unmasked` is finite, so the only invalid division is 0 / 0, i.e. no unmasked values.
    with np.errstate(invalid="ignore"):
        return np.true_divide(total, total_unmasked, out=total, casting="unsafe")
