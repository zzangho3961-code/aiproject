
import streamlit as st
import requests
import pandas as pd
import time
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote
from streamlit_autorefresh import st_autorefresh

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="WEATHER LAB | 날씨 대시보드",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

KST = ZoneInfo("Asia/Seoul")

st.markdown("""
<style>
    .stApp {
        background-color: #F4F7FB;
    }

    .main .block-container {
        padding-top: 1.8rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    .main-title {
        font-size: 34px;
        font-weight: 850;
        color: #172B4D;
        letter-spacing: -1px;
    }

    .sub-title {
        color: #718096;
        font-size: 15px;
        margin-bottom: 20px;
    }

    .weather-card {
        background: white;
        border-radius: 16px;
        padding: 22px;
        box-shadow: 0 3px 15px rgba(30, 50, 80, 0.06);
        border: 1px solid #E8EDF5;
        height: 100%;
    }

    .weather-label {
        color: #718096;
        font-size: 14px;
        font-weight: 600;
    }

    .weather-value {
        font-size: 27px;
        font-weight: 800;
        color: #243B5A;
        margin-top: 8px;
    }

    .forecast-card {
        background: white;
        border: 1px solid #E6ECF4;
        border-radius: 15px;
        padding: 17px;
        text-align: center;
        min-height: 215px;
        box-shadow: 0 3px 12px rgba(30, 50, 80, 0.04);
    }

    .forecast-time {
        color: #718096;
        font-size: 13px;
        font-weight: 700;
    }

    .forecast-icon {
        font-size: 37px;
        margin: 12px 0;
    }

    .forecast-temp {
        font-size: 25px;
        font-weight: 800;
        color: #243B5A;
    }

    .forecast-detail {
        font-size: 13px;
        color: #718096;
        line-height: 1.8;
        margin-top: 8px;
    }

    .hero-card {
        background: linear-gradient(120deg, #173B70, #2876B9);
        border-radius: 22px;
        padding: 30px;
        color: white;
        box-shadow: 0 8px 25px rgba(30, 70, 120, 0.16);
    }

    .hero-temp {
        font-size: 72px;
        font-weight: 850;
        letter-spacing: -4px;
    }

    .hero-small {
        color: #DCEBFA;
        font-size: 14px;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #E8EDF5;
        padding: 17px;
        border-radius: 14px;
    }

    hr {
        border-color: #E4EAF2;
    }

</style>
""", unsafe_allow_html=True)


# ==========================================
# 2. API 인증키
# ==========================================

try:
    KMA_API = unquote(st.secrets["kma_api"])
except Exception:
    st.error(
        "기상청 API 키를 찾을 수 없습니다. "
        "Streamlit Cloud → Settings → Secrets에서 "
        "kma_api를 설정해주세요."
    )
    st.stop()

AIR_API = None

try:
    AIR_API = unquote(st.secrets["airkorea_api"])
except Exception:
    pass


# ==========================================
# 3. 지역 데이터
# ==========================================
# KMA 격자 좌표: 각 시·도의 대표 좌표
# 시·군·구 선택은 제공하지만, 별도 격자좌표를
# 등록하지 않은 지역은 시·도 대표 좌표를 사용합니다.

