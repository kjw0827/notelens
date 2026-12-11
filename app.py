"""Streamlit user interface for NoteLens."""

from __future__ import annotations

from collections import Counter

import pandas as pd
import streamlit as st

from notelens import AnalysisConfig, analyze_image, decode_image

st.set_page_config(page_title="NoteLens | 필기 사진 품질 검사", page_icon="📷", layout="wide")
st.title("📷 NoteLens")
st.caption("강의 필기 사진의 선명도·밝기·대비·해상도를 한 번에 점검합니다.")
st.info(
    "NoteLens는 OpenCV 기반의 이미지 처리 도구입니다. 점수는 참고용 지표이며 "
    "글자 인식이나 실제 가독성을 보장하지 않습니다."
)

with st.sidebar:
    st.header("검사 기준")
    min_sharpness = st.slider("최소 선명도", 10, 500, 80, 5)
    min_brightness = st.slider("최소 밝기", 0, 150, 75, 5)
    max_brightness = st.slider("최대 밝기", 150, 255, 220, 5)
    min_contrast = st.slider("최소 대비", 5, 100, 30, 5)
    min_width = st.slider("최소 너비(px)", 300, 2500, 1000, 100)
    min_height = st.slider("최소 높이(px)", 300, 2000, 700, 100)
    st.caption("수업 자료와 촬영 환경에 맞춰 기준을 조정하세요.")

config = AnalysisConfig(
    min_sharpness=float(min_sharpness),
    min_brightness=float(min_brightness),
    max_brightness=float(max_brightness),
    min_contrast=float(min_contrast),
    min_width=int(min_width),
    min_height=int(min_height),
)

uploads = st.file_uploader(
    "필기 사진 업로드 (JPG / JPEG / PNG, 여러 장 가능)",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True,
    help="여러 장을 한 번에 올리면 파일별 점수와 지표를 비교할 수 있습니다.",
)

if not uploads:
    st.markdown(
        "### 사용 방법\n"
        "1. 왼쪽에서 검사 기준을 설정합니다.\n"
        "2. 필기 사진을 한 장 이상 업로드합니다.\n"
        "3. 사진별 점수와 지표를 비교하고 촬영 개선 제안을 확인합니다.\n"
        "4. 필요한 경우 결과를 CSV로 저장합니다."
    )
    st.caption("지원 형식: JPG, JPEG, PNG")
