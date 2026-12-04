import numpy as np
import pandas as pd

np.random.seed(42)
개수 = 50
사용개월 = np.random.randint(0, 37, 개수)
박스여부 = np.random.randint(0, 2, 개수)
색상번호 = np.random.randint(1, 6, 개수)
노이즈 = np.random.randint(-10000, 10001, 개수)
가격 = 150000 - 3000 * 사용개월 + 20000 * 박스여부 + 노이즈
가격 = (가격 // 1000) * 1000
표 = pd.DataFrame({"사용개월": 사용개월, "박스여부": 박스여부, "색상번호": 색상번호, "가격": 가격})
표.to_csv("시세데이터.csv", index=False, encoding="utf-8-sig")
print(표.head())
print(len(표), "줄 저장 완료")
