"""
The figures a model-fit outputs through the `Visualizer` of its analysis.

`test_plotter_imaging_ci.py` tests the figures themselves. These tests check which dataset
or fit goes to which folder, in particular when the analysis has a `dataset_full`.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest

import autocti as ac
import autofit as af


@pytest.fixture(name="analysis")
def make_analysis(imaging_ci_7x7, parallel_clocker_2d):
    return ac.AnalysisImagingCI(
        dataset=imaging_ci_7x7, clocker=parallel_clocker_2d, dataset_full=imaging_ci_7x7
    )


@pytest.fixture(name="instance")
def make_instance(traps_x1, ccd):
    model = af.Collection(cti=ac.CTI2D(parallel_trap_list=traps_x1, parallel_ccd=ccd))

    return model.instance_from_prior_medians()


def names_by_folder_from(plot_patch, image_path):
    """
    The names of the figures output to every folder, checking none is output twice, as
    the second figure would overwrite the first.
    """
    assert len(plot_patch.paths) == len(set(plot_patch.paths))

    names_by_folder = {}
    for file_path in plot_patch.paths:
        folder, name = Path(file_path).relative_to(image_path).parts
        names_by_folder.setdefault(folder, set()).add(name)

    return names_by_folder


def test__visualize_before_fit(analysis, instance, tmp_path, plot_patch):
    analysis.visualize_before_fit(
        paths=SimpleNamespace(image_path=tmp_path), model=instance
    )

    names = names_by_folder_from(plot_patch=plot_patch, image_path=tmp_path)

    assert set(names) == {"dataset", "dataset_full"}
    assert names["dataset"] == names["dataset_full"]
    assert {
        "subplot_dataset.png",
        "subplot_1d_ci_parallel_fpr.png",
        "subplot_1d_ci_parallel_eper.png",
    } <= names["dataset"]


def test__visualize(analysis, instance, tmp_path, plot_patch):
    analysis.visualize(
        paths=SimpleNamespace(image_path=tmp_path),
        instance=instance,
        during_analysis=True,
    )

    names = names_by_folder_from(plot_patch=plot_patch, image_path=tmp_path)

    assert set(names) == {"fit_dataset", "fit_dataset_full"}
    assert names["fit_dataset"] == names["fit_dataset_full"]
    assert {
        "subplot_fit.png",
        "subplot_1d_fit_ci_parallel_fpr.png",
        "subplot_1d_fit_ci_parallel_eper.png",
    } <= names["fit_dataset"]
