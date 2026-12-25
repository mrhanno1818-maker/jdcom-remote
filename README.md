# JDCOM 원격 — 컴퓨터고치는곳 맞춤 RustDesk 클라이언트

컴퓨터고치는곳(제이디컴 / JDCom, https://jdcom.it.kr)이 원격 지원에 쓰는
Windows 64비트 RustDesk 1.5.5 기반 맞춤 클라이언트입니다.

- 표시 이름: `JDCOM 원격` (내부 식별자 `JDCOM-Remote`, ORG `JDCOM`)
- ID 서버: `jdcom.synology.me` (공개 키 하드코딩)
- 숫자 일회용 비밀번호 기본 켜짐
- 로고/아이콘: 컴퓨터고치는곳 로고 안 C (`결합_프레임JD_C_꽉참.png`)

RustDesk는 AGPL-3.0 오픈소스 소프트웨어이며, 이 저장소는 빌드 설정·브랜딩
자산·워크플로만 담습니다. 빌드는 GitHub Actions의
`.github/workflows/build-jdcom.yml`이 원본 `rustdesk/rustdesk` 1.5.5 태그를
받아 브랜딩을 적용한 뒤 Windows x64 포터블 실행 파일을 만듭니다.

## 빌드

Actions 탭 → `Build JDCOM 원격 (RustDesk 1.5.5, Windows x64)` → Run workflow
(또는 `gh workflow run build-jdcom.yml`). 결과 아티팩트:
`JDCOM-Remote-Windows-x64` (안에 `JDCOM-Remote-1.5.5-x64.exe`, `SHA256SUMS.txt`).
