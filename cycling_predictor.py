#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
경륜 경주 1,2,3등 예측 프로그램
공공데이터포털의 경륜 API를 활용하여 선수 정보를 분석하고 순위를 예측합니다.
"""

import json
from datetime import datetime
from typing import List, Dict, Tuple

# requests가 없는 경우를 위한 대안
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    print("Warning: requests 모듈이 없습니다. 샘플 데이터 모드만 사용 가능합니다.")

# pandas와 numpy가 없는 경우를 위한 대안
try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

class CyclingPredictor:
    """경륜 경주 예측 클래스"""
    
    def __init__(self, api_key: str):
        """
        초기화
        Args:
            api_key: 공공데이터포털 API 키
        """
        self.api_key = api_key
        self.base_url = "http://apis.data.go.kr/B551014/SRVC_OD_API_CYCLING"
        
    def get_player_batting_info(self, year: str, player_no: str) -> Dict:
        """
        선수 배번집계정보 조회
        Args:
            year: 조회년도 (YYYY)
            player_no: 선수번호
        Returns:
            선수 배번 정보 딕셔너리
        """
        url = f"{self.base_url}/getPlayerBattingInfo"
        params = {
            'serviceKey': self.api_key,
            'numOfRows': 10,
            'pageNo': 1,
            'resultType': 'json',
            'year': year,
            'playerNo': player_no
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            return data
        except requests.exceptions.RequestException as e:
            print(f"API 요청 오류: {e}")
            return {}
    
    def get_player_vs_info(self, player_no: str, vs_player_no: str) -> Dict:
        """
        선수 상대전적 정보 조회
        Args:
            player_no: 선수번호
            vs_player_no: 상대선수번호
        Returns:
            상대전적 정보 딕셔너리
        """
        url = f"{self.base_url}/getPlayerVsInfo"
        params = {
            'serviceKey': self.api_key,
            'numOfRows': 10,
            'pageNo': 1,
            'resultType': 'json',
            'playerNo': player_no,
            'vsPlayerNo': vs_player_no
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            return data
        except requests.exceptions.RequestException as e:
            print(f"API 요청 오류: {e}")
            return {}
    
    def get_player_training_info(self, player_no: str) -> Dict:
        """
        선수 훈련지 변동내역 정보 조회
        Args:
            player_no: 선수번호
        Returns:
            훈련지 변동내역 정보 딕셔너리
        """
        url = f"{self.base_url}/getPlayerTrainingInfo"
        params = {
            'serviceKey': self.api_key,
            'numOfRows': 10,
            'pageNo': 1,
            'resultType': 'json',
            'playerNo': player_no
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            return data
        except requests.exceptions.RequestException as e:
            print(f"API 요청 오류: {e}")
            return {}

class PlayerAnalyzer:
    """선수 성과 분석 클래스"""
    
    def __init__(self):
        self.player_scores = {}
    
    def calculate_batting_score(self, batting_data: Dict) -> float:
        """
        배번 정보를 바탕으로 선수 점수 계산
        Args:
            batting_data: 배번 정보 데이터
        Returns:
            계산된 점수
        """
        score = 0.0
        
        if not batting_data or 'response' not in batting_data:
            return score
        
        try:
            items = batting_data['response']['body']['items']
            if not items:
                return score
            
            # 배번별 가중치 (1번이 가장 높은 점수, 7번이 가장 낮은 점수)
            batting_weights = {1: 10, 2: 8, 3: 6, 4: 5, 5: 4, 6: 3, 7: 2}
            
            for item in items:
                batting_no = int(item.get('battingNo', 0))
                batting_count = int(item.get('battingCnt', 0))
                
                if batting_no in batting_weights:
                    score += batting_weights[batting_no] * batting_count
            
        except (KeyError, ValueError, TypeError) as e:
            print(f"배번 점수 계산 오류: {e}")
        
        return score
    
    def calculate_vs_score(self, vs_data: Dict) -> float:
        """
        상대전적을 바탕으로 선수 점수 계산
        Args:
            vs_data: 상대전적 데이터
        Returns:
            계산된 점수
        """
        score = 0.0
        
        if not vs_data or 'response' not in vs_data:
            return score
        
        try:
            items = vs_data['response']['body']['items']
            if not items:
                return score
            
            for item in items:
                win_cnt = int(item.get('winCnt', 0))
                lose_cnt = int(item.get('loseCnt', 0))
                draw_cnt = int(item.get('drawCnt', 0))
                
                # 승률 기반 점수 계산
                total_games = win_cnt + lose_cnt + draw_cnt
                if total_games > 0:
                    win_rate = win_cnt / total_games
                    score += win_rate * 100
                
        except (KeyError, ValueError, TypeError) as e:
            print(f"상대전적 점수 계산 오류: {e}")
        
        return score
    
    def calculate_training_score(self, training_data: Dict) -> float:
        """
        훈련지 변동내역을 바탕으로 선수 점수 계산 (안정성 평가)
        Args:
            training_data: 훈련지 변동내역 데이터
        Returns:
            계산된 점수
        """
        score = 10.0  # 기본 점수
        
        if not training_data or 'response' not in training_data:
            return score
        
        try:
            items = training_data['response']['body']['items']
            if not items:
                return score
            
            # 훈련지 변동이 적을수록 높은 점수 (안정성)
            change_count = len(items)
            score = max(0, 10 - change_count * 2)
            
        except (KeyError, ValueError, TypeError) as e:
            print(f"훈련지 점수 계산 오류: {e}")
        
        return score

class RacePredictor:
    """경주 결과 예측 클래스"""
    
    def __init__(self, predictor: CyclingPredictor):
        self.predictor = predictor
        self.analyzer = PlayerAnalyzer()
    
    def analyze_player(self, player_no: str, year: str = None) -> Dict:
        """
        개별 선수 분석
        Args:
            player_no: 선수번호
            year: 분석년도 (기본값: 현재년도)
        Returns:
            선수 분석 결과
        """
        if year is None:
            year = str(datetime.now().year)
        
        # 각종 데이터 수집
        batting_data = self.predictor.get_player_batting_info(year, player_no)
        training_data = self.predictor.get_player_training_info(player_no)
        
        # 점수 계산
        batting_score = self.analyzer.calculate_batting_score(batting_data)
        training_score = self.analyzer.calculate_training_score(training_data)
        
        total_score = batting_score + training_score
        
        return {
            'player_no': player_no,
            'batting_score': batting_score,
            'training_score': training_score,
            'total_score': total_score,
            'batting_data': batting_data,
            'training_data': training_data
        }
    
    def predict_top3(self, player_numbers: List[str], year: str = None) -> List[Dict]:
        """
        7명의 선수 중 1,2,3등 예측
        Args:
            player_numbers: 선수번호 리스트 (7명)
            year: 분석년도
        Returns:
            상위 3명의 선수 정보 리스트
        """
        if len(player_numbers) != 7:
            raise ValueError("경륜은 7명의 선수가 참가해야 합니다.")
        
        print("선수들을 분석 중입니다...")
        
        # 모든 선수 분석
        player_analyses = []
        for i, player_no in enumerate(player_numbers):
            print(f"선수 {i+1}/7 분석 중... (선수번호: {player_no})")
            analysis = self.analyze_player(player_no, year)
            player_analyses.append(analysis)
        
        # 점수순으로 정렬
        player_analyses.sort(key=lambda x: x['total_score'], reverse=True)
        
        # 상위 3명 반환
        top3 = player_analyses[:3]
        
        print("\n=== 예측 결과 ===")
        for i, player in enumerate(top3):
            print(f"{i+1}등 예상: 선수번호 {player['player_no']} (점수: {player['total_score']:.2f})")
            print(f"  - 배번 점수: {player['batting_score']:.2f}")
            print(f"  - 안정성 점수: {player['training_score']:.2f}")
        
        return top3

def create_sample_data():
    """샘플 데이터로 테스트하는 함수"""
    print("샘플 데이터를 사용하여 테스트합니다.")
    
    # 가상의 선수 데이터 생성
    sample_players = [
        {'player_no': '20220001', 'name': '김선수', 'batting_score': 85.5, 'training_score': 8.0},
        {'player_no': '20220002', 'name': '이선수', 'batting_score': 92.3, 'training_score': 6.5},
        {'player_no': '20220003', 'name': '박선수', 'batting_score': 78.9, 'training_score': 9.2},
        {'player_no': '20220004', 'name': '최선수', 'batting_score': 88.1, 'training_score': 7.8},
        {'player_no': '20220005', 'name': '정선수', 'batting_score': 75.6, 'training_score': 8.9},
        {'player_no': '20220006', 'name': '강선수', 'batting_score': 91.7, 'training_score': 5.3},
        {'player_no': '20220007', 'name': '윤선수', 'batting_score': 82.4, 'training_score': 7.1}
    ]
    
    # 총점 계산 및 정렬
    for player in sample_players:
        player['total_score'] = player['batting_score'] + player['training_score']
    
    sample_players.sort(key=lambda x: x['total_score'], reverse=True)
    
    print("\n=== 샘플 데이터 예측 결과 ===")
    for i, player in enumerate(sample_players[:3]):
        print(f"{i+1}등 예상: {player['name']} (선수번호: {player['player_no']})")
        print(f"  - 총점: {player['total_score']:.2f}")
        print(f"  - 배번 점수: {player['batting_score']:.2f}")
        print(f"  - 안정성 점수: {player['training_score']:.2f}")
    
    return sample_players[:3]

def main():
    """메인 실행 함수"""
    print("경륜 경주 1,2,3등 예측 프로그램")
    print("=" * 40)
    
    # API 키가 없는 경우 샘플 데이터로 테스트
    api_key = input("공공데이터포털 API 키를 입력하세요 (없으면 Enter로 샘플 테스트): ").strip()
    
    if not api_key:
        create_sample_data()
        return
    
    # 실제 API 사용
    predictor = CyclingPredictor(api_key)
    race_predictor = RacePredictor(predictor)
    
    # 선수 번호 입력
    print("\n7명의 선수 번호를 입력하세요:")
    player_numbers = []
    for i in range(7):
        player_no = input(f"선수 {i+1} 번호: ").strip()
        player_numbers.append(player_no)
    
    # 분석 년도 입력
    year = input(f"분석할 년도를 입력하세요 (기본값: {datetime.now().year}): ").strip()
    if not year:
        year = None
    
    try:
        # 예측 실행
        top3 = race_predictor.predict_top3(player_numbers, year)
        
        # 결과 저장
        result_file = f"cycling_prediction_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(top3, f, ensure_ascii=False, indent=2)
        
        print(f"\n예측 결과가 {result_file}에 저장되었습니다.")
        
    except Exception as e:
        print(f"예측 중 오류가 발생했습니다: {e}")

if __name__ == "__main__":
    main()