REGIONS = {
    "서울특별시": {
        "grid": (60, 127),
        "districts": [
            "종로구", "중구", "용산구", "성동구",
            "광진구", "동대문구", "중랑구", "성북구",
            "강북구", "도봉구", "노원구", "은평구",
            "서대문구", "마포구", "양천구", "강서구",
            "구로구", "금천구", "영등포구", "동작구",
            "관악구", "서초구", "강남구", "송파구", "강동구"
        ]
    },
    "부산광역시": {
        "grid": (98, 76),
        "districts": [
            "중구", "서구", "동구", "영도구", "부산진구",
            "동래구", "남구", "북구", "해운대구", "사하구",
            "금정구", "강서구", "연제구", "수영구",
            "사상구", "기장군"
        ]
    },
    "대구광역시": {
        "grid": (89, 90),
        "districts": [
            "중구", "동구", "서구", "남구", "북구",
            "수성구", "달서구", "달성군", "군위군"
        ]
    },
    "인천광역시": {
        "grid": (55, 124),
        "districts": [
            "중구", "동구", "미추홀구", "연수구",
            "남동구", "부평구", "계양구", "서구",
            "강화군", "옹진군"
        ]
    },
    "광주광역시": {
        "grid": (58, 74),
        "districts": [
            "동구", "서구", "남구", "북구", "광산구"
        ]
    },
    "대전광역시": {
        "grid": (67, 100),
        "districts": [
            "동구", "중구", "서구", "유성구", "대덕구"
        ]
    },
    "울산광역시": {
        "grid": (102, 84),
        "districts": [
            "중구", "남구", "동구", "북구", "울주군"
        ]
    },
    "세종특별자치시": {
        "grid": (66, 103),
        "districts": ["세종시"]
    },
    "경기도": {
        "grid": (60, 120),
        "districts": [
            "수원시", "성남시", "의정부시", "안양시",
            "부천시", "광명시", "평택시", "동두천시",
            "안산시", "고양시", "과천시", "구리시",
            "남양주시", "오산시", "시흥시", "군포시",
            "의왕시", "하남시", "용인시", "파주시",
            "이천시", "안성시", "김포시", "화성시",
            "광주시", "양주시", "포천시", "여주시",
            "연천군", "가평군", "양평군"
        ]
    },
    "강원특별자치도": {
        "grid": (73, 134),
        "districts": [
            "춘천시", "원주시", "강릉시", "동해시",
            "태백시", "속초시", "삼척시", "홍천군",
            "횡성군", "영월군", "평창군", "정선군",
            "철원군", "화천군", "양구군", "인제군",
            "고성군", "양양군
        ]
    },
    "충청북도": {
        "grid": (69, 107),
        "districts": [
            "청주시", "충주시", "제천시", "보은군",
            "옥천군", "영동군", "증평군", "진천군",
            "괴산군", "음성군", "단양군"
        ]
    },
    "충청남도": {
        "grid": (67, 100),
        "districts": [
            "천안시", "공주시", "보령시", "아산시",
            "서산시", "논산시", "계룡시", "당진시",
            "금산군", "부여군", "서천군", "청양군",
            "홍성군", "예산군", "태안군"
        ]
    },
    "전북특별자치도": {
        "grid": (63, 89),
        "districts": [
            "전주시", "군산시", "익산시", "정읍시",
            "남원시", "김제시", "완주군", "진안군",
            "무주군", "장수군", "임실군", "순창군",
            "고창군", "부안군"
        ]
    },
    "전라남도": {
        "grid": (51, 67),
        "districts": [
            "목포시", "여수시", "순천시", "나주시",
            "광양시", "담양군", "곡성군", "구례군",
            "고흥군", "보성군", "화순군", "장흥군",
            "강진군", "해남군", "영암군", "무안군",
            "함평군", "영광군", "장성군", "완도군",
            "진도군", "신안군"
        ]
    },
    "경상북도": {
        "grid": (89, 91),
        "districts": [
            "포항시", "경주시", "김천시", "안동시",
            "구미시", "영주시", "영천시", "상주시",
            "문경시", "경산시", "의성군", "청송군",
            "영양군", "영덕군", "청도군", "고령군",
            "성주군", "칠곡군", "예천군", "봉화군",
            "울진군", "울릉군"
        ]
    },
    "경상남도": {
        "grid": (91, 77),
        "districts": [
            "창원시", "진주시", "통영시", "사천시",
            "김해시", "밀양시", "거제시", "양산시",
            "의령군", "함안군", "창녕군", "고성군",
            "남해군", "하동군", "산청군", "함양군",
            "거창군", "합천군"
        ]
    },
    "제주특별자치도": {
        "grid": (52, 38),
        "districts": ["제주시", "서귀포시"]
    }
}


