# 테스트 가이드

프로젝트 루트에서 Python 3.12 가상환경을 활성화한 뒤 실행합니다.

```powershell
python -m pytest -q
```

테스트 범위:

- 이미지 바이트 디코딩 및 빈/잘못된 입력 거부
- BGR, Grayscale, BGRA 이미지 분석
- 밝기, 대비, 해상도 임계값 판정
- 점수 범위 및 결과 직렬화
- CLI JSON/CSV 저장
- Streamlit `st.bar_chart` 호출의 호환성 회귀 검사

최종 패키지 검사 결과: **19 passed**. CLI JSON/CSV 저장 스모크 테스트도 통과했습니다.
