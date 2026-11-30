# join.py

import sqlite3 as db
import streamlit as st


# join?
#  - 테이블과 테이블을 연결해서 데이터 보이기

# 관계(Relationship)
#  - 표와 표가  하나에 몇개씩 연결되는지

# 외래키 (Foregin Key)
#  - 테이블 연결시 필요한 key

# 디비 생성
db저장소 = db.connect("배달.db")
마우스 = db저장소.cursor()

# sqlite3 는 테이블을 연결하는 설정이 off
마우스.execute("PRAGMA foreign_keys = ON")

# 배달앱을 만들면서 가게저장하기 , 가게에 메뉴들 저장
# 가게명, 가게전화번호
마우스.execute("""
    create table if not exists 가게(
        가게번호   integer  primary key  autoincrement,
        가게명     text     not null,
        가게전화번호   text     not null

    )
""")


마우스.execute("""
    create table if not exists 메뉴(
        메뉴번호   integer  primary key  autoincrement,
        메뉴명     text     not null,
        가격      integer     not null,
        가게번호   integer     not null,
        foreign key (가게번호) references  가게(가게번호)
    )
""")

# 외래키: 메뉴에 적는 가게번호는 가게 표에 있어야한다.
#        외래키 설정 시 타입은 항상 똑같이 맞춘다.
# 조인: 같은 가게 번호를 찾아 메뉴를 함께 넣어준다.
#
st.title("배달앱")


# 데이터 추가
# 가게 한곳!
# 마우스.execute("""
#     insert into 가게 (가게명,가게전화번호)
#     values ('황금치킨','02-1234-1234')
# """)

# 마우스.execute("""
#     insert into 메뉴 (메뉴명,가격,가게번호)
#     values ('후라이드',19000,1),
#             ('양념치킨',     19000, 1),
#             ('간장치킨',     20000, 1)
# """)

# st.subheader("메뉴출력 - join")

# 마우스.execute("""
#     select
#         가게.가게명,
#         메뉴.메뉴명,
#         메뉴.가격

#     from 메뉴
#     join 가게
#       on 메뉴.가게번호 = 가게.가게번호
# """)

# for 가게명,메뉴명,가격 in 마우스.fetchall():
#     st.write(f"{가게명} -  {메뉴명} | {가격}원")

마우스.execute("""
    create table if not exists 회원(
        회원번호  integer  primary key autoincrement,
        이름      text    not null
    )
""")

# 테이블을 분리했으니 분리한 데이터가
# 누구 껀지 알려면 테이블들끼리 연결해야된다


마우스.execute("""
        create table if not exists 배송지(
        배송지번호  integer  primary key autoincrement,
        주소      text    not null,
        회원번호   integer  not null,

        -- 연결할 테이블 설정
        foreign key (회원번호) references  회원(회원번호)
    )
""")

마우스.execute("""
        create table if not exists 주문내역(
        주문번호  integer  primary key autoincrement,
        메뉴명      text    not null,
        회원번호   integer  not null,

        -- 연결할 테이블 설정
        foreign key (회원번호) references  회원(회원번호)
    )
""")

# 테이블 연결시 설정
# foreign key (현재테이블컬럼명)
# references 연결할테이블명(대표키(primary key))


마우스.execute("""
        INSERT INTO 주문내역 (메뉴명, 회원번호)
        VALUES ('후라이드치킨', 1),
               ('치즈피자', 1)
        """)


# 마우스.execute("""
#         INSERT INTO 회원 (이름)
#         VALUES ('서준')
#     """)

# 마우스.execute("""
#         INSERT INTO 배송지 (주소, 회원번호)
#         VALUES ('햇살로 10, 101호', 1),
#                ('달빛로 20, 302호', 1)
#     """)


db저장소.commit()
db저장소.close()

# 테이블안에 값이 반복되서 나눴다!
# 나눴더니 누구 건지 모른다
# 이어 줘야한다 (외래키)
# 몇개가 이어지는지가 관계
# 관계를 보고 외래키 자리를 정한다.

# 하나의 가게에는 여러개의 메뉴가 있다.
# 가게 하나에 여러개의 리뷰가 있다.
# 회원 한명이 여러개의 배송지를 가지고 있다.

# 회원 한명이 여러개의 주문 내역을 가지고 있다.
# 외래키는 많은 쪽에 외래키 컬럼을 넣기!

# 배달 앱에서 내 쿠폰만 보기
# 한명의 회원이 여러개의 쿠폰을 가질 수있다.
# 쿠폰 테이블
#  쿠폰번호  쿠폰명, 외래키설정
#  누구의 쿠폰인지 회원테이블과 연결한다.
# 무료배달
# 3천원 할인
# 10% 할인
# 서준이 3개    유나 2개 (무료배달,3000원할인)