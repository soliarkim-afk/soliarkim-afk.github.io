# Claude Code 네이버 블로그 발행 지침 (CLAUDE.md)

로컬 PC에서 실행되는 Claude Code가 `naver-blog/queue/`의 대기 글을 확인하고 네이버 블로그에 발행하기 위한 지침입니다.

## 작업 흐름
1. `naver-blog/queue/` 폴더에서 대기 중인 `.json` 파일을 읽고 사용자에게 제목·본문·태그를 먼저 보여줍니다.
2. 사용자가 발행을 승인하면, 로컬 브라우저로 네이버 블로그 글쓰기 창을 열어 제목, 본문, 태그를 입력해 발행합니다.
3. 발행이 끝나면 완료된 `.json` 파일을 `naver-blog/published/`로 이동합니다.
