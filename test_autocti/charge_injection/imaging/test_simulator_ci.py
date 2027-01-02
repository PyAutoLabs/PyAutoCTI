import numpy as np
import pytest
import autocti as ac


def test__pre_cti_data_from():
    simulator = ac.SimulatorImagingCI(norm=30.0, pixel_scales=1.0)

    layout = ac.Layout2DCI(shape_2d=(4, 3), region_list=[(0, 3, 0, 2), (2, 3, 2, 3)])

    pre_cti_data = simulator.pre_cti_data_uniform_from(layout=layout)

    assert (
        pre_cti_data.native
        == np.array(
            [[30.0, 30.0, 0.0], [30.0, 30.0, 0.0], [30.0, 30.0, 30.0], [0.0, 0.0, 0.0]]
        )
    ).all()


def test__pre_cti_data_from__compare_uniform_to_non_uniform():
    simulator = ac.SimulatorImagingCI(pixel_scales=1.0, norm=10.0)

    layout = ac.Layout2DCI(shape_2d=(5, 5), region_list=[(2, 4, 0, 5)])

    pre_cti_data_0 = simulator.pre_cti_data_uniform_from(layout=layout)

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=10.0, row_slope=0.0, column_sigma=0.0
    )

    pre_cti_data_1 = simulator.pre_cti_data_non_uniform_from(layout=layout)

    assert (pre_cti_data_0 == pre_cti_data_1).all()


def test__pre_cti_data_from__non_uniformity_in_columns():
    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=100.0, row_slope=0.0, column_sigma=1.0, ci_seed=1
    )

    layout = ac.Layout2DCI(shape_2d=(5, 5), region_list=[(0, 3, 0, 3)])

    image = simulator.pre_cti_data_non_uniform_from(layout=layout)

    image[:] = np.round(image[:], 1)

    assert (
        image.native
        == np.array(
            [
                [101.6, 99.4, 99.5, 0.0, 0.0],
                [101.6, 99.4, 99.5, 0.0, 0.0],
                [101.6, 99.4, 99.5, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0],
            ]
        )
    ).all()

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=100.0, row_slope=0.0, column_sigma=1.0, ci_seed=1
    )

    layout = ac.Layout2DCI(shape_2d=(5, 5), region_list=[(1, 2, 1, 3), (3, 4, 1, 3)])

    image = simulator.pre_cti_data_non_uniform_from(layout=layout)

    image[:] = np.round(image[:], 1)

    assert (
        image.native
        == np.array(
            [
                [0.0, 0.0, 0.0, 0.0, 0.0],
                [0.0, 101.6, 99.4, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0],
                [0.0, 101.6, 99.4, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0],
            ]
        )
    ).all()

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0,
        norm=100.0,
        row_slope=0.0,
        column_sigma=100.0,
        max_norm=100.0,
        ci_seed=1,
    )

    layout = ac.Layout2DCI(shape_2d=(5, 5), region_list=[(0, 5, 0, 5)])

    image = simulator.pre_cti_data_non_uniform_from(layout=layout)

    image = np.round(image, 1)

    # Checked ci_seed to ensure the max is above 100.0 without a max_normalization
    assert np.max(image) < 100.0


def test__pre_cti_data_from__non_uniformity_in_rows():
    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=100.0, row_slope=-0.01, column_sigma=0.0
    )

    layout = ac.Layout2DCI(shape_2d=(5, 5), region_list=[(0, 3, 0, 3)])

    image = simulator.pre_cti_data_non_uniform_from(layout=layout)

    image[:] = np.round(image[:], 1)

    assert (
        image.native
        == np.array(
            [
                [100.0, 100.0, 100.0, 0.0, 0.0],
                [99.3, 99.3, 99.3, 0.0, 0.0],
                [98.9, 98.9, 98.9, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0],
            ]
        )
    ).all()

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=100.0, row_slope=-0.01, column_sigma=0.0
    )

    layout = ac.Layout2DCI(shape_2d=(5, 5), region_list=[(0, 2, 1, 4), (3, 5, 1, 4)])

    image = simulator.pre_cti_data_non_uniform_from(layout=layout)

    image[:] = np.round(image[:], 1)

    assert (
        image.native
        == np.array(
            [
                [0.0, 100.0, 100.0, 100.0, 0.0],
                [0.0, 99.3, 99.3, 99.3, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0],
                [0.0, 100.0, 100.0, 100.0, 0.0],
                [0.0, 99.3, 99.3, 99.3, 0.0],
            ]
        )
    ).all()

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0,
        norm=100.0,
        row_slope=-0.01,
        column_sigma=1.0,
        read_noise=0.0,
        ci_seed=1,
    )

    layout = ac.Layout2DCI(shape_2d=(5, 5), region_list=[(0, 2, 0, 5), (3, 5, 0, 5)])

    image = simulator.pre_cti_data_non_uniform_from(layout=layout)

    image[:] = np.round(image[:], 1)

    assert (image.native[0:2, 0:5] == image.native[3:5, 0:5]).all()


