# ICROS Experiment Result — MPPI vs DWB Performance Comparison

## 실험 개요

| 항목 | 내용 |
|------|------|
| 비교 대상 | MPPI (`nav2_mppi_controller`) vs DWB (`dwb_core::DWBLocalPlanner`) |
| 시나리오 | S1 — 직진 복도 + 정적 장애물 / S2 — 좁은 복도 회전 구간 |
| 시도 횟수 | 각 플래너 × 각 시나리오 5회 (총 20회) |
| 실험일 | 2026-05-08 |

---

## 공통 파라미터 조건

| 파라미터 | 값 | 비고 |
|----------|----|------|
| `inflation_radius` | 0.5 m | 로봇 반지름 0.28m + 안전 마진 0.22m |
| `max_vel_x` | 0.4 m/s | 동일 |
| `max_vel_theta / wz_max` | 0.6 rad/s | 동일 |
| `controller_frequency` | 10.0 Hz | 동일 |
| `xy_goal_tolerance` | 0.1 m | 동일 |
| `yaw_goal_tolerance` | 0.1 rad | 동일 |

> inflation_radius justification: "The inflation radius was set to 0.5 m, which exceeds the robot radius of 0.28 m, providing an additional safety margin of 0.22 m to account for localization uncertainty and dynamic disturbances. This parameter was kept identical for both planners to ensure a fair comparison."

---

## S1 — 직진 복도 + 정적 장애물

### 환경

| 항목 | 내용 |
|------|------|
| 복도 너비 | 2.35 m |
| 장애물 | 사람 (40cm × 40cm), 출발점 3.0m 지점, 중앙 기준 오른쪽 0.275m 오프셋 |
| 왼쪽 통과 여유 | 1.25m 간격 → 0.69m 여유 (통과 가능) |
| 오른쪽 통과 여유 | 0.70m 간격 → 0.14m 여유 (불가) |
| 출발 (map frame) | x=3.06, y=-0.57, yaw=-0.63 rad |
| 목표 (map frame) | x=7.46, y=-3.89, yaw=-0.61 rad |

### Table 1 — S1 성능 지표 비교

| 지표 | MPPI | DWB |
|------|------|-----|
| Success Rate | **5/5** | **0/5** |
| Time-to-Goal [s] | **19.5 ± 0.6** | N/A (정지) |
| CPU Load [%] | 23.4 ± 0.8 | 26.4 ± 4.5 |
| Min Obstacle Distance [m] | **0.392 ± 0.021** | 0.563 ± 0.125 |
| Angular Vel Variance [rad²/s²] | 0.0345 ± 0.0054 | 0.0031 ± 0.0015 |
| Jerk [rad/s²] | 0.362 ± 0.039 | 0.129 ± 0.058 |

![Table 1](figures/table1_metrics.png)

### Table 2 — S1 MPPI 목표 도달 오차

| Run | Final X [m] | Final Y [m] | Pos Error [m] | Pos Error Rate [%] | Yaw Error [deg] | Yaw Error [rad] |
|-----|-------------|-------------|---------------|--------------------|-----------------|-----------------|
| 01 | 7.396 | -3.841 | 0.080 | 0.95 | 4.12 | 0.0719 |
| 02 | 7.410 | -3.833 | 0.076 | 0.91 | 3.37 | 0.0588 |
| 03 | 7.405 | -3.828 | 0.083 | 0.99 | 3.25 | 0.0567 |
| 04 | 7.414 | -3.839 | 0.068 | 0.81 | 3.35 | 0.0585 |
| 05 | 7.439 | -3.851 | 0.045 | 0.54 | 5.04 | 0.0880 |
| **Mean ± Std** | | | **0.070 ± 0.014** | **0.84** | **3.83 ± 0.68** | **0.067 ± 0.012** |

> 좌표 계산: `/tf` map→odom + `/odometry/filtered` 합성 (AMCL 보정 반영)

![Table 2](figures/table2_mppi_accuracy.png)

### S1 분석

**MPPI**
- stochastic sampling 기반으로 costmap high-cost 영역도 탐색 → 장애물 왼쪽 통로(0.69m 여유) 통과 성공
- Min obstacle distance 0.392m → 실제로 장애물 근접 통과 확인
- 목표 도달 오차 0.070 ± 0.014m (오차율 0.84%), yaw 3.83 ± 0.68deg → 정밀 도달