# ==========================================
# 4. 기상청 API 공통 함수
# ==========================================

BASE_URL = (
    "https://apis.data.go.kr/1360000/"
    "VilageFcstInfoService_2.0"
)


def call_kma(endpoint, params):
    url = f"{BASE_URL}/{endpoint}"

    params.update({
        "serviceKey": KMA_API,
        "dataType": "JSON",
        "pageNo": 1,
        "numOfRows": 1000
    })

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()
    data = response.json()

    header = data.get("response", {}).get("header", {})

    if header.get("resultCode") != "00":
        raise Exception(
            header.get("resultMsg", "기상청 API 오류")
        )

    return (
        data.get("response", {})
        .get("body", {})
        .get("items", {})
        .get("item", [])
    )


# ==========================================
# 5. 최신 예보 발표 시각 계산
# ==========================================

def get_latest_forecast_time():
    now = datetime.now(KST) - timedelta(minutes=15)

    hours = [2, 5, 8, 11, 14, 17, 20, 23]

    candidates = []

    for day_offset in [-1, 0]:
        date = now.date() + timedelta(days=day_offset)

        for hour in hours:
            candidate = datetime(
                date.year,
                date.month,
                date.day,
                hour,
                0,
                tzinfo=KST
            )

            if candidate <= now:
                candidates.append(candidate)

    latest = max(candidates)

    return latest.strftime("%Y%m%d"), latest.strftime("%H%M")


def get_latest_observation_time():
    now = datetime.now(KST) - timedelta(minutes=40)

    return now.strftime("%Y%m%d"), now.strftime("%H00")


# ==========================================
# 6. 날씨 데이터 가져오기
# ==========================================

@st.cache_data(ttl=600, show_spinner=False)
def get_forecast(nx, ny):

    base_date, base_time = get_latest_forecast_time()

    items = call_kma(
        "getVilageFcst",
        {
            "base_date": base_date,
            "base_time": base_time,
            "nx": nx,
            "ny": ny
        }
    )

    if not items:
        raise Exception("예보 데이터가 없습니다.")

    result = {}

    for item in items:
        key = (
            item["fcstDate"],
            item["fcstTime"]
        )

        if key not in result:
            result[key] = {}

        result[key][item["category"]] = item["fcstValue"]

    return result


@st.cache_data(ttl=600, show_spinner=False)
def get_current_observation(nx, ny):

    base_date, base_time = get_latest_observation_time()

    items = call_kma(
        "getUltraSrtNcst",
        {
            "base_date": base_date,
            "base_time": base_time,
            "nx": nx,
            "ny": ny
        }
    )

    result = {}

    for item in items:
        result[item["category"]] = item["obsrValue"]

    return result


# ==========================================
# 7. 날씨 상태와 아이콘
# ==========================================

def weather_info(sky, pty):

    pty = str(pty)
    sky = str(sky)

    if pty in ["1", "2", "4"]:
        return "🌧️", "비"
    elif pty == "3":
        return "❄️", "눈"
    elif pty == "5":
        return "🌦️", "빗방울"
    elif pty == "6":
        return "🌨️", "진눈깨비"
    elif pty == "7":
        return "🌨️", "눈날림"

    if sky == "1":
        return "☀️", "맑음"
    elif sky == "3":
        return "⛅", "구름 많음"
    elif sky == "4":
        return "☁️", "흐림"

    return "🌤️", "날씨 정보 확인 중"


def safe_float(value, default=0):
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


# ==========================================
# 8. 체감온도 계산
# ==========================================

