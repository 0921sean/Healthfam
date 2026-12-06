"""
사람별 누적 벌금 현황을 헬스팸 방에 올립니다. (요청이 있을 때만 수동 실행, 예약 없음)

    python3 penalty_status.py          # 문구만 출력
    python3 penalty_status.py --send   # 헬스팸 방에 전송 (launchd 로 실행해야 권한 창이 뜨지 않음)
"""

import datetime
import re
import sys

import healthfam_auto as h
from healthfam import PENALTY_FILE


def build():
    totals = {member: 0 for member in h.HEALTHFAM_MEMBERS}
    with open(PENALTY_FILE, encoding="utf-8") as f:
        for line in f:
            if ": " in line:
                name, amount = line.strip().split(": ")
                totals[name] = int(re.sub(r"\D", "", amount))
    with open(h.STATE_FILE, encoding="utf-8") as f:
        last_sunday = datetime.date.fromisoformat(f.read().strip()) + datetime.timedelta(days=6)
    rows = sorted(totals.items(), key=lambda item: (-item[1], item[0]))
    lines = ["[벌금 누적 현황]", f"지난 회식 이후 ~ {last_sunday:%m.%d} 주차까지", ""]
    lines += [f"{rank}. {name}  {amount:,}원" for rank, (name, amount) in enumerate(rows, 1)]
    lines += ["", f"합계: {sum(totals.values()):,}원", f"(총금액 {h.read_total():,}원은 이전 회식 잔액 포함)"]
    return "\n".join(lines)


if __name__ == "__main__":
    text = build()
    print(text)
    if "--send" in sys.argv:
        h.send(h.KMSG_ROOM, text)
        print("SENT")
