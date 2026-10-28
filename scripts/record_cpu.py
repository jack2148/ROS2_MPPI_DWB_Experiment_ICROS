import psutil
import time
import csv
import datetime
import argparse
import sys
import os

def main():
    # 커맨드라인 인자 파싱을 위한 설정
    parser = argparse.ArgumentParser(description='Record CPU load for ROS2 Navigation experiments.')
    parser.add_argument('run_name', type=str, help='실험 런(Run)의 이름 (예: mppi_s1_01)')
    parser.add_argument('--out_dir', type=str, default='experiments/cpu_logs', help='CSV 파일이 저장될 폴더 경로')
    
    args = parser.parse_args()
    
    # 출력될 폴더가 없다면 자동으로 생성
    os.makedirs(args.out_dir, exist_ok=True)
    
    # 파일명 조립 (예: mppi_s1_01_cpu.csv)
    file_name = f"{args.run_name}_cpu.csv"
    file_path = os.path.join(args.out_dir, file_name)
    
    print(f"[*] CPU 사용량 기록을 시작합니다...")
    print(f"[*] 파일 저장 위치: {os.path.abspath(file_path)}")
    print(f"[*] 안전하게 기록을 종료하려면 터미널에서 Ctrl+C 를 누르세요.\n")
    
    try:
        # 파일을 쓰기 모드('w')로 열고 CSV 작성 준비
        with open(file_path, 'w', newline='') as f:
            w = csv.writer(f)
            # 첫 번째 줄(Header) 작성
            w.writerow(['timestamp', 'cpu_percent'])
            
            # 무한 루프: 1초마다 CPU 사용량 측정 및 기록
            while True:
                current_time = datetime.datetime.now().isoformat()
                cpu_usage = psutil.cpu_percent(interval=1)
                
                w.writerow([current_time, cpu_usage])
                f.flush() # 즉시 디스크에 쓰도록 강제 (중간에 꺼져도 데이터 보존)
                
    except KeyboardInterrupt:
        # 사용자가 Ctrl+C를 눌렀을 때 안전하게 종료하는 로직
        print(f"\n[*] CPU 사용량 기록이 정상적으로 종료되었습니다.")
        print(f"[*] 최종 저장된 파일: {os.path.abspath(file_path)}")
        sys.exit(0)

if __name__ == '__main__':
    main()
