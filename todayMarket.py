import pandas as pd
import json
import os
import numpy as np
import sys

def update_market_dashboard(file_name):
    print("1. [진행] 스크립트 시작...")
    
    # 주피터 노트북 환경에서는 __file__ 대신 os.getcwd()를 사용합니다.
    current_dir = os.getcwd() 
    csv_path = os.path.join(current_dir, file_name)
    json_path = os.path.join(current_dir, 'ui_indicators_realtime.json')

    print(f"2. [진행] 파일 찾는 중: {csv_path}")

    if not os.path.exists(csv_path):
        print("--------------------------------------------------")
        print(f"!!! 에러: '{file_name}' 파일을 찾을 수 없습니다.")
        print(f"!!! 현재 폴더 목록: {os.listdir(current_dir)}")
        print(f"!!! 해결책: CSV 파일을 {current_dir} 폴더로 옮기세요.")
        print("--------------------------------------------------")
        return

    try:
        print("3. [진행] CSV 데이터 읽는 중...")
        df = pd.read_csv(csv_path)
        
        latest_data = df.iloc[-1]
        current_round = len(df)
        print(f"4. [진행] 분석 데이터 날짜: {latest_data['date']} ({current_round}회차)")

        spread = latest_data['max_amount'] - latest_data['min_amount']
        safe_mean = latest_data['mean'] if latest_data['mean'] > 0 else 1
        premium_ratio = latest_data['max_amount'] / safe_mean

        def get_score(val, series):
            s_min, s_max = series.min(), series.max()
            if s_max == s_min: return 50
            return int(((val - s_min) / (s_max - s_min)) * 100)

        realtime_json = {
            "date": str(latest_data['date']),
            #"action_count": f"{int(current_round)}회차",
            "indicators": {
                "spread": {
                    "display_value": f"{int(spread):,}원",
                    "bar_score": get_score(spread, df['max_amount'] - df['min_amount'])
                },
                "premium": {
                    "display_value": f"{get_score(premium_ratio, df['max_amount'] / safe_mean)}점",
                    "bar_score": get_score(premium_ratio, df['max_amount'] / safe_mean)
                },
                "mean_price": {
                    "display_value": f"{int(latest_data['mean']):,}원",
                    # 최소값을 무시하고 0 ~ Max 범위로 계산
                    "bar_score": int((latest_data['mean'] / df['mean'].max()) * 100)
                }
            },
            "comment": f"{latest_data['date']} 기준. 시세 분석 완료."
        }

        print("5. [진행] JSON 파일 저장 중...")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(realtime_json, f, indent=4, ensure_ascii=False)
        
        print(f"6. [성공] 모든 작업 완료! 저장 위치: {json_path}")

    except Exception as e:
        print(f"!!! 비상 에러 발생: {e}")

# 실행부
if __name__ == "__main__":
    # 파일 경로 입력 시 오타 주의 (..code/ -> ../code/ 또는 그냥 파일명)
    update_market_dashboard('26_Q1freesia_sol.csv')