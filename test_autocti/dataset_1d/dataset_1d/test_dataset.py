from astropy.io import fits
import numpy as np
import os
from os import path
import pytest

import autocti as ac


def create_fits(fits_path, shape_1d=(7,)):
    hdu_list = fits.HDUList()
    hdu_list.append(fits.ImageHDU(np.ones(shape_1d)))
    hdu_list.writeto(path.join(fits_path, "3_ones.fits"))

    hdu_list = fits.HDUList()
    hdu_list.append(fits.ImageHDU(2.0 * np.ones(shape_1d)))
    hdu_list.writeto(path.join(fits_path, "3_twos.fits"))

    hdu_list = fits.HDUList()
    hdu_list.append(fits.ImageHDU(3.0 * np.ones(shape_1d)))
    hdu_list.writeto(path.join(fits_path, "3_threes.fits"))

    hdu_list = fits.HDUList()
    hdu_list.append(fits.ImageHDU(np.ones(shape_1d)))
    hdu_list.append(fits.ImageHDU(2.0 * np.ones(shape_1d)))
    hdu_list.append(fits.ImageHDU(3.0 * np.ones(shape_1d)))
    hdu_list.writeto(path.join(fits_path, "3_multiple_hdu.fits"))


def test__apply_mask__masks_arrays_correctly(dataset_1d_7):
    mask = ac.Mask1D.all_false(
        shape_slim=dataset_1d_7.data.shape_slim,
        pixel_scales=dataset_1d_7.data.pixel_scales,
    )

    mask[0] = True

    masked_dataset = dataset_1d_7.apply_mask(mask=mask)

    assert (masked_dataset.mask == mask).all()

    masked_data = dataset_1d_7.data
    masked_data[0] = 0.0

    assert (masked_dataset.data == masked_data).all()

    masked_noise_map = dataset_1d_7.noise_map
    masked_noise_map[0] = 0.0

    assert (masked_dataset.noise_map == masked_noise_map).all()

    assert (masked_dataset.pre_cti_data == dataset_1d_7.pre_cti_data).all()


def test__from_fits__load_all_data_components__has_correct_attributes(
    layout_7, tmp_path
):
    create_fits(fits_path=tmp_path)

    dataset = ac.Dataset1D.from_fits(
        pixel_scales=1.0,
        layout=layout_7,
        data_path=path.join(tmp_path, "3_ones.fits"),
        data_hdu=0,
        noise_map_path=path.join(tmp_path, "3_twos.fits"),
        noise_map_hdu=0,
        pre_cti_data_path=path.join(tmp_path, "3_threes.fits"),
        pre_cti_data_hdu=0,
    )

    assert (dataset.data.native == np.ones((7,))).all()
    assert (dataset.noise_map.native == 2.0 * np.ones((7,))).all()
    assert (dataset.pre_cti_data.native == 3.0 * np.ones((7,))).all()

    assert dataset.layout == layout_7


def test__from_fits__load_all_data_components__load_from_multi_hdu_fits(
    layout_7, tmp_path
):
    create_fits(fits_path=tmp_path)

    dataset = ac.Dataset1D.from_fits(
        pixel_scales=1.0,
        layout=layout_7,
        data_path=path.join(tmp_path, "3_multiple_hdu.fits"),
        data_hdu=0,
        noise_map_path=path.join(tmp_path, "3_multiple_hdu.fits"),
        noise_map_hdu=1,
        pre_cti_data_path=path.join(tmp_path, "3_multiple_hdu.fits"),
        pre_cti_data_hdu=2,
    )

    assert (dataset.data.native == np.ones((7,))).all()
    assert (dataset.noise_map.native == 2.0 * np.ones((7,))).all()
    assert (dataset.pre_cti_data.native == 3.0 * np.ones((7,))).all()

    assert dataset.layout == layout_7


def test__from_fits__noise_map_from_single_value(layout_7, tmp_path):
    create_fits(fits_path=tmp_path)

    dataset = ac.Dataset1D.from_fits(
        pixel_scales=1.0,
        layout=layout_7,
        data_path=path.join(tmp_path, "3_ones.fits"),
        data_hdu=0,
        noise_map_from_single_value=10.0,
        pre_cti_data_path=path.join(tmp_path, "3_threes.fits"),
        pre_cti_data_hdu=0,
    )

    assert (dataset.data.native == np.ones((7,))).all()
    assert (dataset.noise_map.native == 10.0 * np.ones((7,))).all()
    assert (dataset.pre_cti_data.native == 3.0 * np.ones((7,))).all()

    assert dataset.layout == layout_7


def test__from_fits__load_pre_cti_data_data_from_the_layout_ci_and_data(tmp_path):
    create_fits(fits_path=tmp_path)

    layout_ci = ac.Layout1D(shape_1d=(7,), region_list=[(0, 7)])

    dataset = ac.Dataset1D.from_fits(
        pixel_scales=1.0,
        layout=layout_ci,
        data_path=path.join(tmp_path, "3_ones.fits"),
        data_hdu=0,
        noise_map_path=path.join(tmp_path, "3_twos.fits"),
        noise_map_hdu=0,
        pre_cti_data_path=path.join(tmp_path, "3_threes.fits"),
        pre_cti_data_hdu=0,
    )

    assert (dataset.data.native == np.ones((7,))).all()
    assert (dataset.noise_map.native == 2.0 * np.ones((7,))).all()
    assert (dataset.pre_cti_data.native == 3.0 * np.ones((7,))).all()

    assert dataset.layout == layout_ci


def test__output_to_fits___all_arrays(layout_7, tmp_path):
    create_fits(fits_path=tmp_path)

    dataset = ac.Dataset1D.from_fits(
        pixel_scales=1.0,
        layout=layout_7,
        data_path=path.join(tmp_path, "3_ones.fits"),
        data_hdu=0,
        noise_map_path=path.join(tmp_path, "3_twos.fits"),
        noise_map_hdu=0,
        pre_cti_data_path=path.join(tmp_path, "3_threes.fits"),
        pre_cti_data_hdu=0,
    )

    test_data_path = path.join(tmp_path, "output_test")

    os.makedirs(test_data_path)

    dataset.output_to_fits(
        data_path=path.join(test_data_path, "data.fits"),
        noise_map_path=path.join(test_data_path, "noise_map.fits"),
        pre_cti_data_path=path.join(test_data_path, "pre_cti_data.fits"),
    )

    dataset = ac.Dataset1D.from_fits(
        pixel_scales=1.0,
        layout=layout_7,
        data_path=path.join(test_data_path, "data.fits"),
        data_hdu=0,
        noise_map_path=path.join(test_data_path, "noise_map.fits"),
        noise_map_hdu=0,
        pre_cti_data_path=path.join(test_data_path, "pre_cti_data.fits"),
        pre_cti_data_hdu=0,
    )

    assert (dataset.data.native == np.ones((7,))).all()
    assert (dataset.noise_map.native == 2.0 * np.ones((7,))).all()
    assert (dataset.pre_cti_data.native == 3.0 * np.ones((7,))).all()