def test__no_instrumental_effects_input__only_cti_simulated(
    parallel_clocker_2d, traps_x2, ccd
):
    layout = ac.Layout2DCI(
        shape_2d=(5, 5),
        region_list=[(0, 1, 0, 5)],
        serial_overscan=ac.Region2D((1, 2, 1, 2)),
    )

    simulator = ac.SimulatorImagingCI(norm=10.0, pixel_scales=1.0)

    cti = ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd)

    dataset = simulator.via_layout_from(
        layout=layout, clocker=parallel_clocker_2d, cti=cti
    )

    assert dataset.data[0, 0:5] == pytest.approx(
        np.array([9.43, 9.43, 9.43, 9.43, 9.43]), 1e-1
    )
    assert dataset.layout == layout


def test__include_charge_noise__is_added_before_cti(parallel_clocker_2d, traps_x2, ccd):
    layout = ac.Layout2DCI(
        # Not (3, 3): arctic loses the trail of three rows for `parallel_express=2` and a
        # ROE with `empty_traps_for_first_transfers=True`, which this clocker has.
        shape_2d=(5, 3),
        region_list=[(0, 1, 0, 3)],
        serial_overscan=ac.Region2D((1, 2, 1, 2)),
    )

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=10.0, charge_noise=1.0, noise_seed=1, ci_seed=1
    )

    cti = ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd)

    dataset = simulator.via_layout_from(
        layout=layout, clocker=parallel_clocker_2d, cti=cti
    )

    data_no_noise = simulator.pre_cti_data_uniform_from(layout=layout)

    # Noise added after the CTI would give 1.0551 for the first pixel.
    assert (dataset.data.native - data_no_noise.native)[0] == pytest.approx(
        np.array([1.01064, -1.1632, -1.08214]), 1e-3
    )

    # The charge noise is part of the pre-CTI data, in the injection region only.
    assert (dataset.pre_cti_data.native[0] != data_no_noise.native[0]).all()
    assert (dataset.pre_cti_data.native[1:] == 0.0).all()

    post_cti_data = parallel_clocker_2d.add_cti(
        data=dataset.pre_cti_data.native, cti=cti
    )

    assert (post_cti_data[1:] > 0.0).all()
    assert dataset.data.native == pytest.approx(np.array(post_cti_data), 1e-8)
    assert dataset.layout == layout


def test__include_stray_light__is_added_before_cti(parallel_clocker_2d, traps_x2, ccd):
    layout = ac.Layout2DCI(
        shape_2d=(3, 3),
        region_list=[(0, 1, 0, 3)],
        parallel_overscan=ac.Region2D((1, 2, 0, 3)),
        serial_overscan=ac.Region2D((1, 2, 1, 2)),
    )

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0,
        norm=0.0,
        stray_light=(-0.002, 1.0),
    )

    dataset = simulator.via_layout_from(
        layout=layout, clocker=parallel_clocker_2d, cti=None
    )

    assert dataset.data[0, 0:3] == pytest.approx(1.0, 1.0e-4)
    assert dataset.data[1, 0:3] == pytest.approx(0.998, 1.0e-4)


