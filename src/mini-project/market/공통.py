import sqlite3

import pandas as pd
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

def DB연결():
    연결 = sqlite3.connect("마켓.db")
    커서 = 연결.cursor()
    커서.execute("PRAGMA foreign_keys = ON")

    커서.execute("""
        CREATE TABLE IF NOT EXISTS 회원 (
           회원번호     INTEGER  PRIMARY KEY AUTOINCREMENT, 
           아이디       TEXT     NOT NULL UNIQUE, 
           비밀번호     TEXT     NOT NULL,
           이름        TEXT      NOT NULL
        )
    """)
    커서.execute("""
        CREATE TABLE IF NOT EXISTS 판매글 (
            글번호       INTEGER  PRIMARY KEY AUTOINCREMENT, 
            회원번호     INTEGER  NOT NULL ,
            제목         TEXT     NOT NULL CHECK(LENGTH(TRIM(제목)) > 0),
            내용         TEXT     NOT NULL,
            사용개월     INTEGER  CHECK(사용개월 >= 0 AND 사용개월 <= 36),
            박스여부     INTEGER  CHECK(박스여부 = 0 OR 박스여부 = 1),
            색상번호     INTEGER  CHECK(색상번호 >= 1 AND 색상번호 <= 5),
            가격         INTEGER  CHECK(가격 > 0),
            예측가격     INTEGER,
            상태         TEXT     DEFAULT '판매중' CHECK(상태 = '판매중' OR 상태 = '예약중' OR 상태 = '판매완료'),
            작성시간     TEXT     DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (회원번호) REFERENCES 회원(회원번호)
            )
    """)
    커서.execute("""
        CREATE TABLE IF NOT EXISTS 찜 (
            찜번호       INTEGER  PRIMARY KEY AUTOINCREMENT,
            회원번호     INTEGER  NOT NULL,
            글번호       INTEGER  NOT NULL,
            찜한시간     TEXT     DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (회원번호) REFERENCES 회원(회원번호),
            FOREIGN KEY (글번호) REFERENCES 판매글(글번호) ON DELETE CASCADE,
            UNIQUE (회원번호, 글번호)
            )
    """)
    커서.execute("""
        CREATE TABLE IF NOT EXISTS 시세 (
            번호         INTEGER  PRIMARY KEY AUTOINCREMENT,
            사용개월     INTEGER,
            박스여부     INTEGER,
            색상번호     INTEGER,
            가격         INTEGER  CHECK(가격 > 0)
            )
    """)
    커서.execute("SELECT COUNT(*) FROM 시세")
    시세건수 = 커서.fetchone()[0]
    if 시세건수 == 0:
        시세 = pd.read_csv("시세데이터.csv")                        # 1. csv 읽기                                    
        시세.to_sql("시세", 연결, if_exists="append", index=False)  # 2. 시세 테이블에 넣기

    연결.commit()
    return 연결, 커서


def 로그인확인():
    회원 = st.session_state.get("로그인한유저")
    if not 회원:
        st.warning("로그인부터 하세요.")
        st.page_link("main.py", label="로그인 페이지")
        return None
    if st.button("로그아웃"):
        st.session_state["로그인한유저"] = None
        st.switch_page("main.py")
    return 회원

def 모델학습(연결, 색상포함=True):
    # 1. 시세 테이블을 번호 오름차순으로 읽기
    시세 = pd.read_sql("SELECT * FROM 시세 ORDER BY 번호", 연결)
    # 2. X = 사용개월, 박스여부, 색상번호 / y = 가격
    칸 = ["사용개월", "박스여부"]
    if 색상포함:
        칸.append("색상번호")
    X = 시세[칸]
    y = 시세["가격"]
    # 3. 공부 80%, 시험 20%로 나누기 (random_state=42)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    # 4. 평균 가격 MAE와 직선 모델 MAE를 구하고 모델과 함께 반환
    평균 = y_train.mean()
    베이스라인MAE = mean_absolute_error(y_test, [평균] * len(y_test))
    모델 = LinearRegression()
    모델.fit(X_train, y_train)
    모델MAE = mean_absolute_error(y_test, 모델.predict(X_test))
    return 모델, 베이스라인MAE, 모델MAE

def 적정가격예측(모델, 사용개월, 박스여부, 색상번호):
    입력 = pd.DataFrame(
        [[사용개월, 박스여부, 색상번호]],
        columns=["사용개월", "박스여부", "색상번호"],
    )
    예측 = 모델.predict(입력)[0]
    예측 = int(round(예측 / 1000) * 1000)
    if 예측 < 10000:
        예측 = 10000
    return 예측

def 판정하기(가격, 예측가격):
    차이율 = (가격 - 예측가격) / 예측가격
    if 차이율 >= 0.1:
        등급 = "비쌈"
    elif 차이율 <= -0.1:
        등급 = "저렴"
    else:
        등급 = "적정"
    return f"{등급} ({차이율 * 100:+.1f}%)"


if __name__ == "__main__":
    연결, 커서 = DB연결()
    커서.execute("SELECT COUNT(*) FROM 시세")
    print("시세 건수:", 커서.fetchone()[0])