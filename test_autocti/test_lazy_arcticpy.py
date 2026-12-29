"""
``import autocti`` must work without arcticpy (cti-upkeep ruling R2), and must not
import it where it is installed, because it costs more than autocti itself.

Each check without arcticpy runs in a fresh interpreter with ``sys.modules["arcticpy"] = None``,
which makes every ``import arcticpy`` raise ImportError exactly as on a machine
where it is not installed.
"""

import subprocess
import sys
import textwrap

_HIDE_ARCTICPY = "import sys\nsys.modules['arcticpy'] = None\n"


def _run(body: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-c", _HIDE_ARCTICPY + textwrap.dedent(body)],
        capture_output=True,
        text=True,
    )


def test_import_autocti_works_without_arcticpy():
    result = _run("""
        import autocti as ac

        ac.Dataset1D
        ac.Layout2DCI
        ac.Mask1D
        ac.Clocker1D
        ac.CTI1D
        print("ok")
        """)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().endswith("ok")


def test_reexported_arcticpy_name_raises_install_hint_without_arcticpy():
    result = _run("""
        import autocti as ac

        try:
            ac.TrapInstantCapture
        except ImportError as e:
            print("raised:", e)
        """)

    assert result.returncode == 0, result.stderr
    assert "raised:" in result.stdout
    assert "install_arcticpy.sh" in result.stdout


def test_clocker_raises_install_hint_without_arcticpy():
    result = _run("""
        import autocti as ac

        try:
            ac.Clocker1D(express=2)
        except ImportError as e:
            print("raised:", e)
        """)

    assert result.returncode == 0, result.stderr
    assert "install_arcticpy.sh" in result.stdout


def test_reexports_are_the_real_arcticpy_classes():
    import arcticpy
    import autocti as ac
    from autocti._arcticpy import REEXPORTS

    for name in REEXPORTS:
        assert getattr(ac, name) is getattr(arcticpy, name)

    from autocti import TrapInstantCapture

    assert TrapInstantCapture is arcticpy.TrapInstantCapture
    assert set(REEXPORTS) <= set(dir(ac))


def test_import_autocti_does_not_import_arcticpy():
    script = (
        "import sys, autocti; "
        "names = ('arcticpy', 'scipy.optimize', 'matplotlib.pyplot'); "
        "print([name for name in names if name in sys.modules])"
    )
    result = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "[]"


def test_constructor_annotations_are_the_real_arcticpy_classes():
    """PyAutoFit reads these to build a model."""
    import typing

    import arcticpy
    from autofit.mapper.prior_model.util import gather_namespaces

    import autocti as ac

    def hints(cls):
        namespaces = gather_namespaces(cls)
        return typing.get_type_hints(cls.__init__, namespaces, namespaces)

    assert hints(ac.CTI1D)["ccd"] == typing.Optional[arcticpy.CCDPhase]
    assert (
        hints(ac.CTI2D)["serial_trap_list"]
        == typing.Optional[typing.List[arcticpy.TrapInstantCapture]]
    )
    assert hints(ac.Clocker1D)["roe"] == typing.Optional[arcticpy.ROE]
    assert hints(ac.Clocker2D)["parallel_roe"] == typing.Optional[arcticpy.ROE]


def test_a_model_can_be_composed_without_arcticpy():
    """Results are loaded, and their models composed, where arcticpy is not installed."""
    result = _run("""
        import autofit as af
        import autocti as ac

        model = af.Model(ac.CTI2D)
        print(model.serial_ccd, "ok")
        """)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().endswith("None ok")