def test__include_readout_persistance__is_added_after_cti(
    parallel_clocker_2d, traps_x2, ccd
):
    layout = ac.Layout2DCI(
        shape_2d=(9, 3),
        region_list=[(0, 1, 0, 3)],
        parallel_overscan=ac.Region2D((8, 9, 0, 3)),
        serial_overscan=ac.Region2D((1, 8, 1, 2)),
    )

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0,
        norm=0.0,
        readout_persistance=ac.ReadoutPersistence(
            total_rows=2, mean=5.0, sigma=1.0, rows_per_persistence_range=(1, 4), seed=1
        ),
    )

    dataset = simulator.via_layout_from(
        layout=layout,
        clocker=parallel_clocker_2d,
        cti=None,
    )

    assert dataset.data[5, :] == pytest.approx(6.62434, 1.0e-4)
    assert dataset.data[6, :] == pytest.approx(4.583242, 1.0e-4)
    assert dataset.data[7, :] == pytest.approx(4.583242, 1.0e-4)
    assert dataset.data[8, :] == pytest.approx(4.583242, 1.0e-4)


def test__include_read_noise__is_added_after_cti(parallel_clocker_2d, traps_x2, ccd):
    layout = ac.Layout2DCI(
        # Not (3, 3): arctic loses the trail of three rows for `parallel_express=2` and a
        # ROE with `empty_traps_for_first_transfers=True`, which this clocker has.
        shape_2d=(5, 3),
        region_list=[(0, 1, 0, 3)],
        serial_overscan=ac.Region2D((1, 2, 1, 2)),
    )

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=10.0, read_noise=1.0, noise_seed=1
    )

    cti = ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd)

    dataset = simulator.via_layout_from(
        layout=layout, clocker=parallel_clocker_2d, cti=cti
    )

    data_no_noise = simulator.pre_cti_data_uniform_from(layout=layout)

    # Noise added before the CTI would give 1.0106 for the first pixel.
    assert (dataset.data.native - data_no_noise.native)[0] == pytest.approx(
        np.array([1.055, -1.180, -1.097]), 1e-3
    )
    assert (dataset.pre_cti_data.native == data_no_noise.native).all()

    # Every pixel, the trails included, has the noise itself on top of the CTI.
    post_cti_data = parallel_clocker_2d.add_cti(data=data_no_noise.native, cti=cti)
    read_noise = np.random.RandomState(1).normal(loc=0.0, scale=1.0, size=(5, 3))

    assert (post_cti_data[1:] > 0.0).all()
    assert np.array(dataset.data.native - post_cti_data) == pytest.approx(
        read_noise, 1e-8
    )
    assert dataset.layout == layout


def test__include_cosmics__is_added_to_image_and_trailed(
    parallel_clocker_2d, traps_x2, ccd
):
    layout = ac.Layout2DCI(
        shape_2d=(5, 5),
        region_list=[(0, 1, 0, 5)],
        serial_overscan=ac.Region2D((1, 2, 1, 2)),
    )

    simulator = ac.SimulatorImagingCI(pixel_scales=1.0, norm=10.0)

    cosmic_ray_map = ac.Array2D.zeros(shape_native=(5, 5), pixel_scales=0.1).native
    cosmic_ray_map[2, 2] = 100.0

    cti = ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd)

    dataset = simulator.via_layout_from(
        layout=layout,
        clocker=parallel_clocker_2d,
        cti=cti,
        cosmic_ray_map=cosmic_ray_map,
    )

    assert dataset.data[0, 0:5] == pytest.approx(
        np.array([9.43, 9.43, 9.43, 9.43, 9.43]), 1e-1
    )
    assert 0.0 < dataset.data[1, 1] < 100.0
    assert dataset.data[2, 2] > 94.0
    assert (dataset.data[1, 1:4] > 0.0).all()
    assert (
        dataset.cosmic_ray_map
        == np.array(
            [
                [0.0, 0.0, 0.0, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0],
                [0.0, 0.0, 100.0, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0, 0.0],
            ]
        )
    ).all()
    assert dataset.layout == layout

    dataset = simulator.via_layout_from(
        layout=layout,
        clocker=None,
        cti=None,
        cosmic_ray_map=cosmic_ray_map,
    )

    assert dataset.data[2, 2] > 94.0


