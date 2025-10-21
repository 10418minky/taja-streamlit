import streamlit as st
import random
import time
import pandas as pd

# ==== 페이지 설정 ====
st.set_page_config(page_title="네온 타자 연습 게임", page_icon="⌨️", layout="wide")

# ==== 스타일 (네온 테마) ====
st.markdown("""
    <style>
    body {
        background-color: #0d0d0d;
        color: #00ffcc;
        font-family: 'Consolas', monospace;
    }
    .stButton>button {
        background-color: #111;
        color: #00ffcc;
        border-radius: 10px;
        border: 1px solid #00ffcc;
        padding: 10px 20px;
        font-weight: bold;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #00ffcc;
        color: #111;
        transform: scale(1.05);
    }
    textarea {
        background-color: #111 !important;
        color: #00ffcc !important;
        border-radius: 8px !important;
        border: 1px solid #00ffcc !important;
        font-size: 18px !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("💫 네온 타자 연습 게임")

# ==== 문장 데이터 ====
sentences = {
    "초급": [
        "나는 오늘 밥을 먹었다.",
        "하늘이 맑고 기분이 좋다.",
        "작은 노력이 큰 변화를 만든다.",
        "꾸준함이 힘이다.",
        "꿈은 이루어진다."
    ],
    "중급": [
        "성공은 포기하지 않는 사람의 것이다.",
        "인내는 쓰지만 그 열매는 달다.",
        "실패는 성공의 어머니이다.",
        "노력 없는 성취는 없다.",
        "하루를 헛되이 보내지 말자."
    ],
    "고급": [
        "인공지능 기술의 발전은 사회 전반에 걸쳐 변화를 일으킨다.",
        "자신의 한계를 시험해보는 과정이 성장의 시작이다.",
        "작은 습관이 인생 전체를 바꿀 수 있다.",
        "시간을 지배하는 자가 세상을 지배한다.",
        "세상은 끊임없이 변화하고 우리는 그 변화 속에 존재한다."
    ]
}

# ==== 세션 초기화 ====
if "target_text" not in st.session_state:
    st.session_state.target_text = ""
if "start_time" not in st.session_state:
    st.session_state.start_time = None
if "finished" not in st.session_state:
    st.session_state.finished = False
if "difficulty" not in st.session_state:
    st.session_state.difficulty = "초급"
if "rankings" not in st.session_state:
    st.session_state.rankings = []

# ==== 난이도 선택 ====
st.subheader("⚙️ 난이도 선택")
difficulty = st.radio("난이도를 선택하세요:", ["초급", "중급", "고급"], horizontal=True)
if difficulty != st.session_state.difficulty:
    st.session_state.difficulty = difficulty
    st.session_state.finished = False
    st.session_state.target_text = ""

# ==== 문장 선택 ====
if st.button("🎲 랜덤 문장 생성"):
    st.session_state.target_text = random.choice(sentences[difficulty])
    st.session_state.start_time = None
    st.session_state.finished = False
    st.rerun()

# ==== 게임 진행 ====
if st.session_state.target_text:
    st.markdown("### 📝 아래 문장을 그대로 입력하세요:")
    st.info(st.session_state.target_text)

    user_input = st.text_area("입력창", height=150, placeholder="여기에 따라 입력하세요...")

    # 시작 시간 기록
    if not st.session_state.start_time and user_input.strip() != "":
        st.session_state.start_time = time.time()

    # 실시간 타자수 표시
    if user_input and not st.session_state.finished and st.session_state.start_time:
        elapsed = time.time() - st.session_state.start_time
        chars = len(user_input)
        wpm_live = (chars / 5) / (elapsed / 60)
        st.markdown(f"**실시간 WPM:** `{wpm_live:.1f}` | **입력 글자 수:** `{chars}`")

    # 완료 버튼
    if st.button("✅ 완료"):
        if user_input.strip() == "":
            st.warning("먼저 문장을 입력해주세요!")
        else:
            st.session_state.finished = True
            end_time = time.time()
            total_time = end_time - st.session_state.start_time
            target = st.session_state.target_text
            typed = user_input

            correct_chars = sum(1 for i, c in enumerate(typed) if i < len(target) and c == target[i])
            accuracy = (correct_chars / len(target)) * 100 if len(target) > 0 else 0
            total_chars = len(typed)
            wpm = (total_chars / 5) / (total_time / 60)

            st.success("🎉 결과")
            st.write(f"⏱ **시간:** {total_time:.2f}초")
            st.write(f"⌨️ **입력한 글자:** {total_chars}자")
            st.write(f"🎯 **정확도:** {accuracy:.1f}%")
            st.write(f"🚀 **WPM:** {wpm:.1f}")

            # 랭킹에 추가
            st.session_state.rankings.append({
                "난이도": difficulty,
                "시간": round(total_time, 2),
                "정확도(%)": round(accuracy, 1),
                "WPM": round(wpm, 1)
            })

            if st.button("🔁 다시하기"):
                st.session_state.target_text = ""
                st.session_state.start_time = None
                st.session_state.finished = False
                st.rerun()

# ==== 랭킹 테이블 ====
if st.session_state.rankings:
    st.markdown("### 🏆 이번 세션 랭킹")
    df = pd.DataFrame(st.session_state.rankings)
    df = df.sort_values(by="WPM", ascending=False)
    st.dataframe(df, use_container_width=True)
