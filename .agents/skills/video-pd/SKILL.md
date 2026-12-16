---
name: video-pd
description: 영상 PD, 사계절 관광 영상, 한라산 실습, 세로형 안내 영상이나 로컬 영상 검토 페이지 제작 요청에 사용한다.
---

# 영상 PD

프로젝트 루트 AGENTS.md와 README.md를 읽고 의존성을 확인한다. 이 파일과 같은 폴더의 도구를 사용한다. 실행 예시는 README.md에 있다.

## 사계절 영상
travel_eight.py 첫보드 둘째보드 [설정.json]에 각각 16:9 이미지 4장을 2×2로 배열한 보드를 넣는다. 행 순서대로 봄·여름, 가을·겨울 두 컷씩 배치한다. 기본 한라산 실습은 백록담을 포함해 정지 이미지에 계절 효과와 음악을 더한다. 촬영이나 생성형 동영상으로 소개하지 않는다.

설정 예시 {"place":"제주 한라산","clips":{"4":"crater.mp4"},"effects":true}. 사용권을 확인한 5초 이상 AI 클립을 1~8번에 지정할 수 있다. 처음 5초를 중앙 크롭하고 원음을 교체한다. effects를 false로 두면 계절 효과를 끈다. 다른 지역은 place와 labels(8개 자막)를 함께 바꾸고 보드의 지형과 지명을 확인한다. AI 재현 표시가 고정되어 있으므로 실사 촬영물에는 그대로 사용하지 않는다.

travel-eight.mp4와 travel-eight.json을 함께 유지한다. 1280×720, 30fps, 40초와 음향을 확인하고 8컷 중간과 전환 전후를 점검한다.

## 로컬 페이지
seasons_page.py 영상.mp4 표지.jpg 새폴더 --hallasan 으로 40초 H.264/AAC 영상을 확인한다. 다른 지역은 --hallasan 대신 --copy 문구.json으로 title, place, brand, region, closing을 모두 지정한다. --disclosure로 출처 표시를 맞춘다. 검토용 시안 표시를 유지하고 0·10·20·30초 이동, 음향, 닫기, 모바일 화면을 시험한다. 로컬 경로는 공유 링크가 아니다.

## 세로형 안내
render.py brief.json은 15초 안내용이다. 예시 {"label":"수업 안내","subject":"class","slug":"lesson","dates":{},"scenes":[["수업 준비","일정을 확인해요"],["교육포털","과정을 찾아요"],["신청 확인","내역을 살펴봐요"]]}. subject는 class 또는 rain이다. dates에는 출처별 날짜를 기록하고 충돌 시 확정 문구를 보류한다. 장면의 그림과 안내 내용이 일치하는지 점검한다.

## 글꼴 비교 및 선택 적용
글꼴 비교나 교체 요청은 이 폴더의 형제 폴더인 ../video-typography/SKILL.md를 읽고 진행한다. travel_eight.py의 설정 JSON에 fonts 객체로 변경할 컷 번호와 로컬 글꼴 파일의 실제 파일 경로를 지정한다. 예시 {"fonts":{"2":"./example.ttf"}}. 지정하지 않은 컷, 장소명과 AI 재현 표시는 기존 글꼴이다. 기존 설정의 clips·labels·place·effects와 원본을 유지한다. 비교 시안은 영상에 자동 적용되지 않는다. 상대 경로는 실행 폴더 기준이다. example.ttf는 예시 이름이며 제공하지 않는다.