def test__from_pre_cti_data(parallel_clocker_2d, traps_x2, ccd):
    layout = ac.Layout2DCI(
        shape_2d=(5, 5),
        region_list=[(0, 1, 0, 5)],
        serial_overscan=ac.Region2D((1, 2, 1, 2)),
    )

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=1.0, read_noise=4.0, noise_seed=1
    )

    cosmic_ray_map = ac.Array2D.zeros(shape_native=(5, 5), pixel_scales=0.1).native
    cosmic_ray_map[2, 2] = 100.0

    cti = ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd)

    dataset = simulator.via_layout_from(
        layout=layout,
        clocker=parallel_clocker_2d,
        cti=cti,
        cosmic_ray_map=cosmic_ray_map,
    )

    pre_cti_data = simulator.pre_cti_data_uniform_from(layout=layout)

    dataset_via = simulator.via_pre_cti_data_from(
        pre_cti_data=pre_cti_data.native,
        layout=layout,
        clocker=parallel_clocker_2d,
        cti=cti,
        cosmic_ray_map=cosmic_ray_map,
    )

    assert (dataset.data == dataset_via.data).all()
    assert (dataset.noise_map == dataset_via.noise_map).all()
    assert (dataset.pre_cti_data == dataset_via.pre_cti_data).all()
    assert (dataset.cosmic_ray_map == dataset_via.cosmic_ray_map).all()


def test__from_post_cti_data(parallel_clocker_2d, traps_x2, ccd):
    layout = ac.Layout2DCI(
        shape_2d=(5, 5),
        region_list=[(0, 1, 0, 5)],
        serial_overscan=ac.Region2D((1, 2, 1, 2)),
    )

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=1.0, read_noise=4.0, noise_seed=1
    )

    cosmic_ray_map = ac.Array2D.zeros(shape_native=(5, 5), pixel_scales=0.1).native
    cosmic_ray_map[2, 2] = 100.0

    cti = ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd)

    dataset = simulator.via_layout_from(
        layout=layout,
        clocker=parallel_clocker_2d,
        cti=cti,
        cosmic_ray_map=cosmic_ray_map,
    )

    pre_cti_data = simulator.pre_cti_data_uniform_from(layout=layout).native
    pre_cti_data += cosmic_ray_map

    cti = ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd)

    post_cti_data = parallel_clocker_2d.add_cti(data=pre_cti_data, cti=cti)

    pre_cti_data -= cosmic_ray_map

    dataset_via = simulator.via_post_cti_data_from(
        post_cti_data=post_cti_data,
        pre_cti_data=pre_cti_data.native,
        layout=layout,
        cosmic_ray_map=cosmic_ray_map,
    )

    assert (dataset.data == dataset_via.data).all()
    assert (dataset.noise_map == dataset_via.noise_map).all()
    assert (dataset.pre_cti_data == dataset_via.pre_cti_data).all()
    assert (dataset.cosmic_ray_map == dataset_via.cosmic_ray_map).all()


def test__flat_field_mode(parallel_clocker_2d, traps_x2, ccd):
    layout = ac.Layout2DCI(
        shape_2d=(5, 5),
        region_list=[(0, 3, 0, 4)],
        parallel_overscan=ac.Region2D((4, 5, 0, 4)),
    )

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0,
        norm=100.0,
        read_noise=None,
        noise_seed=1,
        flat_field_mode=True,
    )

    cti = ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd)

    dataset = simulator.via_layout_from(
        layout=layout,
        clocker=parallel_clocker_2d,
        cti=cti,
    )

    assert dataset.data[0, 0] > 20.0
    assert dataset.pre_cti_data[0, 0] == pytest.approx(100.0, 1.0e-4)

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=100.0, read_noise=4.0, noise_seed=1, flat_field_mode=True
    )

    cti = ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd)

    dataset = simulator.via_layout_from(
        layout=layout,
        clocker=parallel_clocker_2d,
        cti=cti,
    )

    # `noise_seed=1` draws 98 electrons at pixel [0, 0], of which CTI leaves 96.21809. The
    # read noise there is 4.0 * 1.62434536 = 6.49738, so the data is 102.71547 and the noise
    # is sqrt(102.71547 + 4.0**2).
    assert dataset.data[0, 0] == pytest.approx(102.71547, 1.0e-5)
    assert dataset.noise_map[0, 0] == pytest.approx(10.89566, 1.0e-5)
    assert dataset.noise_map[4, 0] == pytest.approx(4.0, 1.0e-4)


