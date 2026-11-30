# 1_글목록.py
import 도구들

db저장소 = 도구들.db.connect("게시판.db")
마우스 = db저장소.cursor()
마우스.execute("PRAGMA foreign_keys = ON")

# 로그인한 회원번호를 이용해서 회원번호가 작성한
# 글만 가져오기
# 글번호, 제목,작성자이름,시간
# 데이터가 중복적으로 나오지 않게하기 위해서
# 테이블을 나눠서 저장했다. 화면에서 요구하는거는
# 테이블들을 연결해서 한꺼번에 데이터 화면에 보이기!
# join 사용

#1. 세션
if "로그인한유저" not in 도구들.st.session_state:
    도구들.st.session_state["로그인한유저"] = None

#2. 세션에 데이터가 없으면 로그인할 수있는 main으로
# 보내기
도구들.st.title("글목록")

회원 = 도구들.st.session_state["로그인한유저"]

if 회원 == None:
    도구들.st.warning("로그인 부터 하세요!")
    도구들.st.page_link("main.py",
                         label="로그인 하기")
else:
    # 회원의 전체 정보
    # 회원의 번호만! 저장
    나 = 회원[0]
    도구들.st.write(나)

    # 1.조회 : 게시글 + 회원 (join)
    #  로그인된 회원의 번호를 이용해서 데이터 가져오기
    마우스.execute(f"""
        select
            게시글.글번호,
            게시글.제목,
            회원.이름,
            게시글.작성시간
        from
            게시글
        join
            회원
            on 게시글.회원번호 = 회원.회원번호
        where
            게시글.회원번호 = {나}
    """)

    글목록 = 마우스.fetchall()

    for 글번호, 제목, 이름, 시간 in 글목록:
        with 도구들.st.container(border=True):
            도구들.st.write(f"**{제목}**")
            도구들.st.caption(f"{이름} · {시간}")

              # 5. 입력: 보기 → 몇 번 글인지 세션에 기억 → 상세로 이동
            if 도구들.st.button("보기", key=f"보기{글번호}"):
               도구들.st.session_state["글번호"] = 글번호
               도구들.st.switch_page("pages/3_글상세.py")