**DWB**
- inflation_radius 0.5m 적용 시 왼쪽 통로 유효 폭 0.25m (= 1.25 - 0.5 - 0.5) → 로봇 반지름 0.28m 미만
- costmap gradient 기반 trajectory scoring이 통로를 blocked로 판단 → x≈2.7m 지점 정지
- wz variance 0.0031 rad²/s² (MPPI의 1/11) → 거의 움직이지 않았음을 정량적으로 확인
- DWB가 더 높은 CPU(26.4%)를 사용하고도 실패 → 연산 효율도 MPPI 우위

**논문 기술 문구**
> "DWB failed to navigate the corridor in all 5 trials, as the inflated obstacle rendered the passage geometrically infeasible for its costmap-based trajectory scoring. The extremely low angular velocity variance (0.0031 rad²/s²) confirms that the robot remained nearly stationary in front of the obstacle. MPPI successfully traversed the same corridor via stochastic trajectory sampling, achieving a mean goal position error of 0.070 ± 0.014 m (0.84%) and a mean yaw error of 3.83 ± 0.68°."

![Fig 1](figures/fig1_path_comparison.png)
![Fig 2](figures/fig2_wz_cpu.png)

---

## S2 — 좁은 복도 회전 구간

### 환경

| 항목 | 내용 |
|------|------|
| 구간 특성 | 좁은 복도 회전 (장애물 없음) |
| 출발 (map frame) | x=20.04, y=-13.02, yaw=-0.64 rad |
| 목표 (map frame) | x=25.86, y=-13.74, yaw=0.95 rad |

### Table 3 — S2 성능 지표 비교

| 지표 | MPPI | DWB |
|------|------|-----|
| Navigation Success | **5/5** | **5/5** |
| Time-to-Goal [s] | 19.7 ± 0.1 | **18.3 ± 0.6** |
| CPU Load [%] | 23.3 ± 3.3 | 26.5 ± 1.2 |
| Min Obstacle Distance [m] | 0.512 ± 0.011 | 0.524 ± 0.012 |
| Angular Vel Variance [rad²/s²] | **0.0174 ± 0.0022** | 0.0089 ± 0.0018 |
| Jerk [rad/s²] | **0.209 ± 0.023** | 0.143 ± 0.019 |

![Table 3](figures/table3_s2_metrics.png)

### Table 4 — S2 목표 도달 오차 비교

| Planner | Run | Final X [m] | Final Y [m] | Pos Error [m] | Pos Error Rate [%] | Yaw Error [deg] | Yaw Error [rad] |
|---------|-----|-------------|-------------|---------------|--------------------|-----------------|-----------------|
| MPPI | 01 | 25.769 | -13.757 | 0.093 | 0.32 | 2.7 | 0.0472 |
| MPPI | 02 | 25.777 | -13.754 | 0.084 | 0.29 | 3.3 | 0.0576 |
| MPPI | 03 | 25.777 | -13.761 | 0.086 | 0.30 | 3.3 | 0.0576 |
| MPPI | 04 | 25.780 | -13.740 | 0.080 | 0.28 | 3.8 | 0.0663 |
| MPPI | 05 | 25.801 | -13.868 | 0.141 | 0.49 | 7.7 | 0.1344 |
| **MPPI Mean ± Std** | | | | **0.097 ± 0.022** | **0.34** | **4.16 ± 1.82** | **0.073 ± 0.032** |
| DWB | 01 | 25.716 | -13.839 | 0.174 | 0.60 | 1.1 | 0.0192 |
| DWB | 02 | 25.704 | -13.842 | 0.187 | 0.65 | 0.4 | 0.0070 |
| DWB | 03 | 25.719 | -13.822 | 0.163 | 0.56 | 6.1 | 0.1065 |
| DWB | 04 | 25.721 | -13.836 | 0.169 | 0.58 | 17.4 | 0.3037 |
| DWB | 05 | 25.726 | -13.840 | 0.168 | 0.58 | 11.3 | 0.1972 |
| **DWB Mean ± Std** | | | | **0.172 ± 0.008** | **0.59** | **7.28 ± 6.40** | **0.127 ± 0.112** |

> 좌표 계산: `/tf` map→odom + `/odometry/filtered` 합성 (AMCL 보정 반영)