def test__flat_field_mode__only_first_region_is_lit():
    layout = ac.Layout2DCI(shape_2d=(6, 3), region_list=[(0, 2, 0, 3), (4, 6, 0, 3)])

    dataset = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=100.0, noise_seed=1, flat_field_mode=True
    ).via_layout_from(layout=layout, clocker=None, cti=None)

    assert (dataset.pre_cti_data.native[0:2] == 100.0).all()
    assert (dataset.pre_cti_data.native[2:6] == 0.0).all()
    assert (dataset.data.native[2:6] == 0.0).all()


def test__flat_field_mode__read_noise_added_in_quadrature(
    parallel_clocker_2d, traps_x2, ccd
):
    layout = ac.Layout2DCI(shape_2d=(8, 5), region_list=[(0, 6, 0, 5)])

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0,
        norm=100.0,
        read_noise=10.0,
        noise_seed=1,
        flat_field_mode=True,
    )

    dataset = simulator.via_layout_from(
        layout=layout,
        clocker=parallel_clocker_2d,
        cti=ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd),
    )

    variance = np.array(dataset.noise_map.native) ** 2.0
    data = np.array(dataset.data.native)

    assert variance[0:6] == pytest.approx(data[0:6] + 10.0**2.0, 1.0e-8)
    assert variance[6:8] == pytest.approx(10.0**2.0, 1.0e-8)


@pytest.mark.parametrize("read_noise", [None, 4.0])
def test__flat_field_mode__noise_seed(read_noise, parallel_clocker_2d, traps_x2, ccd):
    layout = ac.Layout2DCI(shape_2d=(8, 5), region_list=[(0, 6, 0, 5)])

    def data_from(noise_seed):
        simulator = ac.SimulatorImagingCI(
            pixel_scales=1.0,
            norm=100.0,
            read_noise=read_noise,
            noise_seed=noise_seed,
            flat_field_mode=True,
        )

        dataset = simulator.via_layout_from(
            layout=layout,
            clocker=parallel_clocker_2d,
            cti=ac.CTI2D(parallel_trap_list=traps_x2, parallel_ccd=ccd),
        )

        return np.array(dataset.data.native)

    assert (data_from(noise_seed=1) == data_from(noise_seed=1)).all()
    assert (data_from(noise_seed=1) != data_from(noise_seed=2)).any()

    # A seed of -1 is a new random seed for every dataset.
    assert (data_from(noise_seed=-1) != data_from(noise_seed=-1)).any()


def test__flat_field_mode__without_cti():
    layout = ac.Layout2DCI(shape_2d=(8, 5), region_list=[(0, 6, 0, 5)])

    cosmic_ray_map = ac.Array2D.zeros(shape_native=(8, 5), pixel_scales=1.0).native
    cosmic_ray_map[2, 2] = 500.0

    flat_field = np.zeros((8, 5))
    flat_field[0:6] = 100.0

    post_cti_data = np.random.RandomState(1).poisson(flat_field).astype(float)
    post_cti_data[2, 2] += 500.0

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0, norm=100.0, noise_seed=1, flat_field_mode=True
    )

    dataset = simulator.via_layout_from(
        layout=layout, clocker=None, cti=None, cosmic_ray_map=cosmic_ray_map
    )

    assert (np.array(dataset.data.native) == post_cti_data).all()
    assert (np.array(dataset.pre_cti_data.native) == flat_field).all()

    simulator = ac.SimulatorImagingCI(
        pixel_scales=1.0,
        norm=100.0,
        read_noise=4.0,
        noise_seed=1,
        flat_field_mode=True,
    )

    dataset = simulator.via_layout_from(
        layout=layout, clocker=None, cti=None, cosmic_ray_map=cosmic_ray_map
    )

    read_noise = np.random.RandomState(1).normal(loc=0.0, scale=4.0, size=(8, 5))

    assert np.array(dataset.data.native) == pytest.approx(
        post_cti_data + read_noise, 1.0e-8
    )
