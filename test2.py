import subprocess

ps_script = (
    "Get-WinEvent -FilterHashtable @{LogName='System'} -ErrorAction SilentlyContinue | "
    "Where-Object {$_.Id -eq 4101 -or $_.ProviderName -match 'Display|nvlddmkm|amdkmdag|amdwddmg|igfx'} | "
    "Select-Object -First 10 TimeCreated, Id, ProviderName, Message | Format-List"
)

res = subprocess.run(
    f'powershell -Command "{ps_script}"',
    capture_output=True,
    text=True,
    shell=True,
    encoding="cp949",
    errors="ignore",
)

print("=" * 60)
print("그래픽 드라이버 타임아웃 복구(TDR) 로그 조회 결과")
print("=" * 60)

if res.stdout.strip():
    print(res.stdout.strip())
else:
    print("[정상] 그래픽 드라이버 타임아웃(ID 4101) 기록이 없습니다.")

input("\n확인 완료. 엔터 키를 누르면 종료합니다...")