else:
    entries: list[dict] = []
    errors: list[str] = []
    name_counts = Counter(upload.name for upload in uploads)
    seen_names: Counter[str] = Counter()

    for upload_index, uploaded in enumerate(uploads, start=1):
        try:
            image = decode_image(uploaded.getvalue(), uploaded.name)
            analysis = analyze_image(image, uploaded.name, config)
            seen_names[uploaded.name] += 1
            display_name = uploaded.name
            if name_counts[uploaded.name] > 1:
                display_name = f"{uploaded.name} ({seen_names[uploaded.name]})"
            entries.append(
                {
                    "display_name": display_name,
                    "result": analysis.to_dict(),
                    "image": image,
                    "upload_index": upload_index,
                }
            )
        except ValueError as exc:
            errors.append(f"{uploaded.name}: {exc}")

    for error in errors:
        st.error(error)

    if entries:
        records = []
        for entry in entries:
            row = dict(entry["result"])
            row["display_name"] = entry["display_name"]
            records.append(row)
        table = pd.DataFrame(records)

        st.subheader("검사 결과 요약")
        col1, col2, col3, col4 = st.columns(4)
        good_count = int((table["status"] == "양호").sum())
        review_count = len(table) - good_count
        average_score = float(table["score"].mean())
        col1.metric("검사한 사진", f"{len(table)}장")
        col2.metric("양호", f"{good_count}장")
        col3.metric("확인 필요", f"{review_count}장")
        col4.metric("평균 점수", f"{average_score:.1f}/100")

        st.subheader("사진별 종합 점수 비교")
        score_chart = table.set_index("display_name")[["score"]].rename(columns={"score": "종합 점수"})
        st.bar_chart(score_chart)

        display_columns = [
            "filename", "status", "score", "width", "height", "brightness", "contrast",
            "sharpness", "sharpness_score", "brightness_score", "contrast_score",
            "resolution_score", "issues",
        ]
        display_names = {
            "filename": "파일명", "status": "판정", "score": "종합 점수",
            "width": "너비(px)", "height": "높이(px)", "brightness": "밝기",
            "contrast": "대비", "sharpness": "선명도", "sharpness_score": "선명도 점수",
            "brightness_score": "밝기 점수", "contrast_score": "대비 점수",
            "resolution_score": "해상도 점수", "issues": "확인 항목",
        }
        st.dataframe(
            table[display_columns].rename(columns=display_names),
            use_container_width=True,
            hide_index=True,
        )

        csv_bytes = table.drop(columns=["display_name"]).to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "결과 CSV 다운로드",
            csv_bytes,
            file_name="notelens_report.csv",
            mime="text/csv",
            help="측정값, 항목별 점수, 판정 및 개선 제안을 CSV로 저장합니다.",
        )

        comparison_tab, detail_tab, guide_tab = st.tabs(
            ["📊 지표 비교", "🖼️ 사진별 상세 분석", "ℹ️ 분석 기준"]
        )

        with comparison_tab:
            st.markdown("#### 항목별 점수 비교")
            component_columns = [
                "sharpness_score", "brightness_score", "contrast_score", "resolution_score"
            ]
            component_names = {
                "sharpness_score": "선명도", "brightness_score": "밝기",
                "contrast_score": "대비", "resolution_score": "해상도",
            }
            component_chart = table.set_index("display_name")[component_columns].rename(
                columns=component_names
            )
            st.bar_chart(component_chart)  # Streamlit 1.41.1 does not support y_min/y_max.
            st.caption("항목별 점수는 각 측정값을 0~100 범위로 정규화한 참고 지표입니다.")

            st.markdown("#### 실제 측정값 비교")
            raw_columns = ["brightness", "contrast", "sharpness"]
            raw_names = {"brightness": "밝기", "contrast": "대비", "sharpness": "선명도"}
            raw_chart = table.set_index("display_name")[raw_columns].rename(columns=raw_names)
            st.bar_chart(raw_chart)

        with detail_tab:
            options = [entry["display_name"] for entry in entries]
            selected_name = st.selectbox("상세 결과를 볼 사진 선택", options)
            selected_entry = next(entry for entry in entries if entry["display_name"] == selected_name)
            row = selected_entry["result"]

            left, right = st.columns([1.1, 1])
            with left:
                st.image(
                    selected_entry["image"][:, :, ::-1],
                    caption=selected_name,
                    use_container_width=True,
                )
            with right:
                st.metric("종합 점수", f"{row['score']}/100", row["status"])
                st.write(f"**확인 항목:** {row['issues']}")
                st.markdown("#### 항목별 점수")
                for label, field in [
                    ("선명도", "sharpness_score"),
                    ("밝기", "brightness_score"),
                    ("대비", "contrast_score"),
                    ("해상도", "resolution_score"),
                ]:
                    value = float(row[field])
                    st.write(f"{label}: **{value:.1f}/100**")
                    st.progress(int(round(value)))

                st.markdown("#### 촬영 개선 제안")
                if row["recommendations"] == "현재 기준에서 뚜렷한 개선 항목이 없습니다.":
                    st.success(row["recommendations"])
                else:
                    for tip in row["recommendations"].split(" / "):
                        st.write(f"- {tip}")

            metric1, metric2, metric3, metric4 = st.columns(4)
            metric1.metric("너비", f"{row['width']:,}px")
            metric2.metric("높이", f"{row['height']:,}px")
            metric3.metric("평균 밝기", row["brightness"])
            metric4.metric("대비", row["contrast"])

        with guide_tab:
            st.markdown(
                """
                | 지표 | 계산 방법 | 해석 |
                |---|---|---|
                | 선명도 | Grayscale 이미지의 Laplacian 분산 | 값이 낮으면 초점이 흐릴 가능성이 있습니다. |
                | 밝기 | Grayscale 픽셀 평균 | 너무 낮으면 어둡고, 너무 높으면 반사가 있을 수 있습니다. |
                | 대비 | Grayscale 픽셀 표준편차 | 값이 낮으면 글씨와 종이의 명암 차이가 작을 수 있습니다. |
                | 해상도 | 이미지의 가로·세로 픽셀 수 | 설정한 최소 너비·높이 기준을 각각 확인합니다. |
                """
            )
            st.info(
                "종합 점수 가중치: 선명도 45%, 밝기 20%, 대비 20%, 해상도 15%. "
                "판정은 설정한 기준을 하나라도 충족하지 못하면 '확인 필요'로 표시합니다."
            )
            st.warning(
                "이 도구는 OCR이나 딥러닝 기반 가독성 평가기가 아닙니다. "
                "점수와 판정은 촬영 품질을 점검하기 위한 참고 지표입니다."
            )
