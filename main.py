import os
from pathlib import Path


def scan_fifa_files():
    user_profile = Path(os.environ.get("USERPROFILE", ""))
    search_roots = [
        user_profile / "Documents",
        user_profile / "OneDrive",
        Path("C:/Nexon"),
        Path("D:/Nexon"),
        Path("C:/Program Files (x86)/Nexon"),
        user_profile / "AppData/Local",
        user_profile / "AppData/Roaming",
    ]

    target_filenames = {
        "fifasetup.ini",
        "commandline.txt",
        "graphics.ini",
        "user.ini",
    }
    folder_keywords = ("fc online", "fifa", "fczf", "nexon")
    found_files = []

    for root_path in search_roots:
        if not root_path.exists():
            continue

        for current_dir, dirs, files in os.walk(root_path):
            if "AppData" in str(root_path) and current_dir == str(root_path):
                dirs[:] = [
                    d
                    for d in dirs
                    if any(kw in d.lower() for kw in folder_keywords)
                ]

            dir_lower = current_dir.lower()
            is_fifa_dir = any(kw in dir_lower for kw in folder_keywords)

            for file in files:
                file_lower = file.lower()
                full_path = Path(current_dir) / file

                if file_lower in target_filenames or (
                    is_fifa_dir
                    and file_lower.endswith((".ini", ".txt", ".cfg", ".xml"))
                ):
                    found_files.append(full_path)

    return found_files, target_filenames


def print_list(found_files, target_filenames):
    print("\n" + "=" * 60)
    if not found_files:
        print("현재 남아있는 피파 설정 및 의심 파일이 없습니다.")
    else:
        print(f"총 {len(found_files)}개의 설정 파일을 찾았습니다:\n")
        for idx, f_path in enumerate(found_files, 1):
            print(f"[{idx}] {f_path}")

            if f_path.name.lower() in target_filenames:
                print("    --- [파일 내용 미리보기] ---")
                try:
                    content = f_path.read_text(encoding="utf-8", errors="ignore")
                    for line in content.strip().splitlines():
                        print(f"    | {line}")
                except Exception as e:
                    print(f"    | (읽기 실패: {e})")
                print("    ----------------------------")
    print("=" * 60)


def delete_target(file_path: Path):
    try:
        if file_path.exists():
            file_path.unlink()
            print(f"삭제 완료: {file_path}")
            return True
        else:
            print(f"이미 없는 파일입니다: {file_path}")
            return False
    except PermissionError:
        print(
            f"권한 오류(사용 중이거나 관리자 권한 필요): {file_path}"
        )
        return False
    except Exception as e:
        print(f"삭제 실패 ({file_path}): {e}")
        return False


def main():
    print("피파(FC 온라인) 설정 및 변조 의심 파일을 탐색 중입니다...")
    found_files, target_filenames = scan_fifa_files()
    print_list(found_files, target_filenames)

    while True:
        try:
            cmd = input("명령어 입력 > ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if not cmd:
            continue

        cmd_lower = cmd.lower()

        # 종료
        if cmd_lower in ("exit", "quit", "종료"):
            print("프로그램을 종료합니다.")
            break

        # 재스캔
        elif cmd_lower == "scan":
            print("다시 탐색 중...")
            found_files, target_filenames = scan_fifa_files()
            print_list(found_files, target_filenames)

        # 삭제 명령어 (dl ...)
        elif cmd_lower.startswith("dl "):
            target = cmd[3:].strip()  # 'dl ' 이후 문자열 추출

            if not found_files:
                print("삭제할 파일 목록이 비어 있습니다.")
                continue

            # 1) dl all / dl 올
            if target.lower() in ("all", "올"):
                confirm = input(
                    f"정말로 검색된 {len(found_files)}개 파일을 모두 삭제할까요? (y/n): "
                ).strip().lower()
                if confirm == "y":
                    for f_path in list(found_files):
                        if delete_target(f_path):
                            found_files.remove(f_path)
                    print("✨ 전체 삭제 작업이 완료되었습니다.")
                else:
                    print("취소되었습니다.")

            # 2) dl [번호] (예: dl 1)
            elif target.isdigit():
                idx = int(target) - 1
                if 0 <= idx < len(found_files):
                    f_path = found_files[idx]
                    if delete_target(f_path):
                        found_files.pop(idx)
                else:
                    print(f"잘못된 번호입니다. (1 ~ {len(found_files)} 사이 입력)")

            # 3) dl [파일명] (예: dl fifasetup.ini)
            else:
                matched = [
                    f for f in found_files if f.name.lower() == target.lower()
                ]
                if not matched:
                    print(f"목록에서 '{target}' 파일을 찾을 수 없습니다. (정확한 파일명이나 번호를 입력하세요)")
                else:
                    for f_path in matched:
                        if delete_target(f_path):
                            found_files.remove(f_path)

        else:
            print("알 수 없는 명령어입니다. ('dl all', 'dl 파일명', 'dl 번호', 'scan', 'exit')")


if __name__ == "__main__":
    main()