def calculate_feels_like(temp, wind, humidity):

    t = float(temp)
    w = float(wind)
    rh = float(humidity)

    # 추운 날: 풍속을 반영한 체감온도
    if t <= 10 and w > 4.8:

        feels = (
            13.12
            + 0.6215 * t
            - 11.37 * (w ** 0.16)
            + 0.3965 * t * (w ** 0.16)
        )

        return round(feels, 1)

    # 더운 날: 열지수 공식
    if t >= 27 and rh >= 40:

        tf = t * 9 / 5 + 32

        hi = (
            -42.379
            + 2.04901523 * tf
            + 10.14333127 * rh
            - 0.22475541 * tf * rh
            - 0.00683783 * tf ** 2
            - 0.05481717 * rh ** 2
            + 0.00122874 * tf ** 2 * rh
            + 0.00085282 * tf * rh ** 2
            - 0.00000199 * tf ** 2 * rh ** 2
        )

        return round((hi - 32) * 5 / 9, 1)

    return round(t, 1)


# ==========================================
# 9. 강수량 표시
# ==========================================

def rainfall_text(value):

    if value is None:
        return "정보 없음"

    value = str(value)

    if value in ["강수없음", "0"]:
        return "0 mm"

    return value


# ==========================================
# 10. 미세먼지 API
# ==========================================

