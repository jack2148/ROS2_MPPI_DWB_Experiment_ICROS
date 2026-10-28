# DWB vs MPPI — Real-Robot Evaluation in ROS 2 Nav2

Real-robot comparison of DWB and MPPI local planners across two indoor navigation scenarios, conducted for an ICROS 2026 first-author poster. This repository contains the ROS 2 patrol system and the published experiment summary.

## Experiment Summary

- 2 scenarios: a corridor with a static person obstacle (S1) and a narrow turn without an obstacle (S2)
- 2 local planners: DWB and MPPI
- 5 runs per planner per scenario; 20 physical robot runs total

| Scenario | DWB | MPPI | Main observation |
| --- | ---: | ---: | --- |
| Static obstacle (S1) | 0/5 successful runs | 5/5 successful runs | MPPI mean goal position error: 0.070 m |
| Narrow turn (S2) | 5/5 successful runs | 5/5 successful runs | MPPI mean goal position error was approximately 1.77× lower than DWB |

The S2 ratio uses the rounded reported means, 0.172 m / 0.097 m. These observations apply to the tested robot, scenarios, and configurations; they do not establish general planner superiority. In S2, DWB had a shorter reported mean time-to-goal (18.3 s versus 19.7 s).

Detailed result tables and figures: [result/experiment_result.md](result/experiment_result.md).

## Experimental Design

Both planners were run five times in each scenario on the physical robot. The reported common settings include a 0.5 m costmap inflation radius, a 0.4 m/s maximum linear speed, and a 10 Hz configured controller frequency. The S1 result document describes a person obstacle approximately 3.0 m from the start; S2 was a narrow corridor turn without an obstacle. See the [result document](result/experiment_result.md) for the reported configuration, per-run goal errors, aggregate metrics, figures, and the S2 Run 05 TF fallback note.

The [historical experiment guide](docs/experiment_icros.md) records planning steps. Some planned conditions, including the S1 obstacle position and type, differ from the reported experiment; use the result document for the executed setup.

## Robot System

The experiment used a ROS 2 Nav2 indoor patrol robot with 2D LiDAR, wheel odometry, IMU, EKF sensor fusion, AMCL localization, and a differential-drive base. The repository also preserves waypoint patrol, GUI integration, camera triggers, and person-tracking code. These are system context for the planner experiment, not additional comparative results.

| Component | Location |
| --- | --- |
| Nav2 launcher and planner selection | `ws_robot/src/robot_base/launch/nav2.launch.py` |
| DWB and MPPI configurations | `ws_robot/src/robot_base/config/DWB_params.yaml`, `mppi_params.yaml` |
| Map used by the Nav2 launcher | `ws_robot/src/robot_base/maps/final_map1.yaml` |
| Experiment summary and figures | [result/](result/) |
| Historical planning guide | [docs/experiment_icros.md](docs/experiment_icros.md) |

## Build and Launch Reference

From this repository's root, in an installed ROS 2 Humble environment with the required robot hardware and dependencies:

```bash
cd ws_robot
colcon build --symlink-install
source install/setup.bash
ros2 launch robot_base bringup.launch.py
```

In a separate sourced terminal, choose one planner:

```bash
ros2 launch robot_base nav2.launch.py planner:=mppi
# or
ros2 launch robot_base nav2.launch.py planner:=dwb
```

The launcher selects `mppi_params.yaml` or `DWB_params.yaml` and loads `final_map1.yaml`. Hardware bringup, initial localization, and the historical environment still require setup. The source alone is not a one-command reproduction of the 20-run campaign.

## Project Status and Limits

| Item | Status |
| --- | --- |
| Real-robot DWB/MPPI repeated comparison | Completed |
| 2 scenarios × 2 planners × 5 runs | Completed |
| Result aggregation and ICROS poster analysis | Completed |

The public repository preserves summarized experiment results, per-run goal-error tables, and figures. Complete raw logs or rosbags for all 20 runs are not included, so the full campaign cannot be independently re-aggregated from public raw data. The separate [map preview](assets/maps/final_map11_preview.png) is a visual artifact, not proof of the executed experiment map.

For earlier system debugging, see [docs/](docs/).
