import streamlit as st

from 공통 import DB연결

st.set_page_config(page_title="중고 이어폰 마켓")
st.title("중고 이어폰 마켓")


연결, 커서 = DB연결()

if st.session_state.get("로그인한유저"):
    st.write(f"{st.session_state['로그인한유저'][3]}님 로그인 중")
    if st.button("로그아웃"):
        st.session_state["로그인한유저"] = None
        st.rerun()

탭1, 탭2 = st.tabs(["로그인", "회원가입"])

#1. 세션
if "로그인한유저" not in st.session_state:
    st.session_state["로그인한유저"] = None

#2. 로그인
with 탭1:
    아이디 = st.text_input("아이디", key="로그인아이디").strip()
    비밀번호 = st.text_input("비밀번호", type="password", key="로그인비번").strip()

    if st.button("로그인"):
        커서.execute(
            "SELECT * FROM 회원 WHERE 아이디 = ? AND 비밀번호 = ?",
            (아이디, 비밀번호),
        )
        회원 = 커서.fetchone()
        if 회원 is None:
            st.warning("아이디 또는 비밀번호를 확인하세요")
        else:
            st.session_state["로그인한유저"] = 회원
            st.switch_page("pages/1_판매글목록.py")

#3. 회원가입
with 탭2:
    새아이디 = st.text_input("아이디", key="가입아이디").strip()
    새비번 = st.text_input("비밀번호", type="password", key="가입비번").strip()
    새이름 = st.text_input("이름", key="가입이름").strip()

    if st.button("가입하기"):
        if 새아이디 == "" or 새비번 == "" or 새이름 == "":
            st.warning("모두 입력하세요")
        else:
            커서.execute("SELECT * FROM 회원 WHERE 아이디 = ?", (새아이디,))
            if 커서.fetchone() is not None:
                st.warning("이미 있는 아이디입니다.")
            else:
                커서.execute(
                    "INSERT INTO 회원 (아이디, 비밀번호, 이름) VALUES (?, ?, ?)",
                    (새아이디, 새비번, 새이름),
                )
                연결.commit()
                st.success(f"{새이름}님 가입 완료. 로그인 탭에서 로그인하세요")