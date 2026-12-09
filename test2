from pathlib import Path
import re

# 친구가 받은 보안 로그 파일 경로를 여기에 넣으세요
log_path = Path(r"C:\Nexon\EA SPORTS(TM) FC ONLINE\BlackCipher\BlackCipher64.log")

if not log_path.exists():
    print(f"파일을 찾을 수 없습니다: {log_path}")
else:
    raw_bytes = log_path.read_bytes()
    print(f"파일 크기: {len(raw_bytes)} bytes\n")

    # 1. 주요 인코딩 순차 테스트
    encodings = ["utf-16", "utf-16-le", "cp949", "utf-8"]
    decoded_success = False

    for enc in encodings:
        try:
            text = raw_bytes.decode(enc)
            # 정상적인 알파벳/한글/숫자 비율이 높으면 성공으로 간주
            readable = re.findall(r"[a-zA-Z0-9가-힣\s\[\]:.-]", text)
            ratio = len(readable) / max(len(text), 1)

            if ratio > 0.7:
                print(f"[성공] 인코딩 감지됨: {enc} (가독률 {ratio*100:.1f}%)")
                print("-" * 60)
                # 마지막 30줄만 출력 (가장 최근 에러 확인용)
                lines = text.strip().splitlines()
                for line in lines[-30:]:
                    print(line)
                print("-" * 60)
                decoded_success = True
                break
        except Exception:
            continue

    # 2. 모든 일반 인코딩 실패 시 -> 암호화(XOR 등)된 바이너리 파일
    if not decoded_success:
        print("[안내] 일반 텍스트 인코딩이 아닙니다. (안티치트 자체 암호화/바이너리 로그)")
        # 바이너리 속에 평문 ASCII 문자열(DLL 이름, 에러 코드 등)만이라도 강제 추출
        ascii_strings = re.findall(b"[ -~]{5,}", raw_bytes)
        if ascii_strings:
            print("바이너리 내부에서 추출된 평문 문자열(최근 30개):")
            print("-" * 60)
            for s in ascii_strings[-30:]:
                print(s.decode("ascii", errors="ignore"))
            print("-" * 60)
        else:
            print("완전 암호화된 파일이라 외부에서 내용을 읽을 수 없습니다.")
