# 네이버 블로그 클로드코드 자동 발행 파이프라인

대기 중인 블로그 글을 `queue/`에서 읽어 로컬 브라우저로 네이버 블로그에 발행하는 파이프라인입니다.

## 폴더 구조
- `queue/`: 발행 대기 중인 글 목록
- `published/`: 발행 완료된 글 목록
- `CLAUDE.md`: 발행 지침서

## 실행 방법 (로컬 PC 터미널에서)

```bash
git pull
claude "naver-blog/CLAUDE.md 지침대로 queue에 있는 글 확인 후 발행해줘"
```
