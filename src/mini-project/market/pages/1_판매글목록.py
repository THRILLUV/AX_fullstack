import streamlit as st

from 공통 import DB연결, 로그인확인, 판정하기

st.set_page_config(page_title="판매글 목록", layout="wide")

st.markdown(
    """
    <style>
    [data-testid="stMainBlockContainer"] {
        max-width: 1300px;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"] {
        flex-wrap: nowrap;
        align-items: center;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"] > div {
        min-width: 0;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"] p {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"] button {
        white-space: nowrap;
        min-width: 4rem;
    }
    .st-key-board {
        gap: 0;
    }
    .st-key-board [data-testid="stHorizontalBlock"] {
        border-bottom: 1px solid rgba(250, 250, 250, 0.15);
        padding: 0.5rem 0;
    }
    .st-key-board [data-testid="stHorizontalBlock"]:first-child {
        border-bottom: 2px solid rgba(250, 250, 250, 0.4);
    }
    </style>
    """,
    unsafe_allow_html=True,
)
제목칸, 정렬칸 = st.columns([5, 1])
제목칸.title("판매글 목록")
정렬 = 정렬칸.selectbox("정렬", ["최신순", "가격 낮은 순", "가격 높은 순", "판매중만"])

회원 = 로그인확인()
if 회원 is None:
    st.stop()

정렬기준 = {
    "최신순": "판매글.작성시간 DESC",
    "가격 낮은 순": "판매글.가격 ASC",
    "가격 높은 순": "판매글.가격 DESC",
    "판매중만": "판매글.작성시간 DESC",
}[정렬]
조건 = "WHERE 판매글.상태 = '판매중'" if 정렬 == "판매중만" else ""

연결, 커서 = DB연결()
커서.execute(f"""
    SELECT
        판매글.글번호,
        판매글.제목,
        판매글.가격,
        판매글.예측가격,
        회원.이름,
        판매글.상태,
        datetime(판매글.작성시간, '+9 hours'),
        COUNT(찜.찜번호) AS 찜수
    FROM 판매글
    JOIN 회원 ON 판매글.회원번호 = 회원.회원번호
    LEFT JOIN 찜 ON 찜.글번호 = 판매글.글번호
    {조건}
    GROUP BY 판매글.글번호
    ORDER BY {정렬기준}
""")
글목록 = 커서.fetchall()

너비 = [0.8, 4.5, 1.5, 1.8, 2.0, 1.3, 0.5, 1.4, 1.1]

if not 글목록:
    st.info("아직 판매글이 없습니다.")
else:
    with st.container(key="board"):
        머리 = st.columns(너비)
        for 칸, 이름표 in zip(머리, ["번호", "제목", "가격", "예측·판정", "판매자", "상태", "찜", "작성시간", ""]):
            if 이름표:
                칸.markdown(f"**{이름표}**")
        for 글번호, 제목, 가격, 예측가격, 이름, 상태, 작성시간, 찜수 in 글목록:
            칸들 = st.columns(너비)
            칸들[0].write(str(글번호))
            칸들[1].write(f"[판매완료] {제목}" if 상태 == "판매완료" else 제목)
            칸들[2].write(f"{가격:,}원")
            if 예측가격:
                칸들[3].markdown(
                    f"<div style='font-size:0.8rem; line-height:1.4'>"
                    f"{예측가격:,}원<br>"
                    f"<span style='color:gray'>{판정하기(가격, 예측가격)}</span></div>",
                    unsafe_allow_html=True,
                )
            칸들[4].write(이름)
            칸들[5].write(상태)
            칸들[6].write(str(찜수))
            칸들[7].write(str(작성시간)[5:16])
            if 칸들[8].button("보기", key=f"보기{글번호}"):
                st.session_state["글번호"] = 글번호
                st.switch_page("pages/3_판매글상세.py")

_, 글쓰기칸 = st.columns([sum(너비[:-1]), 너비[-1]])
if 글쓰기칸.button("글쓰기", type="primary", width="stretch"):
    st.switch_page("pages/2_판매글쓰기.py")
