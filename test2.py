from pathlib import Path
import re
import traceback


def decode_log(raw_input: str):
    cleaned = raw_input.strip().strip('"').strip("'")
    log_path = Path(cleaned)

    if not log_path.exists():
        print(f"\n[오류] 파일을 찾을 수 없습니다: {log_path}")
        return

    raw_bytes = log_path.read_bytes()
    print(f"\n파일 크기: {len(raw_bytes)} bytes")

    encodings = ["utf-16", "utf-16-le", "cp949", "utf-8"]
    decoded_success = False

    for enc in encodings:
        try:
            text = raw_bytes.decode(enc)
            readable = re.findall(r"[a-zA-Z0-9가-힣\s\[\]:.-]", text)
            ratio = len(readable) / max(len(text), 1)

            if ratio > 0.7:
                print(
                    f"[성공] 인코딩 감지됨: {enc} (가독률 {ratio*100:.1f}%)"
                )
                print("-" * 60)
                for line in text.strip().splitlines()[-30:]:
                    print(line)
                print("-" * 60)
                decoded_success = True
                break
        except Exception:
            continue

    if not decoded_success:
        print(
            "[안내] 일반 텍스트가 아닙니다. (안티치트 자체 암호화/바이너리 파일)"
        )
        ascii_strings = re.findall(b"[ -~]{5,}", raw_bytes)
        if ascii_strings:
            print("내부 평문 문자열 추출(최근 30개):")
            print("-" * 60)
            for s in ascii_strings[-30:]:
                print(s.decode("ascii", errors="ignore"))
            print("-" * 60)
        else:
            print("완전 암호화된 파일이라 내용을 해독할 수 없습니다.")


def main():
    print("=" * 60)
    print("피파(FC 온라인) 보안 로그 인코딩 해독기")
    print("- 로그 파일을 창에 드래그 앤 드롭한 뒤 엔터를 누르세요.")
    print("- 종료하려면 exit 를 입력하세요.")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n로그 파일 경로 (종료: exit) > ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "종료"):
                print("프로그램을 종료합니다.")
                break

            decode_log(user_input)

        except (KeyboardInterrupt, EOFError):
            print("\n프로그램을 종료합니다.")
            break
        except Exception:
            print("\n[실행 중 예외 발생]")
            traceback.print_exc()


if __name__ == "__main__":
    main()