![Table 4](figures/table4_s2_arrival_error.png)

### S2 분석

**MPPI**
- 5회 전부 회전 구간 통과, 안정적인 goal 수렴
- pos_err 0.097 ± 0.022m, yaw_err 4.16 ± 1.82deg → 일관된 정밀도
- Run 05는 map→odom TF 미수신으로 fallback 계산 → 0.141m (계산 오차 포함 가능성)

**DWB**
- 5회 전부 회전 구간 **주행 성공**
- 평균 도달 시간 18.3 ± 0.6s — MPPI(19.7s)보다 **1.4s 빠름**
- 단, pos_err 0.172 ± 0.008m로 MPPI 대비 정밀도 낮음 (약 1.8배 차이)
- yaw_err 표준편차 **6.40deg** (MPPI 1.82deg의 3.5배) → goal 근처에서 방향 수렴 불안정
- RotateToGoal critic이 yaw 정렬 시도 중 position 이탈을 반복하는 진동 현상 발생

**논문 기술 문구**
> "In S2, both planners successfully navigated the turn corridor. DWB reached the goal vicinity faster (18.3 ± 0.6 s vs 19.7 ± 0.1 s), but with lower positional accuracy (0.172 ± 0.008 m vs 0.097 ± 0.022 m) and significantly higher yaw error variance (6.40° vs 1.82°). MPPI demonstrated more precise and stable goal convergence across all trials."

![Fig 3](figures/fig3_s2_path_comparison.png)
![Fig 4](figures/fig4_s2_wz_cpu.png)

---

## 종합 분석

| 시나리오 | 지표 | MPPI | DWB |
|----------|------|------|-----|
| S1 장애물 회피 | Navigation Success | **5/5** | 0/5 (정지) |
| S1 | Time-to-Goal [s] | **19.5 ± 0.6** | N/A |
| S1 | Pos Error [m] | **0.070 ± 0.014** | — |
| S1 | Yaw Error [deg] | **3.83 ± 0.68** | — |
| S2 회전 구간 | Navigation Success | 5/5 | **5/5** |
| S2 | Time-to-Goal [s] | 19.7 ± 0.1 | **18.3 ± 0.6** |
| S2 | Pos Error [m] | **0.097 ± 0.022** | 0.172 ± 0.008 |
| S2 | Yaw Error [deg] | **4.16 ± 1.82** | 7.28 ± 6.40 |
| S1+S2 | CPU Load [%] | **~23%** | ~26% |

### 핵심 결론

1. **S1**: DWB는 costmap 기반 trajectory scoring의 구조적 한계로 장애물 회피 완전 실패. MPPI는 sampling 기반으로 high-cost 영역을 탐색하여 성공.

2. **S2**: 두 플래너 모두 회전 구간 주행에는 성공. DWB가 1.4s 빠르게 목적지 근처 도달했으나, MPPI가 더 높은 goal 정밀도(pos 0.097m vs 0.172m)와 안정적인 yaw 수렴(std 1.82° vs 6.40°)을 보임.

3. **CPU**: DWB가 두 시나리오 모두 MPPI 대비 높은 CPU를 사용하면서도 성능은 낮음 → 연산 효율도 MPPI 우위.

4. **결론**: MPPI는 sampling 기반 최적화로 DWB 대비 복잡한 환경에서의 장애물 회피와 정밀한 goal 도달 모두에서 우위를 보인다.

---

## Figures 목록

| 파일 | 내용 |
|------|------|
| `figures/fig1_path_comparison.png` | 그림 1 — S1 주행 경로 비교 |
| `figures/fig2_wz_cpu.png` | 그림 2 — S1 각속도·CPU 비교 |
| `figures/fig3_s2_path_comparison.png` | 그림 3 — S2 주행 경로 비교 |
| `figures/fig4_s2_wz_cpu.png` | 그림 4 — S2 각속도·CPU 비교 |
| `figures/table1_metrics.png` | 표 1 — S1 성능 지표 요약 |
| `figures/table2_mppi_accuracy.png` | 표 2 — S1 MPPI 목표 도달 오차 |
| `figures/table3_s2_metrics.png` | 표 3 — S2 성능 지표 요약 |
| `figures/table4_s2_arrival_error.png` | 표 4 — S2 목표 도달 오차 비교 |
