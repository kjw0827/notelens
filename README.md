# NoteLens 📷

**강의 필기 사진 품질 검사기 — OpenCV 기반 이미지 분석 오픈소스 프로젝트**

NoteLens v1.1.2는 강의 필기나 학습 자료를 촬영한 사진을 업로드하면 선명도, 밝기, 대비, 해상도를 측정하고, 설정한 기준에 따라 촬영 개선 제안을 제공하는 Python 프로그램입니다. 여러 장을 한 번에 검사하고 결과를 CSV 파일로 저장할 수 있습니다.

> 이 프로그램은 OCR이나 딥러닝으로 글자를 읽지 않습니다. OpenCV 이미지 처리 지표를 이용하는 참고 도구이며, 실제 글자 인식률이나 가독성을 보장하지 않습니다.

## 팀 구성

- 김준우 — 팀장, GitHub: [@kjw0827](https://github.com/kjw0827)
- 김진성 — GitHub: `read382`
- 기주원 — GitHub: `jaykey065`
- 김호준 — GitHub: `hatty00`

저장소: <https://github.com/kjw0827/notelens>

## 주요 기능

- JPG/JPEG/PNG 사진 1장 또는 여러 장 일괄 분석
- Laplacian 분산 기반 선명도 측정
- Grayscale 평균 기반 밝기 측정
- Grayscale 표준편차 기반 대비 측정
- 가로·세로 픽셀 수 기반 해상도 확인
- 사용자가 검사 임계값을 조절하는 Streamlit 웹 UI
- 사진별 종합 점수 및 항목별 점수 비교 차트
- 사진별 상세 결과와 촬영 개선 제안
- 분석 결과 CSV 다운로드
- JSON/CSV 저장을 지원하는 명령줄(CLI)

## 프로젝트 구조

```text
NoteLens/
├── app.py
├── notelens/
│   ├── __init__.py
│   ├── analyzer.py
│   └── cli.py
├── tests/
│   ├── test_analyzer.py
│   ├── test_app_compatibility.py
│   └── test_cli.py
├── examples/
│   └── sample_note.png
├── docs/
│   ├── demo_result.png
│   └── TESTING.md
├── requirements.txt
├── pyproject.toml
├── CHANGELOG.md
├── CONTRIBUTING.md
├── TEAM_TASKS.txt
├── LICENSE
└── README.md
```

## 개발 환경 및 패키지 버전

- Python 3.10–3.12 (Windows에서는 Python 3.12 권장)
- Streamlit 1.41.1 — 웹 인터페이스
- opencv-python-headless 4.10.0.84 — 이미지 디코딩 및 처리
- NumPy 2.1.3 — 픽셀 배열 및 수치 계산
- pandas 2.2.3 — 결과 표 및 CSV 처리
- pytest 8.3.4 — 자동 테스트

## 설치 방법 (Windows PowerShell)

프로젝트 폴더에서 PowerShell을 열고 실행합니다.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

PowerShell 실행 정책 때문에 활성화가 차단되면 현재 터미널에만 적용되는 임시 정책을 설정한 뒤 다시 활성화합니다.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

가상환경이 활성화되면 프롬프트 앞에 `(.venv)`가 표시됩니다.

## 실행 방법

### 웹 앱

```powershell
python -m streamlit run app.py
```

터미널에 표시된 `http://localhost:8501` 주소를 브라우저에서 엽니다. 필기 사진을 업로드하고 왼쪽 검사 기준을 조절해 결과를 확인합니다.

### 명령줄(CLI)

```powershell
python -m notelens.cli examples/sample_note.png
```

JSON과 CSV 파일을 함께 저장하려면 다음과 같이 실행합니다.

```powershell
python -m notelens.cli examples/sample_note.png --json result.json --csv result.csv
```

## 분석 원리

| 항목 | 계산 방법 | 해석 |
|---|---|---|
| 선명도 | Grayscale 이미지의 Laplacian 분산 | 값이 낮으면 초점이 흐릴 가능성이 있음 |
| 밝기 | Grayscale 픽셀 평균 | 값이 낮으면 어둡고 높으면 과노출/반사 가능성이 있음 |
| 대비 | Grayscale 픽셀 표준편차 | 값이 낮으면 글씨와 종이의 명암 차이가 작을 수 있음 |
| 해상도 | 이미지의 너비·높이 픽셀 수 | 사용자가 설정한 최소 너비와 높이를 각각 검사 |

항목별 점수는 0~100 범위로 정규화합니다. 종합 점수 가중치는 선명도 45%, 밝기 20%, 대비 20%, 해상도 15%입니다. 하나 이상의 기준을 충족하지 못하면 종합 점수와 별개로 판정은 `확인 필요`가 됩니다.

## 테스트

```powershell
python -m pytest -q
```

테스트는 이미지 입력/디코딩, Grayscale 및 BGRA 입력, 밝기·대비·해상도 판정, Streamlit 차트 API 회귀 조건, CLI JSON/CSV 출력을 확인합니다.

## 데모

예시 입력 이미지를 대상으로 한 분석 결과 예시입니다.

![NoteLens example result](docs/demo_result.png)

포함된 `examples/sample_note.png`를 웹 앱에 업로드하면 예시 결과를 재현할 수 있습니다. 사용자 화면에서 확인된 예시 측정값은 1400×1000px, 밝기 217.5, 대비 35.5, 선명도 534.0, 종합 점수 91.8입니다. 점수는 분석 기준과 구현 버전에 따라 달라질 수 있습니다.

## 제한 사항

- 사진의 실제 글자 내용이나 필기 가독성을 판별하지 않습니다.
- 그림자, 빛 반사, 종이 질감, 촬영 각도, 필기 도구에 따라 측정값이 달라질 수 있습니다.
- 임계값은 촬영 환경에 맞게 조정해야 합니다.
- 로컬 실행에서는 업로드 이미지가 로컬 Streamlit 프로세스에서 처리됩니다. 원격으로 배포할 경우에는 이미지가 해당 서버로 전송될 수 있습니다.

## 참고 자료

- OpenCV 문서: <https://docs.opencv.org/4.x/>
- OpenCV Laplacian: <https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html>
- Streamlit 문서: <https://docs.streamlit.io/>
- NumPy 문서: <https://numpy.org/doc/>
- pandas 문서: <https://pandas.pydata.org/docs/>

## 라이선스

MIT License — [LICENSE](LICENSE) 참고.

## 변경 이력

자세한 내용은 [CHANGELOG.md](CHANGELOG.md)를 참고하세요. 