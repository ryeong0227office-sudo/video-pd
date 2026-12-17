# 영상 제작 PD · 한라산의 사계

Codex에서 사용할 수 있는 Windows용 영상 제작 직원입니다. [완성 영상 보기](https://ryeong0227office-sudo.github.io/hallasan-seasons/)

## 직원은 어떻게 만들었나요?

처음에는 풍경 사진을 확대하고 축소했습니다. 같은 움직임이 반복되어 서울 여행 영상의 제작 가이드를 참고해 계절마다 가까운 장면과 탁 트인 장면을 짝지었습니다. 백록담 5초는 Firefly로 생성하고, 나머지는 AI 이미지에 꽃잎과 눈 등 계절 효과를 더했습니다. Python과 FFmpeg로 자막·음악·전환을 편집했습니다.

휴대폰에서 작은 자막은 키웠고, 두 컷에서 빠진 문구를 발견한 뒤 여덟 컷의 자막을 검사하도록 코드를 수정했습니다. 동료 AI에게도 장면을 검토하게 했습니다. 업무에 맞춰 교육과 우천 안내용 15초 세로 영상 도구도 넣었습니다.

- [작업 규칙](AGENTS.md)에서 검수 기준과 승인 범위를 확인하세요.
- [실행 스킬](.agents/skills/video-pd/SKILL.md)에서 프로그램과 설정 예시를 확인하세요.

- [자막 글꼴 스킬](.agents/skills/video-typography/SKILL.md)로 한 장면에서 글꼴을 비교할 수 있습니다.

## 내려받기

이 저장소 상단 **Code → Download ZIP**을 선택하세요. 실습용 이미지가 포함되어 있으며 완성 영상의 백록담 AI 클립은 포함하지 않습니다.
## 1. Windows에서 폴더 열기
새 빈 폴더에 ZIP을 모두 풉니다. AGENTS.md와 README.md, .agents, sample이 함께 있는 폴더를 Codex에서 엽니다. 폴더가 한 겹 더 있으면 안쪽을 선택하세요. 이 폴더에서 새 대화를 시작하면 됩니다. 다른 프로젝트에 설치 파일을 복사할 필요가 없습니다.

## 2. 첫 요청
> $video-pd 한라산 실습 이미지 두 장으로 40초 영상과 로컬 검토 페이지를 만들어 줘. 먼저 준비 상태를 확인하고 설치나 공개는 하지 마.

스킬이 안 보이면 “이 폴더의 AGENTS.md와 .agents/skills/video-pd/SKILL.md를 읽고 한라산 실습을 진행해 줘”라고 입력하세요.

## 3. 준비물
Windows용 Python 3.11 또는 3.12, NumPy, Pillow, 맑은 고딕 굵게, FFmpeg와 FFprobe가 필요합니다. 프로그램과 글꼴은 포함되지 않습니다. FFmpeg는 drawtext, libx264, AAC를 지원해야 합니다. 폴더에서 PowerShell을 열어 아래 명령을 한 줄씩 실행하면 확인할 수 있습니다.

~~~powershell
python --version
python -c "import numpy, PIL"
ffmpeg -version
ffprobe -version
ffmpeg -filters | Select-String drawtext
ffmpeg -encoders | Select-String 'libx264|aac'
Test-Path "$env:WINDIR/Fonts/malgunbd.ttf"
~~~

python이 인식되지 않으면 Python 설치 시 PATH 추가를 선택하세요. FFmpeg와 FFprobe가 들어 있는 bin 폴더도 사용자 Path에 추가하고 Codex를 다시 여세요. 파이썬 패키지만 부족하면 인터넷 연결 후 직접 python -m pip install numpy Pillow 를 실행할 수 있습니다. 맑은 고딕이 없다면 Windows 한국어 글꼴을 확인하세요.

## 4. 직접 실행하려면
Codex가 이미 만들었다면 이 과정은 생략하세요. 처음 연 폴더의 PowerShell에서 실행합니다. preview가 있다면 첫 두 줄의 이름을 모두 새 이름으로 바꾸세요. 각 명령이 성공한 뒤 다음 줄로 넘어갑니다.

~~~powershell
New-Item -ItemType Directory preview
Set-Location preview
python ../.agents/skills/video-pd/travel_eight.py ../sample/spring.jpg ../sample/autumn.jpg
python -c "from PIL import Image; im=Image.open('../sample/spring.jpg'); im.crop((0,0,im.width//2,im.height//2)).convert('RGB').save('cover.jpg',quality=94)"
python ../.agents/skills/video-pd/seasons_page.py travel-eight.mp4 cover.jpg page --hallasan
~~~

preview 폴더의 travel-eight.mp4를 재생하거나 page 안의 index.html을 브라우저에서 여세요. 두 보드의 정지 이미지 8컷에 계절 효과와 음악을 더한 실습본입니다. 백록담도 정지 이미지입니다. 이 과정에서는 웹에 게시되지 않으며 다른 사람에게 로컬 주소를 보내도 열리지 않습니다.

## 내 업무에 맞추기
AGENTS.md에서 대상, 검수 항목과 승인 조건을 조정하세요. .agents/skills/video-pd/SKILL.md에서 실행 예시와 도구를 확인하세요. 기존 프로젝트에 같은 이름의 파일이 있다면 덮어쓰지 말고 실습 폴더를 따로 엽니다. 실습 후 폴더를 닫으면 다른 프로젝트에 이 프로젝트의 규칙은 적용되지 않습니다. 별도 설치한 Python과 FFmpeg는 그대로 남습니다.

## 실습과 완성 영상의 차이
이 키트는 Windows 로컬 편집용입니다. Codex 계정이나 사용량, 외부 AI 생성 서비스의 이용 권한은 포함하지 않습니다. 영상의 네 번째 장면에 직접 확보한 클립을 넣으려면 SKILL.md의 clips 예시를 참고하세요. 실습용 AI 이미지는 실제 지형 정보를 대신하지 않습니다.



## 자막 글꼴 비교와 교체

새 ZIP을 별도 폴더에 모두 풀면 영상 PD와 글꼴 스킬이 함께 들어 있습니다. 기존 작업은 보존하세요. 글꼴 파일은 제공하지 않습니다. 본인이 사용할 권한이 있는 글꼴로 시험하세요.

> $video-typography 한라산 실습의 두 번째 컷에서 ‘철쭉이 물들인 봄’을 이 PC에 있는 한글 글꼴 3종으로 비교해 줘. 글자 위치와 문구는 그대로 두고 비교 이미지만 보여 줘.

자막이 없는 1280×720 화면 한 장에서 최대 6개를 비교합니다. 받침과 잘림을 직접 확인하세요. 비교만으로 기존 영상이 바뀌지 않습니다.

> $video-pd 방금 비교한 2번 글꼴을 두 번째 컷에만 적용해 새 실습 시안을 만들어 줘. 나머지 컷과 음악은 그대로 유지해 줘.

직접 실행할 경우 travel_eight.py의 세 번째 인자로 JSON 설정 파일을 추가합니다. 예를 들어 아래 설정은 **2번 컷**만 변경합니다. 실행 폴더에 실제로 존재하는 글꼴 파일명으로 바꾸세요. 기존 설정이 있다면 fonts 항목만 추가하세요.

~~~json
{"fonts":{"2":"./example.ttf"}}
~~~

이 기능은 사계절 8컷 편집기용입니다. 기본 제목과 장소명, AI 표시를 유지하려면 첫 컷을 지정하지 마세요. 글꼴에 따라 같은 크기에서도 글자 폭이 달라집니다.

## 5. 인스타그램과 직업 소개 영상 실습

> $video-pd 한라산 실습 영상의 가로 구도를 유지한 채 위아래를 흐리게 채워 인스타용 릴스와 캡션 초안을 보여 줘. 외부에 올리지 마.

효과음 혼합 전 PowerShell에서 `ffmpeg -hide_banner -h filter=alimiter | Select-String latency`를 실행하세요. latency가 표시되지 않으면 효과음 혼합을 생략하고 일반 변환만 사용하세요. 입력은 영상 길이 정보가 있는 일반 가로형 MP4를 사용하세요.

4단계의 preview 폴더에서 아래 첫 명령을 실행합니다. 두 번째는 본인이 준비한 동기화된 효과음 파일 synced.wav가 있을 때만 실행합니다. 같은 이름이 있으면 다른 출력 이름을 쓰세요.

~~~powershell
python ../.agents/skills/video-pd/reel_mix.py travel-eight.mp4 reel.mp4
python ../.agents/skills/video-pd/reel_mix.py travel-eight.mp4 reel-fx.mp4 --foley synced.wav --gain 0.42
~~~

가로 영상을 1080×1920 화면 가운데 놓고 위아래에 흐린 배경을 만듭니다. 원본에 효과음이 있으면 첫 명령만 사용하세요. 효과음 파일은 포함하지 않습니다. FFmpeg의 gblur, overlay, amix, alimiter 필터가 필요합니다.

> $video-pd 가상의 연구자가 일하는 60초 직업 소개 다큐를 기획해 줘. 무료 생성 방법과 대안을 비교하고, 손동작 한 컷부터 시험해 줘. 마지막에 캡션과 개선 후보를 제안해 줘.

영상 기획·무료 도구 조사·대체 방법 검토·직원별 시안 비교·캡션·회고는 Codex에서 진행합니다. 다른 직원이나 외부 영상 모델, 무료 크레딧은 제공하지 않습니다. reel_mix.py는 완성된 가로 영상을 변환하는 도구입니다. 직업 영상의 장면과 움직임은 별도로 준비합니다.

기존 사용자는 최신 ZIP을 새 폴더에 풀고 그 폴더를 Codex에서 열어 주세요. 개인 규칙과 원본은 기존 폴더에 보존하세요. 판단·승인 기준은 [AGENTS.md](AGENTS.md), 도구 실행 순서는 [영상 제작 PD 스킬](.agents/skills/video-pd/SKILL.md)에 있습니다.
