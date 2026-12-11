"""Streamlit user interface for NoteLens."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from notelens import AnalysisConfig, analyze_image, decode_image

st.set_page_config(page_title="NoteLens | 필기 사진 품질 검사", page_icon="📷", layout="wide")
st.title("📷 NoteLens")
st.caption("강의 필기 사진의 선명도·밝기·대비·해상도를 한 번에 점검합니다.")
st.info("NoteLens는 OpenCV 기반의 이미지 처리 도구입니다. 점수는 참고용 지표이며 글자 인식률이나 실제 가독성을 보장하지 않습니다.")

with st.sidebar:
    st.header("검사 기준")
    min_sharpness = st.slider("최소 선명도", 10, 500, 80, 5)
    min_brightness = st.slider("최소 밝기", 0, 150, 75, 5)
    max_brightness = st.slider("최대 밝기", 150, 255, 220, 5)
    min_contrast = st.slider("최소 대비", 5, 100, 30, 5)
    min_width = st.slider("최소 너비(px)", 300, 2500, 1000, 100)
    min_height = st.slider("최소 높이(px)", 300, 2000, 700, 100)
    st.caption("수업 자료·필기 환경에 따라 기준을 조정하세요.")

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
)

if uploads:
    records = []
    decoded = {}
    errors = []
    for uploaded in uploads:
        try:
            image = decode_image(uploaded.getvalue(), uploaded.name)
            result = analyze_image(image, uploaded.name, config)
            records.append(result.to_dict())
            decoded[uploaded.name] = image
        except ValueError as exc:
            errors.append(f"{uploaded.name}: {exc}")

    for error in errors:
        st.error(error)

    if records:
        table = pd.DataFrame(records)
        st.subheader("검사 결과")
        col1, col2, col3 = st.columns(3)
        col1.metric("검사한 사진", f"{len(records)}장")
        good_count = sum(1 for row in records if row["status"] == "양호")
        col2.metric("양호", f"{good_count}장")
        col3.metric("확인 필요", f"{len(records) - good_count}장")

        display_columns = ["filename", "status", "score", "width", "height", "brightness", "contrast", "sharpness", "issues"]
        display_names = {
            "filename": "파일명", "status": "판정", "score": "종합 점수", "width": "너비(px)",
            "height": "높이(px)", "brightness": "밝기", "contrast": "대비", "sharpness": "선명도", "issues": "확인 항목",
        }
        st.dataframe(table[display_columns].rename(columns=display_names), use_container_width=True, hide_index=True)

        csv_bytes = table.to_csv(index=False).encode("utf-8-sig")
        st.download_button("결과 CSV 다운로드", csv_bytes, "notelens_report.csv", "text/csv")

        st.subheader("사진별 상세 결과")
        selected = st.selectbox("사진 선택", list(decoded.keys()))
        left, right = st.columns([1, 1])
        with left:
            st.image(decoded[selected][:, :, ::-1], caption=selected, use_container_width=True)
        with right:
            row = next(item for item in records if item["filename"] == selected)
            st.metric("종합 점수", f"{row['score']}/100", row["status"])
            st.write(f"**확인 항목:** {row['issues']}")
            st.write("**촬영 개선 제안**")
            if row["recommendations"] == "현재 기준에서 뚜렷한 개선 항목이 없습니다.":
                st.success(row["recommendations"])
            else:
                for tip in row["recommendations"].split(" / "):
                    st.write(f"- {tip}")
else:
    st.markdown("### 사용 방법\n1. 왼쪽에서 검사 기준을 설정합니다.\n2. 필기 사진을 한 장 이상 업로드합니다.\n3. 사진별 품질 지표와 개선 제안을 확인하고 CSV로 저장합니다.")
    st.caption("지원 형식: JPG, JPEG, PNG")
