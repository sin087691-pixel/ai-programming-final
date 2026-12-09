# -*- coding: utf-8 -*-
"""main.py 테스트.   실행: python -m pytest -v"""
import pytest

import config
import main

설정 = config.DOMAINS["공부시간"]


def 행(과목, 시간, 날짜="2026-03-01"):
    return {"날짜": 날짜, "과목": 과목, "시간": 시간}


# ── fix ① : 범위 경계와 오류 처리 ──
def test_최댓값과_같은_값은_남긴다():
    남김, 버림 = main.정제([행("수학", "600")], 설정)
    assert 남김 == [("2026-03-01", "수학", 600)]
    assert 버림["범위 밖"] == 0


def test_최댓값을_넘으면_버린다():
    남김, 버림 = main.정제([행("수학", "601")], 설정)
    assert 남김 == []
    assert 버림["범위 밖"] == 1


def test_0은_남기고_음수는_버린다():
    남김, 버림 = main.정제([행("수학", "0"), 행("수학", "-1")], 설정)
    assert 남김 == [("2026-03-01", "수학", 0)]
    assert 버림["범위 밖"] == 1


def test_빈값은_버린다():
    남김, 버림 = main.정제([행("수학", ""), 행("수학", "   ")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 2


def test_숫자가_아니면_버린다():
    남김, 버림 = main.정제([행("수학", "abc"), 행("수학", "1.5")], 설정)
    assert 남김 == []
    assert 버림["숫자가 아님"] == 2


def test_없는_파일은_빈_목록과_안내문(capsys):
    assert main.읽기("data/없는파일.csv") == []
    assert "찾을 수 없습니다" in capsys.readouterr().out


# ── fix ② : 과목 이름 통일 ──
@pytest.mark.parametrize("원래, 기대", [
    ("영 어", "영어"), ("English", "영어"), ("ENGLISH", "영어"),
    ("Math", "수학"), ("수 학", "수학"), ("Programming", "프로그래밍"),
    ("물 리", "물리"), (" 수학 ", "수학"), ("화학", "화학"),
])
def test_분류_정리(원래, 기대):
    assert main.분류_정리(원래) == 기대


# ── 실제 데이터 전체 확인 ──
def test_실제_파일_결과():
    행들 = main.읽기(설정["파일"])
    남김, 버림 = main.정제(행들, 설정)
    assert len(행들) == 102
    assert len(남김) == 98
    assert 버림 == {"수치가 비어 있음": 4, "숫자가 아님": 0, "범위 밖": 0}
    건수 = {}
    for _, 과목, _ in 남김:
        건수[과목] = 건수.get(과목, 0) + 1
    assert 건수 == {"수학": 31, "영어": 30, "프로그래밍": 22, "물리": 15}