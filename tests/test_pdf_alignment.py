#!/usr/bin/env python3

""" Author: Rajib Dash """

import json
import unittest
from copy import copy
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy.constants import speed_of_light as SPEED_OF_LIGHT

from simulation.settings import SCENARIOS
from simulation.sim_class import Simulation
from simulation.sim_interface import (
    alloc_bandwidth,
    alloc_beams,
    assign_sensors,
    pos_sensors,
    pos_vehicles,
    run_angle_interference_derivations,
    run_beam_allocation_interference_derivations,
    run_post_assignment,
    run_pre_allocation_and_assignment,
    run_pre_assignment,
)
from simulation.utils import db2lin


class PdfAlignmentTests(unittest.TestCase):
    def test_ppp_positions_are_uniform_over_cell_area(self):
        sim = Simulation()
        sim.data.update(
            {
                "CELL_RANGE": 400,
                "REALIZATIONS": 1,
                "SENSOR_DENSITY": 5e-6,
            }
        )
        with patch(
            "simulation.sim_class.np.random.poisson",
            return_value=np.array([20_000]),
        ):
            np.random.seed(1234)
            sim.gen_sensor_pos_random(no_warning=True)

        ranges = sim.data["sensor_range"][sim.data["sensor_mask"]]
        area_fraction_at_half_radius = np.mean(ranges <= 200)
        self.assertAlmostEqual(
            area_fraction_at_half_radius,
            0.25,
            delta=0.015,
        )

    def test_zero_ppp_count_remains_empty(self):
        sim = Simulation()
        sim.data.update(
            {
                "CELL_RANGE": 400,
                "REALIZATIONS": 1,
                "SENSOR_DENSITY": 5e-6,
            }
        )
        with patch(
            "simulation.sim_class.np.random.poisson",
            return_value=np.array([0]),
        ):
            sim.gen_sensor_pos_random(no_warning=True)

        self.assertEqual(sim.data["sensor_mask"].sum(), 0)
        self.assertEqual(sim.data["sensor_mask"].shape, (1, 1))

    def test_beamforming_uses_position_misalignment_and_broadside_hpbw(self):
        sim = Simulation()
        sim.data.update(
            {
                "vehicle_angle_error_mat": np.array([[[[10.0, 0.0]]]]),
                "vehicle_position_error_mat": np.array([[[[0.01, 0.5]]]]),
                "vehicle_range": np.array([[1.0]]),
                "vehicle_half_beamwidth": np.array([[0.2]]),
                "broadside_hpbw": 0.4,
                "vehicle_peak_beam_gain": np.array([[100.0]]),
                "sidelobe_gain": 0.05,
            }
        )

        sim.der_vehicle_beamforming_gain_mat()

        first_misalignment = np.arctan2(0.01, 1.0)
        expected_mainlobe_gain = 100.0 * db2lin(
            -3 * (2 * first_misalignment / 0.4) ** 2
        )
        self.assertAlmostEqual(
            sim.data["vehicle_beamforming_gain_mat"][0, 0, 0, 0],
            expected_mainlobe_gain,
        )
        self.assertEqual(
            sim.data["vehicle_beamforming_gain_mat"][0, 0, 0, 1],
            0.05,
        )

    def test_range_resolution_uses_allocated_downlink_sensing_bandwidth(self):
        sim = Simulation()
        sim.data.update(
            {
                "N_PRBS": 42,
                "PRB_SIZE_HZ": 1.44e6,
                "vehicle_mask": np.array([[True]]),
                "ue_mask": np.array([[True]]),
                "sensor_mask": np.array([[True]]),
                "interfering_vehicles_mat": np.array([[[True]]]),
                "interfering_sensors_mat": np.array([[[True]]]),
            }
        )

        sim.dec_bandwidth_allocation_orthogonal_split_equal(
            [(0.0, 1), (1 / 41, 1), (1.0, 1)]
        )
        sim.dec_sensor_bandwidth_allocation_orthogonal_split_equal([1, 1, 1])
        sim.der_range_resolution()

        expected_bands = np.array([0.0, 1.44e6, 41 * 1.44e6])
        self.assertTrue(np.isinf(sim.data["range_resolution"][0]))
        np.testing.assert_allclose(
            sim.data["range_resolution"][1:],
            SPEED_OF_LIGHT / (2 * expected_bands[1:]),
        )
        np.testing.assert_array_equal(
            sim.data["downlink_sensing_band"],
            expected_bands,
        )

    def test_sensor_uplink_snr_uses_sensor_transmit_power(self):
        sim = Simulation()
        sim.data.update(
            {
                "BS_BEAM_POWER_DB": 35,
                "SENSOR_POWER_DB": 23,
                "bs_sensor_peak_beam_gain": np.array([[2.0]]),
                "sensor_bs_peak_beam_gain": np.array([[3.0]]),
                "sensor_comm_pl": np.array([[10.0]]),
                "sensor_comm_noise_power": np.array([[[0.5]]]),
            }
        )

        sim.der_sensor_comm_snr()

        expected = db2lin(23) * 2.0 * 3.0 / (10.0 * 0.5)
        self.assertAlmostEqual(
            sim.data["sensor_comm_snr"][0, 0, 0],
            expected,
        )

    def test_beam_overlap_wraps_at_two_pi_and_uses_full_beam_widths(self):
        sim = Simulation()
        sim.data.update(
            {
                "vehicle_angle": np.array([[0.05, 2 * np.pi - 0.05]]),
                "vehicle_half_beamwidth": np.array([[0.06, 0.06]]),
                "vehicle_mask": np.array([[True, True]]),
                "sensor_angle": np.array([[0.05, 2 * np.pi - 0.05]]),
                "sensor_half_beamwidth": np.array([[0.06, 0.06]]),
                "sensor_mask": np.array([[True, True]]),
            }
        )

        sim.der_interfering_vehicles_mat_angles()
        sim.der_interfering_sensors_mat_angles()

        self.assertTrue(sim.data["interfering_vehicles_mat"][0, 0, 1])
        self.assertTrue(sim.data["interfering_vehicles_mat"][0, 1, 0])
        self.assertTrue(sim.data["interfering_sensors_mat"][0, 0, 1])
        self.assertTrue(sim.data["interfering_sensors_mat"][0, 1, 0])

    def test_each_vehicle_receives_a_base_beam_slot(self):
        sim = Simulation()
        sim.data.update(
            {
                "N_BEAMS_PER_SECTOR": 1,
                "SLOTS_PER_FRAME": 3,
                "N_SECTORS": 1,
                "BS_BORESIGHTS": np.array([np.deg2rad(30)]),
                "sector_angle_aperture": 2 * np.pi,
                "vehicle_angle": np.array([[0.0, 0.0]]),
                "vehicle_mask": np.array([[True, True]]),
                "ue_mask": np.array([[True, False]]),
                "target_mask": np.array([[False, True]]),
                "COHERENCE_INTERVAL_DURATION": 512,
                "OFDM_SYMBOLS_PER_SLOT": 14,
            }
        )

        sim.dec_beam_allocation_vehicles_full()

        np.testing.assert_array_equal(
            sim.data["vehicle_beam_allocation"],
            np.array([[2, 1]]),
        )

    def test_crlb_errors_are_not_capped_outside_the_paper_equations(self):
        angle_sim = Simulation()
        angle_sim.data.update(
            {
                "WAVELENGTH": 1.0,
                "SENSOR_ANTENNA_SPACING": 0.5,
                "TARGET_SENSOR_ANGLE_CORRECTION_DEG": 15,
                "vehicle_sensor_angle_mat": np.array([[[0.0]]]),
                "vehicle_sensing_snr_mat": np.array([[[[1e-6]]]]),
                "N_SENSOR_ANTENNA_ELEMENTS": 2,
            }
        )
        angle_sim.der_vehicle_angle_error_mat()
        self.assertGreater(
            angle_sim.data["vehicle_angle_error_mat"][0, 0, 0, 0],
            np.pi,
        )

        sim = Simulation()
        sim.data.update(
            {
                "CELL_RANGE": 400,
                "vehicle_range_error_mat": np.array([[[[500.0]]]]),
                "vehicle_sensor_distance_mat": np.array([[[1.0]]]),
                "vehicle_angle_error_mat": np.array([[[[0.0]]]]),
            }
        )

        sim.der_vehicle_position_error_mat()

        self.assertEqual(
            sim.data["vehicle_position_error_mat"][0, 0, 0, 0],
            500.0,
        )

    def test_reduced_pipeline_runs_with_multiple_allocation_decisions(self):
        data = copy(SCENARIOS["mmWave"]["LOW_UE_LOW_TARGET"])
        data["REALIZATIONS"] = 2

        with patch(
            "simulation.sim_class.np.random.poisson",
            side_effect=[np.array([2, 3]), np.array([2, 2])],
        ):
            np.random.seed(1234)
            data = pos_vehicles(data, no_warning=True)
        with patch(
            "simulation.sim_class.np.random.poisson",
            return_value=np.array([2, 2]),
        ):
            data = pos_sensors(data, no_warning=True)

        data = run_pre_allocation_and_assignment(data)
        data = run_angle_interference_derivations(data)
        data = alloc_beams(data)
        data = run_beam_allocation_interference_derivations(data)
        data = alloc_bandwidth(
            data,
            method="orthogonal_split_equal",
            sens_portions=np.array([0.0, 1 / 41, 1.0]),
        )
        data = run_pre_assignment(data)
        data = assign_sensors(data)
        data = run_post_assignment(data, no_sensor_demand_warning=True)

        self.assertEqual(data["mean_ue_comm_thr"].shape, (2, 3))
        self.assertEqual(data["mean_target_position_estimation_error"].shape, (2, 3))
        self.assertTrue(np.all((data["ssr"] >= 0) & (data["ssr"] <= 1)))

    def test_pipeline_handles_a_realization_with_no_sensors(self):
        data = copy(SCENARIOS["mmWave"]["LOW_UE_LOW_TARGET"])
        data["REALIZATIONS"] = 1

        with patch(
            "simulation.sim_class.np.random.poisson",
            side_effect=[np.array([2]), np.array([2])],
        ):
            data = pos_vehicles(data, no_warning=True)
        with patch(
            "simulation.sim_class.np.random.poisson",
            return_value=np.array([0]),
        ):
            data = pos_sensors(data, no_warning=True)

        data = run_pre_allocation_and_assignment(data)
        data = run_angle_interference_derivations(data)
        data = alloc_beams(data)
        data = run_beam_allocation_interference_derivations(data)
        data = alloc_bandwidth(
            data,
            method="orthogonal_split_equal",
            sens_portions=np.array([0.0, 1.0]),
        )
        data = run_pre_assignment(data)
        data = assign_sensors(data)
        data = run_post_assignment(data, no_sensor_demand_warning=True)

        np.testing.assert_array_equal(
            data["sensing_capacity"],
            np.array([[0.0, 0.0]]),
        )
        np.testing.assert_array_equal(
            data["sensing_ssr"],
            np.array([[0.0, 0.0]]),
        )

    def test_notebook_code_cells_are_valid_python(self):
        repo_root = Path(__file__).resolve().parents[1]
        for notebook in (repo_root / "notebooks").glob("*.ipynb"):
            document = json.loads(notebook.read_text())
            for index, cell in enumerate(document["cells"]):
                if cell["cell_type"] != "code":
                    continue
                source = "".join(cell["source"])
                source = "\n".join(
                    "pass  # notebook command"
                    if line.lstrip().startswith(("!", "%"))
                    else line
                    for line in source.splitlines()
                )
                compile(
                    source,
                    f"{notebook.name}:cell-{index}",
                    "exec",
                )


if __name__ == "__main__":
    unittest.main()
