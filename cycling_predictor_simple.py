#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
경륜 경주 1,2,3등 예측 프로그램
"""

import json
from datetime import datetime

def create_sample_data():
    """샘플 데이터로 테스트하는 함수"""
    print("경륜 경주 1,2,3등 예측 프로그램")
    print("=" * 40)
    print("샘플 데이터를 사용하여 테스트합니다.")
    
    # 가상의 선수 데이터 생성
    sample_players = [
        {"player_no": "20220001", "name": "김선수", "batting_score": 85.5, "training_score": 8.0},
        {"player_no": "20220002", "name": "이선수", "batting_score": 92.3, "training_score": 6.5},
        {"player_no": "20220003", "name": "박선수", "batting_score": 78.9, "training_score": 9.2},
        {"player_no": "20220004", "name": "최선수", "batting_score": 88.1, "training_score": 7.8},
        {"player_no": "20220005", "name": "정선수", "batting_score": 75.6, "training_score": 8.9},
        {"player_no": "20220006", "name": "강선수", "batting_score": 91.7, "training_score": 5.3},
        {"player_no": "20220007", "name": "윤선수", "batting_score": 82.4, "training_score": 7.1}
    ]
    
    # 총점 계산 및 정렬
    for player in sample_players:
        player["total_score"] = player["batting_score"] + player["training_score"]
    
    sample_players.sort(key=lambda x: x["total_score"], reverse=True)
    
    print("\n=== 샘플 데이터 예측 결과 ===")
    for i, player in enumerate(sample_players[:3]):
        print(f"{i+1}등 예상: {player[\"name\"]} (선수번호: {player[\"player_no\"]})")
        print(f"  - 총점: {player[\"total_score\"]:.2f}")
        print(f"  - 배번 점수: {player[\"batting_score\"]:.2f}")
        print(f"  - 안정성 점수: {player[\"training_score\"]:.2f}")
    
    return sample_players[:3]

if __name__ == "__main__":
    create_sample_data()
