
import streamlit as st
from google import genai

# -----------------------------------
# 페이지 기본 설정
# -----------------------------------
st.set_page_config(
    page_title="AI 소감문 작성 도우미",
    page_icon="📝",
    layout="centered"
)

st.title("📝 AI 소감문 작성 도우미")
st.caption("교육 활동을 되돌아보고 나만의 소감문을 완성해 보세요!")

st.divider()

# -----------------------------------
# Gemini API 설정
# -----------------------------------
try:
    client = genai.Client(
        api_key=st.secrets["gemini_api"]
    )
except Exception:
    st.error("Gemini API 설정을 확인해 주세요. Streamlit Secrets에 gemini_api가 등록되어 있어야 합니다.")
    st.stop()

MODEL = "gemini-2.5-flash"

# -----------------------------------
# 단어 데이터 30개
# -----------------------------------
word_categories = {
    "🌱 1. 성장과 발전": [
        "성장", "깨달음", "성찰", "도약",
        "밑거름", "통찰력", "내면화", "자아실현"
    ],

    "💗 2. 감사와 감동": [
        "벅차오르다", "경이롭다", "귀감", "헌신",
        "보람", "감사함", "감명", "울림"
    ],

    "🔥 3. 과정과 태도": [
        "시행착오", "열정", "끈기", "협력",
        "소통", "몰입", "전환점", "도전"
    ],

    "🚀 4. 미래의 다짐": [
        "원동력", "이정표", "밑바탕",
        "발판", "지향점", "정진"
    ]
}

# -----------------------------------
# 사용자 입력
# -----------------------------------
st.subheader("📌 1. 교육 정보 입력")

education = st.text_input(
    "교육명",
    placeholder="예: 고전한식 교육기부 프로그램"
)

col1, col2 = st.columns(2)

with col1:
    min_length = st.number_input(
        "최소 글자 수",
        min_value=50,
        max_value=5000,
        value=300,
        step=50
    )

with col2:
    max_length = st.number_input(
        "최대 글자 수",
        min_value=50,
        max_value=5000,
        value=500,
        step=50
    )

st.divider()

# -----------------------------------
# 단어 선택
# -----------------------------------
st.subheader("💡 2. 소감문에 포함할 단어 선택")

st.write(
    "소감문에 자연스럽게 들어갔으면 하는 단어를 선택해 주세요."
)

st.info("최소 5개부터 최대 20개까지 선택할 수 있습니다.")

selected_words = []

for category, words in word_categories.items():

    with st.expander(category, expanded=True):

        cols = st.columns(2)

        for i, word in enumerate(words):

            with cols[i % 2]:

                checked = st.checkbox(
                    word,
                    key=f"word_{word}"
                )

                if checked:
                    selected_words.append(word)

# 선택 현황
word_count = len(selected_words)

st.write(f"**현재 선택한 단어: {word_count}개 / 20개**")

if word_count < 5:
    st.warning(f"단어를 {5 - word_count}개 더 선택해 주세요.")

elif word_count > 20:
    st.error("단어는 최대 20개까지 선택할 수 있습니다.")

else:
    st.success("단어 선택이 완료되었습니다!")

if selected_words:
    st.write("선택한 단어:", ", ".join(selected_words))

st.divider()

# -----------------------------------
# 사용자 소감 입력
# -----------------------------------
st.subheader("✍️ 3. 나의 경험과 소감")

personal_review = st.text_area(
    "교육을 통해 느끼거나 배운 점을 자유롭게 작성해 주세요.",
    placeholder="예: 이번 교육에서 평소 접하기 어려웠던 전통 음식을 직접 만들어 볼 수 있어서 좋았습니다. 특히 새로운 조리 방법을 배운 점이 인상 깊었습니다.",
    height=150
)

st.caption(
    "간단하게 작성해도 괜찮습니다. 입력하지 않아도 소감문을 생성할 수 있습니다."
)

st.divider()

