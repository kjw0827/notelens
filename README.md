# NoteLens 📷

**강의 필기 사진 품질 검사기 — OpenCV 기반 이미지 분석 오픈소스 프로젝트**

NoteLens는 강의 필기나 학습 자료를 촬영한 사진을 업로드하면 선명도, 밝기, 대비, 해상도를 자동으로 측정하고 다시 촬영할 때 참고할 개선 제안을 제공하는 프로그램입니다. 여러 장의 사진을 한 번에 검사하고 결과를 CSV 파일로 저장할 수 있습니다.

> 이 프로그램은 OpenCV의 이미지 처리 지표를 이용합니다. OCR이나 딥러닝으로 글자를 읽는 프로그램은 아니며, 종합 점수는 실제 가독성을 보장하는 확률값이 아닌 참고용 지표입니다.

## 팀 구성

- 김준우 (팀장, GitHub: [@kjw0827](https://github.com/kjw0827))
- 김진성
- 기주원
- 김호준

GitHub 저장소: https://github.com/kjw0827/notelens

## 주요 기능

- JPG/JPEG/PNG 사진 한 장 또는 여러 장 일괄 분석
- Laplacian 분산을 이용한 선명도(흐림 정도) 측정
- grayscale 평균을 이용한 밝기 측정
- grayscale 표준편차를 이용한 대비 측정
- 이미지의 가로·세로 픽셀 수를 이용한 해상도 확인
- 측정 결과와 촬영 개선 제안 표시
- 분석 결과 CSV 다운로드
- 사용자가 기준값을 직접 조정할 수 있는 웹 인터페이스
- 같은 분석 기능을 사용할 수 있는 명령줄(CLI) 제공

## 프로젝트 구조

```text
NoteLens/
├── app.py                  # Streamlit 웹 앱
├── notelens/
│   ├── __init__.py
│   ├── analyzer.py         # 이미지 지표 측정 및 판정 로직
│   └── cli.py              # 명령줄 실행 기능
├── tests/
│   └── test_analyzer.py    # 핵심 기능 자동 테스트
├── examples/
│   └── sample_note.png     # 테스트용 예시 이미지
├── docs/
│   └── demo_result.png    # 예시 분석 결과 이미지
├── requirements.txt
├── pyproject.toml
├── LICENSE
└── README.md
```

## 개발 환경 및 사용 패키지

- Python 3.10–3.12
- Streamlit 1.41.1 — 웹 UI
- OpenCV (opencv-python-headless) 4.10.0.84 — 이미지 디코딩 및 이미지 지표 계산
- NumPy 2.1.3 — 픽셀 배열 및 수치 계산
- pandas 2.2.3 — 분석 결과 표 구성 및 CSV 출력
- pytest 8.3.4 — 자동 테스트

## 설치 방법

### Windows PowerShell

```powershell
# 1. 프로젝트 폴더로 이동
cd NoteLens

# 2. 가상환경 생성 및 활성화
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. 패키지 설치
python -m pip install --upgrade pip
pip install -r requirements.txt
```

PowerShell 실행 정책으로 가상환경 활성화가 차단되면 다음 명령을 현재 터미널에서 실행한 뒤 다시 활성화할 수 있습니다.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 실행 방법

### 웹 앱 실행

```powershell
streamlit run app.py
```

실행 후 터미널에 표시되는 로컬 주소(보통 `http://localhost:8501`)를 웹 브라우저에서 엽니다. 검사할 필기 사진을 업로드하고, 왼쪽 메뉴에서 기준을 조정한 다음 결과를 확인합니다.

### 명령줄 실행

```powershell
python -m notelens.cli examples/sample_note.png
```

JSON 및 CSV 파일로 결과를 저장하려면 다음과 같이 실행합니다.

```powershell
python -m notelens.cli examples/sample_note.png --json result.json --csv result.csv
```

## 분석 원리

| 항목 | 계산 방법 | 의미 |
|---|---|---|
| 선명도 | Grayscale 이미지의 Laplacian 분산 | 값이 작을수록 흐릿할 가능성이 큼 |
| 밝기 | Grayscale 픽셀 평균 | 너무 낮으면 어둡고, 너무 높으면 빛 반사가 있을 수 있음 |
| 대비 | Grayscale 픽셀 표준편차 | 값이 작으면 글씨와 배경의 명암 차이가 작을 수 있음 |
| 해상도 | 이미지의 가로·세로 픽셀 수 | 기준보다 작으면 확대 시 글씨가 뭉개질 수 있음 |

종합 점수는 선명도 45%, 밝기 20%, 대비 20%, 해상도 15%의 가중 합으로 계산합니다. 기본 기준값은 프로젝트의 `AnalysisConfig`에서 확인하거나 Streamlit 왼쪽 메뉴에서 변경할 수 있습니다.

## 테스트

```powershell
pytest -q
```

## 데모

아래 이미지는 프로젝트에 포함된 예시 입력 이미지를 대상으로 한 분석 결과 예시입니다.

![NoteLens demo result](docs/demo_result.png)

실제 사용 환경에서는 `streamlit run app.py`로 실행한 화면에서 사진을 업로드해 결과를 확인할 수 있습니다.

## 제한 사항

- 사진에 글씨가 실제로 적혀 있는지, 글자를 정확히 읽을 수 있는지는 판별하지 않습니다.
- 손글씨 종류, 종이 질감, 그림자, 촬영 각도 등에 따라 지표가 달라질 수 있습니다.
- 선명도 임계값은 이미지 크기나 촬영 환경의 영향을 받으므로 사용 환경에 맞게 조정해야 합니다.
- 로컬 PC에서 직접 실행하면 이미지는 해당 PC의 Streamlit 프로세스에서 처리됩니다. 원격 서버에 배포한 경우에는 업로드 이미지가 해당 서버로 전송될 수 있으므로 배포 환경의 개인정보 처리 방침을 확인해야 합니다.

## 참고 자료

- OpenCV 공식 문서: https://docs.opencv.org/4.x/
- OpenCV `Laplacian` 함수: https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html
- Streamlit 공식 문서: https://docs.streamlit.io/
- NumPy 공식 문서: https://numpy.org/doc/
- pandas 공식 문서: https://pandas.pydata.org/docs/

## 라이선스

MIT License. 자세한 내용은 [LICENSE](LICENSE)를 참고하세요.
