# 폴더명: posts
# 파일명: main.py

import 도구들

# 로그인한 회원 정보를 기억하기
# 도구들.st.session_state (딕셔너리)

도구들.st.title("우리 반 게시판")

탭1, 탭2 = 도구들.st.tabs(["로그인", "회원가입"])

# 회원테이블생성
#  디비명 : 게시판.db
# 게시판
#  - 로그인 하면 게시글을 작성
#  - 회원가입을 하면 로그인 후 글 작성
# 회원가입시 저장해야되는 데이터
#  회원번호,아이디,비밀번호, 이름
#  1. 테이블명 (members)
#  2. 제약조건?

db저장소 = 도구들.db.connect("게시판.db")
마우스 = db저장소.cursor()
마우스.execute("PRAGMA foreign_keys = ON")

마우스.execute("""
    create table if not exists 회원(
        회원번호  integer  primary key  autoincrement,
        아이디    text     not null  unique,
        비밀번호  text     not null,
        이름      text     not null
    )
""")
#1. 세션
if "로그인한유저" not in 도구들.st.session_state:
    도구들.st.session_state["로그인한유저"] = None


# 2. 로그인
with 탭1:
    아이디 = 도구들.st.text_input("아이디", key="로그인아이디").strip()
    비밀번호 = 도구들.st.text_input(
        "비밀번호", type="password", key="로그인비번"
    ).strip()

    if 도구들.st.button("로그인"):
        마우스.execute(f"""
            select * from 회원
            where 아이디 = '{아이디}' and 비밀번호 = '{비밀번호}'
        """)
        회원 = 마우스.fetchone()

        if 회원 == None:
            도구들.st.warning("아이디 또는 비밀번호를 확인하세요")
        else:
            # (회원번호, 아이디, 비밀번호, 이름)
            도구들.st.session_state["로그인한유저"] = 회원
            도구들.st.switch_page("pages/1_글목록.py")

# 3. 회원가입
with 탭2:
    새아이디 = 도구들.st.text_input("아이디", key="가입아이디").strip()
    새비번 = 도구들.st.text_input(
        "비밀번호", type="password", key="가입비번"
    ).strip()
    새이름 = 도구들.st.text_input("이름", key="가입이름").strip()

    if 도구들.st.button("가입하기"):
        if 새아이디 == "" or 새비번 == "" or 새이름 == "":
            도구들.st.warning("모두 입력하세요!")
        else:
            마우스.execute(
                f"select * from 회원 where 아이디 = '{새아이디}'"
            )

            if 마우스.fetchone() != None:
                도구들.st.warning("이미 있는 아이디예요!")
            else:
                마우스.execute(f"""
                    insert into 회원 (아이디, 비밀번호, 이름)
                    values ('{새아이디}', '{새비번}', '{새이름}')
                """)
                db저장소.commit()
                도구들.st.success(
                    f"{새이름}님 가입 완료! 로그인 탭에서 로그인하세요"
                )