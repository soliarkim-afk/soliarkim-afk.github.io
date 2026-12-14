# Claude Code 네이버 블로그 자동 발행 지침 (CLAUDE.md)

이 문서는 사용자의 로컬 PC에서 실행되는 Claude Code가 대식이(Pickle AI)가 준비한 블로그 글을 네이버 블로그에 자동 발행하기 위한 지침입니다.

---

## 작업 흐름

1. **대기열 확인**: `naver-blog/queue/` 폴더에서 가장 오래된 대기 글(`.json` 파일)을 1개 찾습니다.
2. **글 정보 읽기**:
   - `title`: 제목
   - `category`: 카테고리 (있을 경우)
   - `tags`: 태그 목록
   - `content`: 본문 문단 배열 (각 문단 또는 소제목)
3. **로컬 브라우저 조작**:
   - Claude Code의 브라우저 기능(또는 로컬 Playwright/Puppeteer)을 사용하여 네이버 블로그 스마트에디터 ONE으로 이동합니다.
   - 글쓰기 URL: `https://blog.naver.com/48805/postwrite` (또는 네이버 블로그 홈 `https://blog.naver.com/48805`에서 '글쓰기' 클릭)
   - 이미 사용자의 로컬 브라우저에 네이버 세션이 로그인되어 있으므로 추가 인증 없이 에디터가 열립니다.
   - 팝업/임시저장 알림이 뜨면 닫기/취소를 누릅니다.
   - 제목 입력창에 `title` 입력
   - 본문 영역에 `content` 내용 순서대로 입력 (제목은 H2/소제목 스타일, 본문은 기본 본문 스타일 적용)
   - 우측 상단 **[발행]** 버튼 클릭
   - 태그 입력창에 `tags` 순서대로 입력
   - 최종 **[발행]** 확인 버튼 클릭
   - 발행 완료 후 생성된 글의 실제 URL(예: `https://blog.naver.com/48805/1234567890`) 확인
4. **상태 업데이트 & Git 푸시**:
   - 완료된 `.json` 파일을 `naver-blog/published/` 폴더로 이동합니다.
   - 파일 내부에 `"publishedUrl": "...", "publishedAt": "..."` 속성을 추가 기록합니다.
   - `git add naver-blog && git commit -m "chore: publish naver blog post [title]" && git push` 를 실행하여 상태를 원격 저장소에 반영합니다.