@st.cache_data(ttl=1800, show_spinner=False)
def get_air_quality(sido):

    if not AIR_API:
        return None, None

    url = (
        "https://apis.data.go.kr/B552584/"
        "ArpltnInforInqireSvc/"
        "getCtprvnRltmMesureDnsty"
    )

    params = {
        "serviceKey": AIR_API,
        "returnType": "json",
        "numOfRows": 100,
        "pageNo": 1,
        "sidoName": sido,
        "ver": "1.0"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    items = (
        data.get("response", {})
        .get("body", {})
        .get("items", [])
    )

    if not items:
        return None, None

    pm10_values = [
        safe_float(x.get("pm10Value"))
        for x in items
        if x.get("pm10Value") not in [None, "-", ""]
    ]

    pm25_values = [
        safe_float(x.get("pm25Value"))
        for x in items
        if x.get("pm25Value") not in [None, "-", ""]
    ]

    pm10 = (
        round(sum(pm10_values) / len(pm10_values), 1)
        if pm10_values else None
    )

    pm25 = (
        round(sum(pm25_values) / len(pm25_values), 1)
        if pm25_values else None
    )

    return pm10, pm25


def air_grade(value):

    if value is None:
        return "정보 없음"

    if value <= 30:
        return "좋음"
    elif value <= 80:
        return "보통"
    elif value <= 150:
        return "나쁨"

    return "매우 나쁨"


# ==========================================
# 11. 옷차림 추천
# ==========================================

def outfit_recommendation(temp, rain):

    if temp < 0:
        return (
            "🧥 두꺼운 겨울 외투, 목도리, 장갑을 준비하세요."
        )

    elif temp < 5:
        return (
            "🧥 패딩이나 두꺼운 코트 등 따뜻한 외투를 추천해요."
        )

    elif temp < 10:
        return (
            "🧣 코트나 두꺼운 재킷에 따뜻한 옷을 겹쳐 입으세요."
        )

    elif temp < 17:
        return (
            "🧥 가벼운 재킷이나 니트가 잘 어울리는 날씨예요."
        )

    elif temp < 23:
        return (
            "👕 긴팔 셔츠나 가벼운 카디건을 추천해요."
        )

    elif temp < 28:
        return (
            "👕 반팔이나 얇은 셔츠처럼 가벼운 옷이 좋아요."
        )

    else:
        return (
            "🩳 통풍이 잘되는 가벼운 옷을 추천해요."
        )


# ==========================================
# 12. 화면 상단
# ==========================================

st.markdown(
    '<div class="main-title">🌤️ WEATHER LAB</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'KOREA WEATHER DASHBOARD | 기상청 실시간 날씨 및 3일 예보'
    '</div>',
    unsafe_allow_html=True
)

now = datetime.now(KST)

st.caption(
    f"📅 {now.strftime('%Y년 %m월 %d일 %A')} "
    f"| 마지막 화면 갱신: {now.strftime('%H:%M:%S')}"
)


# ==========================================
# 13. 자동 새로고침
# ==========================================

with st.sidebar:

    st.markdown("## ⚙️ 설정")

    auto_refresh = st.toggle(
        "자동 새로고침",
        value=True
    )

    if auto_refresh:
        st_autorefresh(
            interval=10 * 60 * 1000,
            key="weather_refresh"
        )

    st.caption("자동 새로고침 주기: 10분")

    st.divider()

    st.markdown("## 📍 지역 선택")

    sido = st.selectbox(
        "시·도 선택",
        list(REGIONS.keys())
    )

    districts = REGIONS[sido]["districts"]

    district = st.selectbox(
        "시·군·구 선택",
        districts
    )

    st.divider()

    st.caption(
        "DATA SOURCE\n\n"
        "기상청 단기예보 조회서비스\n\n"
        "한국환경공단 에어코리아"
    )

    refresh_button = st.button(
        "🔄 지금 새로고침",
        use_container_width=True
    )

    if refresh_button:
        st.cache_data.clear()
        st.rerun()


# ==========================================
# 14. 선택 지역 데이터 호출
# ==========================================

nx, ny = REGIONS[sido]["grid"]

st.markdown(
    f"### 📍 {sido} {district}"
)

st.caption(
    "※ 일부 시·군·구는 시·도 대표 기상청 격자 좌표를 "
    "사용합니다. 따라서 해당 구·군의 정확한 지점 관측값과 "
    "차이가 날 수 있습니다."
)

try:

    with st.spinner("🌦️ 기상청 날씨 데이터를 불러오는 중..."):

        forecast = get_forecast(nx, ny)

        observation = {}

        try:
            observation = get_current_observation(nx, ny)
        except Exception:
            observation = {}

        pm10, pm25 = None, None

        try:
            pm10, pm25 = get_air_quality(sido)
        except Exception:
            pass

except Exception as e:

    st.error(
        "날씨 데이터를 불러오지 못했습니다.\n\n"
        f"오류 내용: {str(e)}"
    )

    st.info(
        "API 인증키, 활용 신청 상태, API 호출 제한 및 "
        "기상청 서버 상태를 확인해주세요."
    )

    st.stop()


# ==========================================
# 15. 현재 기온 및 현재 날씨
# ==========================================

forecast_rows = []

for (date, clock), values in forecast.items():

    dt = datetime.strptime(
        date + clock,
        "%Y%m%d%H%M"
    ).replace(tzinfo=KST)

    forecast_rows.append({
        "datetime": dt,
        "values": values
    })

forecast_rows.sort(key=lambda x: x["datetime"])

current_time = datetime.now(KST)

future_rows = [
    x for x in forecast_rows
    if x["datetime"] >= current_time
]

current_row = min(
    forecast_rows,
    key=lambda x: abs(
        (x["datetime"] - current_time).total_seconds()
    )
)

current_values = current_row["values"]

current_temp = observation.get("T1H")

if current_temp is None:
    current_temp = current_values.get("TMP", "--")

sky = current_values.get("SKY", "1")
pty = current_values.get("PTY", "0")

icon, condition = weather_info(sky, pty)

current_humidity = current_values.get("REH", "50")
current_wind = current_values.get("WSD", "0")

feels = calculate_feels_like(
    safe_float(current_temp),
    safe_float(current_wind),
    safe_float(current_humidity)
)

today = current_time.strftime("%Y%m%d")

today_values = [
    x["values"]
    for x in forecast_rows
    if x["datetime"].strftime("%Y%m%d") == today
]

today_temps = [
    safe_float(x["TMP"])
    for x in today_values
    if x.get("TMP") not in [None, ""]
]

today_min = min(today_temps) if today_temps else None
today_max = max(today_temps) if today_temps else None


# ==========================================
# 16. 메인 날씨 카드
# ==========================================

st.markdown("## 🌡️ TODAY WEATHER")

hero1, hero2 = st.columns([1.5, 1])

with hero1:

    minmax_text = "최저 --° / 최고 --°"

    if today_min is not None and today_max is not None:
        minmax_text = (
            f"최저 {today_min:.1f}° / 최고 {today_max:.1f}°"
        )

    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-small">
                {sido} {district} | 오늘의 날씨
            </div>
            <div style="display:flex; align-items:center; gap:22px;">
                <div class="hero-temp">
                    {float(current_temp):.1f}°
                </div>
                <div>
                    <div style="font-size:44px;">{icon}</div>
                    <div style="font-size:21px; font-weight:700;">
                        {condition}
                    </div>
                </div>
            </div>
            <div class="hero-small">
                {minmax_text}
            </div>
            <div class="hero-small" style="margin-top:10px;">
                체감온도 약 {feels:.1f}°C
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with hero2:

    st.markdown(
        f"""
        <div class="weather-card">
            <div class="weather-label">🌡️ 체감온도</div>
            <div class="weather-value">{feels:.1f}°C</div>
            <hr>
            <div class="weather-label">💧 습도</div>
            <div class="weather-value">{current_humidity}%</div>
            <hr>
            <div class="weather-label">💨 풍속</div>
            <div class="weather-value">{current_wind} m/s</div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.caption(
    "현재 기온은 초단기실황 관측값을 우선 사용하며, "
    "체감온도는 기온·습도·풍속으로 계산한 참고 추정치입니다."
)


# ==========================================
# 17. 주요 날씨 지표
# ==========================================

st.markdown("## 📊 WEATHER INDICATORS")

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.metric(
        "🌧️ 강수확률",
        f"{current_values.get('POP', '--')}%"
    )

with m2:
    rain_value = rainfall_text(
        current_values.get("PCP")
    )

    st.metric(
        "💧 강수량",
        rain_value
    )

with m3:
    st.metric(
        "🌫️ 미세먼지 PM10",
        f"{pm10} μg/m³" if pm10 is not None else "정보 없음"
    )

with m4:
    st.metric(
        "🌫️ 초미세먼지 PM2.5",
        f"{pm25} μg/m³" if pm25 is not None else "정보 없음"
    )

if not AIR_API:
    st.info(
        "미세먼지 수치를 확인하려면 에어코리아 API 키를 "
        "Streamlit Secrets의 airkorea_api에 추가해주세요."
    )

elif pm10 is None:
    st.warning(
        "미세먼지 데이터를 가져오지 못했습니다. "
        "에어코리아 API 인증 및 호출 상태를 확인해주세요."
    )

else:
    st.caption(
        f"PM10: {air_grade(pm10)} | "
        f"PM2.5: {air_grade(pm25)}"
    )


# ==========================================
# 18. 옷차림 추천
# ==========================================

st.markdown("## 👕 TODAY OUTFIT")

outfit = outfit_recommendation(
    safe_float(current_temp),
    current_values.get("PCP")
)

st.markdown(
    f"""
    <div class="weather-card">
        <div style="font-size:20px; font-weight:800; color:#243B5A;">
            오늘의 옷차림 추천
        </div>
        <div style="font-size:17px; color:#52647A; margin-top:15px;">
            {outfit}
        </div>
        <div style="color:#8996A8; font-size:12px; margin-top:12px;">
            기온을 기준으로 한 간단한 추천입니다.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 19. 3일간 시간대별 예보
# ==========================================

st.markdown("## 📅 3-DAY WEATHER FORECAST")

st.caption(
    "오늘부터 3일간 아침·정오·저녁의 예보를 확인할 수 있습니다."
)

periods = [
    ("아침", 9),
    ("정오", 12),
    ("저녁", 18)
]

for day_offset in range(3):

    target_date = (
        current_time.date() + timedelta(days=day_offset)
    )

    date_key = target_date.strftime("%Y%m%d")

    day_rows = [
        x for x in forecast_rows
        if x["datetime"].strftime("%Y%m%d") == date_key
    ]

    if not day_rows:
        st.warning(
            f"{target_date.strftime('%m월 %d일')} "
            "예보 데이터가 없습니다."
        )
        continue

    day_temps = [
        safe_float(x["values"]["TMP"])
        for x in day_rows
        if x["values"].get("TMP") not in [None, ""]
    ]

    min_temp = min(day_temps) if day_temps else None
    max_temp = max(day_temps) if day_temps else None

    st.markdown(
        f"### {target_date.strftime('%m월 %d일')} "
        f"| {'오늘' if day_offset == 0 else '내일' if day_offset == 1 else '모레'}"
    )

    if min_temp is not None:
        st.caption(
            f"최저 {min_temp:.1f}°C  |  최고 {max_temp:.1f}°C"
        )

    cols = st.columns(3)

    for col, (period_name, target_hour) in zip(cols, periods):

        with col:

            candidates = [
                x for x in day_rows
                if x["datetime"].hour == target_hour
            ]

            # 오늘 이미 지난 시간대는 지나간 시간으로 표시
            target_dt = datetime(
                target_date.year,
                target_date.month,
                target_date.day,
                target_hour,
                tzinfo=KST
            )

            if day_offset == 0 and target_dt < current_time:

                st.markdown(
                    f"""
                    <div class="forecast-card">
                        <div class="forecast-time">
                            {period_name}
                        </div>
                        <div class="forecast-icon">🕒</div>
                        <div style="font-size:17px; color:#A0AEC0;">
                            시간 경과
                        </div>
                        <div class="forecast-detail">
                            해당 시간대가 지났습니다.
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                continue

            if not candidates:
                st.markdown(
                    f"""
                    <div class="forecast-card">
                        <div class="forecast-time">
                            {period_name}
                        </div>
                        <div class="forecast-icon">❔</div>
                        <div class="forecast-detail">
                            예보 정보 없음
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                continue

            item = candidates[0]
            values = item["values"]

            temp = safe_float(values.get("TMP"))
            sky = values.get("SKY", "1")
            pty = values.get("PTY", "0")

            weather_icon, weather_name = weather_info(
                sky, pty
            )

            pop = values.get("POP", "--")
            pcp = rainfall_text(values.get("PCP"))

            wind = safe_float(values.get("WSD"))
            humidity = safe_float(values.get("REH"))

            feels = calculate_feels_like(
                temp, wind, humidity
            )

            st.markdown(
                f"""
                <div class="forecast-card">
                    <div class="forecast-time">
                        {period_name} · {target_hour:02d}:00
                    </div>
                    <div class="forecast-icon">
                        {weather_icon}
                    </div>
                    <div style="font-size:15px; color:#718096;">
                        {weather_name}
                    </div>
                    <div class="forecast-temp">
                        {temp:.1f}°C
                    </div>
                    <div class="forecast-detail">
                        🌧️ 강수확률 {pop}%<br>
                        💧 강수량 {pcp}<br>
                        🌡️ 체감 {feels:.1f}°C
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")


# ==========================================
# 20. 3일간 기온 변화 그래프
# ==========================================

st.markdown("## 📈 TEMPERATURE TREND")

chart_data = []

for item in forecast_rows:

    dt = item["datetime"]
    values = item["values"]

    if (
        current_time <= dt
        and dt.date() <= current_time.date() + timedelta(days=2)
        and values.get("TMP") not in [None, ""]
    ):

        chart_data.append({
            "시간": dt.strftime("%m/%d %H시"),
            "기온": safe_float(values["TMP"])
        })

if chart_data:

    chart_df = pd.DataFrame(chart_data)

    st.line_chart(
        chart_df.set_index("시간"),
        y="기온",
        use_container_width=True
    )

    st.caption(
        "기상청 시간별 예보 기온을 나타낸 그래프입니다."
    )


# ==========================================
# 21. 하단 정보
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#8996A8; font-size:13px;">
        WEATHER LAB · KOREA WEATHER DASHBOARD<br>
        DATA SOURCE : 기상청 · 한국환경공단 에어코리아<br>
        본 서비스는 참고용 날씨 정보입니다.
    </div>
    """,
    unsafe_allow_html=True
)
