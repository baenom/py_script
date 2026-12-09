import datetime
import os
from pathlib import Path
import subprocess


def run_cmd(cmd):
    try:
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            shell=True,
            encoding="cp949",
            errors="ignore",
        )
        return res.stdout.strip()
    except Exception as e:
        return f"실행 오류: {e}"


def check_windows_activation():
    print("\n[1] 윈도우 정품 인증 및 KMS 크랙 흔적 검사")
    print("-" * 55)
    out = run_cmd("cscript //nologo C:\\Windows\\System32\\slmgr.vbs /xpr")
    print(f"- 인증 상태: {out}")
    if "만료" in out or "expire" in out.lower():
        print(
            "  [경고] 180일 단위 볼륨(KMS) 인증입니다. 크랙 툴 에뮬레이터가 안티치트와 충돌할 가능성이 매우 높습니다!"
        )

    # 대표적인 KMS 크랙 백그라운드 프로세스/서비스 확인
    kms_keywords = [
        "sppextcomobjpatcher",
        "kms",
        "autokms",
        "kmspico",
        "secaudit",
    ]
    tasks = run_cmd("tasklist").lower()
    detected_kms = [kw for kw in kms_keywords if kw in tasks]
    if detected_kms:
        print(
            f"  [위험] 백그라운드에서 크랙 관련 프로세스 감지됨 -> {detected_kms}"
        )
    else:
        print("  [정상] 실행 중인 KMS 크랙 프로세스는 발견되지 않았습니다.")


def check_conflict_processes():
    print("\n[2] 안티치트 / 오버레이 / 매크로 충돌 프로세스 검사")
    print("-" * 55)
    conflict_targets = {
        "vgtray.exe": "라이엇 뱅가드 (발로란트/롤 안티치트 - 충돌 빈도 매우 높음)",
        "vgc.exe": "라이엇 뱅가드 서비스",
        "beservice.exe": "배틀아이 (배그 등 안티치트)",
        "easyanticheat.exe": "이지안티치트",
        "msiafterburner.exe": "MSI 애프터버너 (오버클럭/모니터링)",
        "rtss.exe": "리바튜너 (프레임 오버레이 - 변조 감지 주범)",
        "lghub.exe": "로지텍 G HUB (매크로/오버레이)",
        "icue.exe": "커세어 iCUE (RGB/매크로)",
        "armourycrate.exe": "ASUS Armoury Crate",
        "cheatengine": "치트엔진 관련 프로세스",
    }

    tasks = run_cmd("tasklist").lower()
    found = []
    for proc, desc in conflict_targets.items():
        if proc in tasks:
            found.append(f"- {proc} -> {desc}")

    if found:
        print("[경고] 현재 백그라운드에서 충돌 의심 프로그램이 실행 중입니다:")
        for item in found:
            print(f"  {item}")
    else:
        print("[정상] 알려진 주요 충돌 프로세스가 실행 중이지 않습니다.")


def check_event_viewer_crashes():
    print("\n[3] 윈도우 이벤트 뷰어 최근 게임/보안 크래시 로그 분석")
    print("-" * 55)
    # PowerShell을 이용해 최근 3일 내 Application 에러 로그 중 피파/넥슨 관련 기록 추출
    ps_script = (
        "Get-WinEvent -FilterHashtable @{LogName='Application'; Level=2; StartTime=(Get-Date).AddDays(-30)} -ErrorAction SilentlyContinue | "
        "Where-Object {$_.Message -match 'fczf|fifa|nexon|ngs|blackcipher|nvlddmkm|d3d'} | "
        "Select-Object -First 5 TimeCreated, ProviderName, Message | Format-List"
    )
    logs = run_cmd(f'powershell -Command "{ps_script}"')

    if not logs:
        print(
            "- 최근 30일간 이벤트 뷰어에 기록된 직접적인 앱 크래시 로그가 없습니다."
        )
        print(
            "  (단순 네트워크 끊김이나 보안 모듈의 강제 조용한 종료(Silent Exit)일 가능성이 높음)"
        )
    else:
        print("[위험] 최근 발견된 크래시/오류 기록:")
        for line in logs.splitlines():
            if any(
                k in line
                for k in [
                    "TimeCreated",
                    "오류 있는 응용 프로그램",
                    "오류 있는 모듈",
                    "예외 코드",
                    "Faulting",
                    "Exception",
                ]
            ):
                print(f"  {line.strip()}")


def check_fifa_logs_and_modified_files():
    print("\n[4] 피파 로컬 설정 파일 및 자체 크래시 덤프(CrashDump) 확인")
    print("-" * 55)
    user_profile = Path(os.environ.get("USERPROFILE", ""))
    check_dirs = [
        user_profile / "Documents" / "FC ONLINE",
        user_profile / "OneDrive" / "문서" / "FC ONLINE",
        user_profile / "OneDrive" / "Documents" / "FC ONLINE",
        Path("C:/Nexon/EA SPORTS(TM) FC ONLINE"),
    ]

    found_any = False
    for d in check_dirs:
        if not d.exists():
            continue
        found_any = True
        print(f"[폴더 확인] {d}")

        # 덤프 파일(.dmp)이나 로그 파일 검색
        dumps = list(d.rglob("*.dmp")) + list(d.rglob("*crash*.txt"))
        if dumps:
            print(
                f"  [위험] 게임 자체 크래시 덤프 발견 ({len(dumps)}개): 가장 최근 파일 -> {dumps[-1].name}"
            )

        # fifasetup.ini 내용 검사
        ini_file = d / "fifasetup.ini"
        if ini_file.exists():
            print("  [파일] fifasetup.ini 내용:")
            content = ini_file.read_text(encoding="utf-8", errors="ignore")
            for line in content.strip().splitlines():
                print(f"     | {line}")

        # commandline.txt 등 임의 추가 파일 확인
        cmd_file = d / "commandline.txt"
        if cmd_file.exists():
            print(
                f"  [주의] 임의 실행 인자 파일(commandline.txt) 존재함! 내용: {cmd_file.read_text(errors='ignore').strip()}"
            )

    if not found_any:
        print("- 기본 경로에서 FC ONLINE 폴더를 찾지 못했습니다.")


def main():
    print("=" * 60)
    print("피파(FC 온라인) 튕김 및 보안 충돌 정밀 진단기")
    print(f"실행 시각: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    check_windows_activation()
    check_conflict_processes()
    check_event_viewer_crashes()
    check_fifa_logs_and_modified_files()

    print("\n" + "=" * 60)
    print("[결과 판독 가이드]")
    print(
        "- 오류 모듈에 'nvlddmkm.sys' / 'd3d11.dll' -> 그래픽 드라이버 또는 프레임/옵션 문제"
    )
    print(
        "- 오류 모듈에 'BlackCipher' / 'NGS' -> 보안 모듈 충돌 (뱅가드, 리바튜너, KMS 크랙 등)"
    )
    print(
        "- 예외 코드 '0xc0000005' -> 메모리 접근 위반 (램 오버클럭 XMP 또는 변조된 ini 파일)"
    )
    print("- 크래시 로그가 아예 없음 -> 네트워크 패킷 유실 또는 VPN/방화벽 차단")
    print("=" * 60)
    input("\n진단 완료! 창을 닫으려면 엔터(Enter) 키를 누르세요...")


if __name__ == "__main__":
    main()
