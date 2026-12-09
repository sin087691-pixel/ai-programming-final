# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python main.py
"""
import csv

import config

# 같은 과목인데 다르게 적힌 이름 (공백을 지운 뒤 소문자로 비교)
별칭 = {
    "english": "영어",
    "math": "수학",
    "programming": "프로그래밍",
}


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다. 파일이 없으면 알리고 빈 목록."""
    try:
        with open(경로, encoding="utf-8-sig") as f:
            return list(csv.DictReader(f, skipinitialspace=True))
    except FileNotFoundError:
        print("파일을 찾을 수 없습니다: %s" % 경로)
        return []


def 분류_정리(이름):
    """공백을 모두 지우고 별칭이면 대표 이름으로 바꾼다. 예: '영 어'→'영어', 'English'→'영어'"""
    이름 = "".join(이름.split())
    return 별칭.get(이름.lower(), 이름)


def 수치_검사(원값, 최댓값):
    """(정수, None) 또는 (None, 버린 이유)를 돌려준다."""
    if 원값 is None or 원값.strip() == "":
        return None, "수치가 비어 있음"
    try:
        값 = int(원값)
    except ValueError:
        return None, "숫자가 아님"
    if 값 < 0 or 값 > 최댓값:
        return None, "범위 밖"
    return 값, None


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}
    for 행 in 행들:
        값, 이유 = 수치_검사(행[설정["수치열"]], 설정["최댓값"])
        if 이유 is not None:
            버림[이유] += 1
            continue
        분류 = 분류_정리(행[설정["분류열"]])
        남김.append((행[설정["날짜열"]], 분류, 값))
    return 남김, 버림


def 집계(남김):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 한 번에 계산한다. 행이 없으면 평균은 None."""
    합계, 건수, 최대 = {}, {}, {}
    for 날짜, 분류, 값 in 남김:
        합계[분류] = 합계.get(분류, 0) + 값
        건수[분류] = 건수.get(분류, 0) + 1
        최대[분류] = max(최대.get(분류, 값), 값)
    평균 = sum(합계.values()) / len(남김) if 남김 else None
    return 합계, 건수, 최대, 평균


def 표_출력(제목, 표, 단위):
    """값이 큰 순서로 한 줄씩 찍는다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    합계, 건수, 최대, 평균 = 집계(남김)
    표_출력("분류별 합계", 합계, 단위)
    표_출력("분류별 건수", 건수, "건")
    표_출력("분류별 최댓값", 최대, 단위)
    print()
    if 평균 is None:
        print("전체 평균: 분석할 행이 없습니다")
    else:
        print("전체 평균: %.1f %s" % (평균, 단위))

def 월별_집계(남김):
    """날짜 앞 7글자(YYYY-MM)로 묶어 월별 합계와 건수를 돌려준다."""
    합계, 건수 = {}, {}
    for 날짜, 분류, 값 in 남김:
        월 = 날짜.strip()[:7]
        합계[월] = 합계.get(월, 0) + 값
        건수[월] = 건수.get(월, 0) + 1
    return 합계, 건수


def 월별_출력(남김, 설정):
    """월별 합계 · 건수 · 평균과 전월 대비 증감을 찍는다."""
    단위 = 설정["단위"]
    합계, 건수 = 월별_집계(남김)
    print()
    print("[월별 비교]")
    이전 = None
    for 월 in sorted(합계):
        줄 = "  %-8s 합계 %8s %s · %3d 건 · 평균 %6.1f %s" % (
            월, format(합계[월], ","), 단위, 건수[월], 합계[월] / 건수[월], 단위)
        if 이전 is not None:
            줄 += " · 전월 대비 %s" % format(합계[월] - 합계[이전], "+,")
        print(줄)
        이전 = 월


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    월별_출력(남김, 설정)


if __name__ == "__main__":
    main()