# ICROS 실험 가이드: DWB vs MPPI 성능 비교

> **Historical planning document.** Some planned conditions differ from the final executed ICROS experiment. For the reported experiment configuration and results, see [result/experiment_result.md](../result/experiment_result.md). In particular, the S1 plan below places an obstacle 1.5–2 m ahead, while the result document reports a person obstacle about 3.0 m from the start. The `~/navigation_stack_lab` paths below also record the former workspace layout; they are not paths within this checkout.

## 실험 개요

| 항목 | 내용 |
|---|---|
| 브랜치 | `feat/experiment-icros` |
| 맵 | `final_map1.yaml` |
| 플래너 | MPPI vs DWB |
| 시나리오 | S1 (직진 + 미지 장애물), S2 (좁은 복도 회전) |
| 반복 횟수 | 각 조건 5회 |
| 복도 폭 | 약 2.3m |

**총 실험 조합:** 2 planners × 2 scenarios × 5 runs = **20 runs**

---

## 평가 지표

| 지표 | 수집 방법 |
|---|---|
| Time-to-goal | rosbag `/goal_status` 타임스탬프 |
| Success rate | goal 성공/실패 카운트 |
| Angular velocity variance | `/cmd_vel` wz 분산 |
| Jerk | `/cmd_vel` wz 미분 |
| Minimum obstacle distance | `/scan` 최솟값 |
| CPU load | `psutil` 별도 스크립트 |

---

## 수집할 rosbag 토픽

```bash
ros2 bag record \
  /cmd_vel \
  /scan \
  /odometry/filtered \
  /tf \
  /tf_static \
  /goal_pose \
  -o <bag_name>
```

### bag 네이밍 규칙
```
{planner}_{scenario}_{run번호}
예) mppi_s1_01, dwb_s2_03
```

---

## 실험 순서

### Step 1. 맵 뜨기 (처음 1회만)

```bash
# 터미널 1: 하드웨어 + SLAM
ros2 launch robot_base bringup_slam.launch.py

# 터미널 2: 텔레op으로 복도 주행하며 맵핑
ros2 run teleop_twist_keyboard teleop_twist_keyboard \
  --ros-args --remap cmd_vel:=/diff_drive_controller/cmd_vel_unstamped

# 맵 저장
ros2 run nav2_map_server map_saver_cli -f ~/navigation_stack_lab/ws_robot/src/robot_base/maps/final_map1
```

### Step 2. waypoint 좌표 확인

맵 뜬 후 RViz에서 `2D Nav Goal`로 각 시나리오 waypoint 좌표 확인 후
`experiments/scenarios/S1_corridor.yaml`, `S2_turn.yaml` 업데이트

### Step 3. Nav2 실행

```bash
# 터미널 1: 하드웨어 bringup
ros2 launch robot_base bringup.launch.py

# 터미널 2: Nav2 (플래너 선택)
## MPPI
ros2 launch robot_base nav2.launch.py planner:=mppi

## DWB
ros2 launch robot_base nav2.launch.py planner:=dwb
```

### Step 4. rosbag 기록 + 실험 실행

```bash
# 터미널 3: rosbag 기록 시작
ros2 bag record \
  /cmd_vel \
  /scan \
  /odometry/filtered \
  /tf \
  /tf_static \
  /goal_pose \
  -o ~/navigation_stack_lab/experiments/bags/mppi_s1_01

# 터미널 4: patrol 실행
ros2 launch robot_base patrol.launch.py
```

> **S1 시나리오**: 로봇 출발 직후 복도 정면 1.5~2m 앞에 미지 장애물(박스 등) 배치
> **S2 시나리오**: 장애물 없이 좁은 복도 회전 구간 주행

### Step 5. 기록 중단 및 다음 run 준비

```bash
# rosbag 기록 중단
Ctrl+C

# 로봇 초기 위치로 복귀 후 다음 run 진행
```

---

## CPU load 측정

rosbag 기록과 별도로 실험 중 CPU 기록:

```bash
# 터미널 별도: 1초 간격으로 CPU 사용량 기록
python3 -c "
import psutil, time, csv, datetime
f = open('cpu_log.csv', 'w', newline='')
w = csv.writer(f)
w.writerow(['timestamp', 'cpu_percent'])
while True:
    w.writerow([datetime.datetime.now().isoformat(), psutil.cpu_percent(interval=1)])
    f.flush()
"
```

---

## 실험 결과 저장 구조

```
experiments/
├── bags/
│   ├── mppi_s1_01/
│   ├── mppi_s1_02/
│   ├── ...
│   ├── dwb_s2_05/
├── cpu_logs/
│   ├── mppi_s1_01_cpu.csv
│   └── ...
└── results/
    └── summary.csv   ← 분석 후 지표 정리
```

---

## 플래너 전환 체크리스트

각 run 시작 전 확인사항:

- [ ] Nav2 플래너 인자 확인 (`planner:=mppi` or `planner:=dwb`)
- [ ] 로봇 초기 위치 동일한지 확인
- [ ] S1의 경우 장애물 위치 동일하게 배치 (테이프로 바닥 표시 권장)
- [ ] rosbag 파일명 규칙 준수
- [ ] CPU log 파일명 run과 매칭
