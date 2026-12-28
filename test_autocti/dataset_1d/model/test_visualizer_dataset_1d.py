"""
The figures a model-fit outputs through the `Visualizer` of its analysis.

`test_plotter_dataset_1d.py` tests the figures themselves. These tests check which dataset
or fit goes to which folder, in particular when the analysis has a `dataset_full`.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest

import autocti as ac
import autofit as af


@pytest.fixture(name="analysis")
def make_analysis(dataset_1d_7, clocker_1d):
    return ac.AnalysisDataset1D(
        dataset=dataset_1d_7, clocker=clocker_1d, dataset_full=dataset_1d_7
    )


@pytest.fixture(name="instance")
def make_instance(traps_x1, ccd):
    model = af.Collection(cti=ac.CTI1D(trap_list=traps_x1, ccd=ccd))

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
        "subplot_dataset_fpr.png",
        "subplot_dataset_eper.png",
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
        "subplot_fit_fpr.png",
        "subplot_fit_eper.png",
    } <= names["fit_dataset"]


def test__visualize_combined(analysis, instance, tmp_path, plot_patch):
    analysis.Visualizer.visualize_combined(
        analyses=[analysis, analysis],
        paths=SimpleNamespace(image_path=tmp_path),
        instance=[instance, instance],
        during_analysis=True,
    )

    names = names_by_folder_from(plot_patch=plot_patch, image_path=tmp_path)

    assert set(names) == {"fit_dataset_combined", "fit_dataset_combined_full"}
    assert names["fit_dataset_combined"] == names["fit_dataset_combined_full"]
    assert {
        "subplot_data_list.png",
        "subplot_data_list_fpr.png",
    } <= names["fit_dataset_combined"]