# -----------------------------------
# Gemini 소감문 생성 함수
# -----------------------------------
def generate_review():

    prompt = f"""
당신은 교육 활동 소감문을 작성하는 전문적인 글쓰기 도우미입니다.

아래 정보를 바탕으로 자연스럽고 진정성 있는 소감문을 작성하세요.

[교육명]
{education}

[반드시 활용할 단어]
{", ".join(selected_words)}

[사용자가 직접 작성한 소감]
{personal_review if personal_review.strip() else "별도의 개인 소감은 입력하지 않았습니다."}

[글자 수]
최소 {int(min_length)}자
최대 {int(max_length)}자

[작성 지침]

1. 교육명과 관련된 소감문을 작성하세요.
2. 선택된 단어를 모두 문맥에 맞게 자연스럽게 활용하세요.
3. 단어를 단순히 나열하지 말고 문장 속에 자연스럽게 녹여내세요.
4. 사용자가 작성한 소감이 있다면 핵심 경험과 생각을 반드시 반영하세요.
5. 입력하지 않은 구체적인 경험이나 사실을 임의로 만들어내지 마세요.
6. 교육을 통해 배운 점, 느낀 점, 앞으로의 다짐이 드러나도록 작성하세요.
7. 고등학생이 직접 작성한 것처럼 자연스럽고 진솔한 존댓말을 사용하세요.
8. 지나치게 어려운 표현이나 과장된 문장은 피하세요.
9. 서론, 본론, 결론이 자연스럽게 연결되도록 작성하세요.
10. 반드시 최소 {int(min_length)}자 이상, 최대 {int(max_length)}자 이하로 작성하세요.
11. 제목이나 부가 설명 없이 소감문 본문만 출력하세요.

소감문을 작성하세요.
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text.strip()


# -----------------------------------
# 생성 및 재생성
# -----------------------------------
st.subheader("✨ 4. 소감문 생성")

col1, col2 = st.columns(2)

with col1:
    generate_button = st.button(
        "📝 소감문 생성하기",
        use_container_width=True,
        type="primary"
    )

with col2:
    regenerate_button = st.button(
        "🔄 다시 생성하기",
        use_container_width=True
    )

if generate_button or regenerate_button:

    if not education.strip():
        st.error("교육명을 입력해 주세요.")

    elif min_length > max_length:
        st.error("최소 글자 수는 최대 글자 수보다 클 수 없습니다.")

    elif word_count < 5 or word_count > 20:
        st.error("단어를 최소 5개, 최대 20개 선택해 주세요.")

    else:

        with st.spinner("Gemini가 소감문을 작성하고 있습니다... ✨"):

            try:
                result = generate_review()

                if not result:
                    st.error("소감문 생성 결과가 비어 있습니다.")

                else:
                    st.session_state["review_result"] = result
                    st.success("소감문이 완성되었습니다!")

            except Exception as e:
                st.error(f"소감문 생성 중 오류가 발생했습니다: {e}")


# -----------------------------------
# 결과 표시 및 수정
# -----------------------------------
if "review_result" in st.session_state:

    st.divider()

    st.subheader("📖 5. 완성된 소감문")

    st.caption(
        "아래 입력창에서 원하는 대로 내용을 수정할 수 있습니다."
    )

    edited_review = st.text_area(
        "소감문 수정하기",
        value=st.session_state["review_result"],
        height=350,
        key="editable_review"
    )

    current_length = len(edited_review)

    st.write(
        f"**현재 글자 수: {current_length}자**"
    )

    if min_length <= current_length <= max_length:
        st.success("글자 수가 설정한 범위에 맞습니다.")
    else:
        st.warning(
            f"설정한 글자 수 범위는 {int(min_length)}~{int(max_length)}자입니다."
        )

    # 복사 버튼
    st.code(edited_review, language=None)

    st.button(
        "📋 소감문 복사하기",
        use_container_width=True,
        on_click=lambda: st.write(""),
        disabled=True
    )

    st.caption(
        "소감문은 위 입력창에서 수정할 수 있습니다. "
        "아래 다운로드 버튼으로 저장할 수도 있습니다."
    )

    st.download_button(
        label="📥 소감문 TXT 다운로드",
        data=edited_review,
        file_name="교육_소감문.txt",
        mime="text/plain",
        use_container_width=True
    )

    if st.button("💾 수정 내용 적용하기", use_container_width=True):
        st.session_state["review_result"] = edited_review
        st.success("수정한 내용이 반영되었습니다!")

