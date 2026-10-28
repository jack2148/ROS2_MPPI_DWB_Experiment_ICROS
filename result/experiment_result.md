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
- 기록된 5회 주행에서 장애물 왼쪽 통로(보고된 0.69m 여유)를 통과
- Min obstacle distance 0.392m → 실제로 장애물 근접 통과 확인
- 목표 도달 오차 0.070 ± 0.014m (오차율 0.84%), yaw 3.83 ± 0.68deg → 정밀 도달

**DWB**
- inflation_radius 0.5m를 양쪽에 적용한 단순 폭 계산은 0.25m (= 1.25 - 0.5 - 0.5)이다. 이 계산만으로 실제 충돌 가능 경로 또는 planner 내부 판단을 확정할 수 없다.
- 이 설정에서 DWB는 x≈2.7m 지점에 정지했다. 통로를 blocked로 평가한 내부 원인은 공개된 요약만으로 확정할 수 없다.
- wz variance 0.0031 rad²/s² (MPPI의 약 1/11)는 각속도 변화가 작았음을 보여주며, 단독으로 선형 이동 여부를 입증하지는 않는다.
- 이 조건에서 기록된 DWB CPU 평균은 26.4%, MPPI는 23.4%였다. 이 두 평균만으로 일반적인 연산 효율 우위는 판단할 수 없다.

**논문 기술 문구**
> "In this tested corridor setup, DWB did not reach the goal in any of five runs and stopped near the obstacle, while MPPI completed all five runs. MPPI's reported mean goal position error was 0.070 ± 0.014 m and its mean yaw error was 3.83 ± 0.68°. These observations describe the tested configurations, not a general property of either planner."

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
- yaw_err 표준편차 **6.40deg** (MPPI 1.82deg의 약 3.5배) → 이 5회에서는 DWB의 방향 오차가 더 크게 분산됨
- RotateToGoal critic이 yaw 정렬 시도 중 position 이탈을 반복하는 진동 현상 발생

**논문 기술 문구**
> "In S2, both planners completed all five runs. DWB had a shorter reported mean time-to-goal (18.3 ± 0.6 s vs 19.7 ± 0.1 s), while MPPI had a lower reported mean goal position error (0.097 ± 0.022 m vs 0.172 ± 0.008 m). The yaw-error standard deviations were 1.82° for MPPI and 6.40° for DWB. MPPI Run 05 used a TF fallback, which limits interpretation of that run's position error."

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

1. **S1**: 테스트한 장애물 배치와 설정에서 DWB는 5회 모두 목표에 도달하지 못했고, MPPI는 5회 모두 목표에 도달했다. 기록만으로 DWB 알고리즘 전반의 구조적 한계를 단정하지 않는다.

2. **S2**: 두 플래너 모두 5회 주행에 성공했다. DWB의 평균 도달 시간이 1.4s 짧았고, MPPI의 보고된 평균 목표 위치 오차는 더 작았다(0.097m vs 0.172m). MPPI Run 05는 TF fallback 계산이므로 해당 위치 오차 해석에 주의가 필요하다.

3. **CPU**: 보고된 평균 CPU 사용률은 두 시나리오에서 DWB가 MPPI보다 높았다. 그러나 S2에서는 DWB의 평균 도달 시간이 더 짧았으므로 이 수치만으로 일반적인 연산 효율 우위를 주장하지 않는다.

4. **결론**: 이 로봇의 두 시나리오와 설정에서는 MPPI가 S1 목표 도달과 S2 목표 위치 오차에서 더 좋은 관측값을 보였다. 플래너 전반의 우열이나 다른 환경으로의 일반화는 이 실험으로 확정하지 않는다.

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
