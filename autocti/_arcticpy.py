"""
Deferred access to arcticpy, the C++ arctic clocking code.

arcticpy ships only as source: building it needs GSL and a C++ toolchain, so it
is not a pip dependency of autocti. Importing it lazily means ``import autocti``
works without it — datasets, layouts, masks, plotting and loading results all
run — and only clocking, or the arcticpy classes autocti re-exports
(``ac.TrapInstantCapture``, ``ac.CCDPhase``, ``ac.ROE``, ...), need it. It also
keeps the import fast where arcticpy is installed: arcticpy loads
``scipy.optimize`` and ``matplotlib.pyplot``, over half the cost of autocti's own
import.
"""

import importlib
from types import ModuleType

INSTALL_HINT = (
    "autocti needs arcticpy (the arctic CTI clocking code) for this, and it is "
    "not installed. arcticpy has no wheel on PyPI, so install it with the "
    "PyAutoLabs recipe, which builds it from source (it needs GSL and a C++ "
    "compiler):\n\n"
    "    https://github.com/PyAutoLabs/PyAutoHeart/blob/main/.github/actions/install-arcticpy/install_arcticpy.sh\n\n"
    "See the autocti installation docs for the full steps."
)

# The arcticpy names autocti re-exports as part of its own public API.
REEXPORTS = (
    "ROE",
    "ROEChargeInjection",
    "CCD",
    "CCDPhase",
    "TrapInstantCapture",
    "TrapSlowCapture",
    "TrapInstantCaptureContinuum",
    "TrapSlowCaptureContinuum",
    "PixelBounce",
)


def arcticpy() -> ModuleType:
    """
    Return the arcticpy module, importing it on first use.

    Raises
    ------
    ImportError
        If arcticpy is not installed, with the install recipe in the message.
    """
    try:
        return importlib.import_module("arcticpy")
    except ImportError as e:
        raise ImportError(INSTALL_HINT) from e


def _placeholder(name: str):
    """
    Stand-in for an arcticpy class or function when arcticpy is not installed.

    It is a real class, so type hints that name it still evaluate (PyAutoFit
    reads constructor annotations to build models), and calling it raises the
    install hint.
    """

    def __new__(cls, *args, **kwargs):
        raise ImportError(INSTALL_HINT)

    return type(name, (), {"__new__": __new__, "__module__": "arcticpy"})


class _LazyArcticpy:
    """
    The arcticpy module, imported when an attribute of it is first used.

    Library modules write ``from autocti._arcticpy import lazy_arcticpy as arcticpy``
    and then use ``arcticpy.CCD(...)`` inside functions, as they would the module
    itself. If arcticpy is not installed, an attribute is a placeholder which raises
    the install hint when called.

    A module which names an arcticpy class in an annotation has ``from __future__
    import annotations``, so that the annotation is evaluated, and arcticpy imported,
    only when PyAutoFit reads it to build a model.
    """

    def __getattr__(self, name: str):
        if name.startswith("__"):
            raise AttributeError(name)
        try:
            module = arcticpy()
        except ImportError:
            return _placeholder(name)
        return getattr(module, name)


lazy_arcticpy = _LazyArcticpy()
