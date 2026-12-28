import pytest
from os import path
import os
import shutil

from autonerves import conf
import autofit as af
import autocti as ac
from autonerves.conf import with_config
from autofit.non_linear.samples import Sample

_open_aggregators = []


@pytest.fixture(autouse=True)
def close_aggregators():
    """
    Close the database of every aggregator a test makes with `aggregator_from`.

    An open sqlite connection is otherwise dropped by the garbage collector, which
    raises a ResourceWarning in whichever later test happens to be running.
    """
    yield
    while _open_aggregators:
        session = _open_aggregators.pop().session
        session.close()
        session.get_bind().dispose()


@pytest.fixture(autouse=True)
def skip_visualization(monkeypatch):
    """
    Skip the figures a model-fit outputs, which take most of the time of these tests.

    They only inspect what is loaded from the database. The visualizers a fit calls
    are tested in `test_visualizer_dataset_1d.py` and `test_visualizer_imaging_ci.py`.
    """
    monkeypatch.setenv("PYAUTO_SKIP_VISUALIZATION", "1")


def post_cti_data_of_samples_from(analysis, model, samples):
    """
    The post-CTI data of every sample, computed without the aggregator.

    The samples must give different data, else a test which compares to one of them
    would also pass for a fit that uses the instance of another.
    """
    post_cti_data_list = [
        analysis.fit_via_instance_from(
            instance=model.instance_from_vector(vector=parameters)
        ).post_cti_data
        for parameters in samples.parameter_lists
    ]

    assert abs(post_cti_data_list[0] - post_cti_data_list[1]).max() > 0.1

    return post_cti_data_list


def clean(database_file):
    database_sqlite = path.join(conf.instance.output_path, f"{database_file}.sqlite")

    if path.exists(database_sqlite):
        os.remove(database_sqlite)

    result_path = path.join(conf.instance.output_path, database_file)

    if path.exists(result_path):
        shutil.rmtree(result_path)


@with_config(
    "general",
    "output",
    "samples_to_csv",
    value=True,
)
def aggregator_from(database_file, analysis, model, samples):
    result_path = path.join(conf.instance.output_path, database_file)

    clean(database_file=database_file)

    if isinstance(analysis, (list, tuple)):
        # Analysis summing was removed from PyAutoFit; multi-dataset fits are
        # expressed as a factor graph with the model shared across factors.
        # The samples are rebuilt against the global prior model, whose paths
        # carry per-factor prefixes.
        factor_list = [
            af.AnalysisFactor(prior_model=model, analysis=analysis_single)
            for analysis_single in analysis
        ]
        analysis = af.FactorGraphModel(*factor_list)
        model = analysis.global_prior_model

        sample_list = Sample.from_lists(
            model=model,
            parameter_lists=samples.parameter_lists,
            log_likelihood_list=samples.log_likelihood_list,
            log_prior_list=[0.0] * len(samples.log_likelihood_list),
            weight_list=samples.weight_list,
        )
        samples = ac.m.MockSamples(
            model=model,
            sample_list=sample_list,
            prior_means=[1.0] * model.prior_count,
        )

    search = ac.m.MockSearch(
        samples=samples, result=ac.m.MockResult(model=model, samples=samples)
    )
    search.paths = af.DirectoryPaths(path_prefix=database_file)
    search.fit(model=model, analysis=analysis)

    database_file = path.join(conf.instance.output_path, f"{database_file}.sqlite")

    agg = af.Aggregator.from_database(filename=database_file)
    _open_aggregators.append(agg)
    agg.add_directory(directory=result_path)

    return agg


@pytest.fixture(name="model_1d")
def make_model_1d():
    trap_0 = af.Model(ac.TrapInstantCapture)

    trap_list = [trap_0]

    # Without a notch every electron meets the traps, so the CTI depends on the sample.
    ccd = af.Model(ac.CCDPhase, well_notch_depth=0.0)

    return af.Collection(cti=af.Model(ac.CTI1D, trap_list=trap_list, ccd=ccd))


@pytest.fixture(name="samples_1d")
def make_samples_1d(model_1d):
    parameters = [model_1d.prior_count * [1.0], model_1d.prior_count * [10.0]]

    sample_list = Sample.from_lists(
        model=model_1d,
        parameter_lists=parameters,
        log_likelihood_list=[1.0, 2.0],
        log_prior_list=[0.0, 0.0],
        # All the weight is on the sample which is not the max likelihood one, so a test
        # can tell a draw from the PDF from the max likelihood instance.
        weight_list=[1.0, 0.0],
    )

    return ac.m.MockSamples(
        model=model_1d,
        sample_list=sample_list,
        prior_means=[1.0] * model_1d.prior_count,
    )


@pytest.fixture(name="model_2d")
def make_model_2d():
    trap_0 = af.Model(ac.TrapInstantCapture)

    trap_list = [trap_0]

    # Without a notch every electron meets the traps, so the CTI depends on the sample.
    ccd = af.Model(ac.CCDPhase, well_notch_depth=0.0)

    return af.Collection(
        cti=af.Model(ac.CTI2D, parallel_trap_list=trap_list, parallel_ccd=ccd)
    )


@pytest.fixture(name="samples_2d")
def make_samples_2d(model_2d):
    parameters = [model_2d.prior_count * [1.0], model_2d.prior_count * [10.0]]

    sample_list = Sample.from_lists(
        model=model_2d,
        parameter_lists=parameters,
        log_likelihood_list=[1.0, 2.0],
        log_prior_list=[0.0, 0.0],
        # All the weight is on the sample which is not the max likelihood one, so a test
        # can tell a draw from the PDF from the max likelihood instance.
        weight_list=[1.0, 0.0],
    )

    return ac.m.MockSamples(
        model=model_2d,
        sample_list=sample_list,
        prior_means=[1.0] * model_2d.prior_count,
    )
