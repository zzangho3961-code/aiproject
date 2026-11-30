
import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote
from streamlit_autorefresh import st_autorefresh

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="WEATHER LAB",
    page_icon="🌤️",
    layout="wide"
)

KST = ZoneInfo("Asia/Seoul")

st.markdown("""
<style>
.stApp {
    background: #F3F6FB;
}
.block-container {
    max-width: 1450px;
    padding-top: 2rem;
}
.main-title {
    font-size: 35px;
    font-weight: 850;
    color: #183153;
}
.sub-title {
    color: #718096;
    font-size: 15px;
    margin-bottom: 25px;
}
.hero {
    background: linear-gradient(120deg, #173B70, #347FC2);
    padding: 30px;
    border-radius: 20px;
    color: white;
    min-height: 230px;
}
.hero-temp {
    font-size: 70px;
    font-weight: 850;
}
.weather-card {
    background: white;
    border: 1px solid #E5EAF1;
    border-radius: 16px;
    padding: 20px;
    min-height: 190px;
    text-align: center;
    box-shadow: 0 3px 12px rgba(30,50,80,.04);
}
.card-title {
    color: #718096;
    font-weight: 700;
    font-size: 14px;
}
.card-icon {
    font-size: 38px;
    margin: 12px;
}
.card-temp {
    font-size: 26px;
    font-weight: 800;
    color: #243B5A;
}
.card-detail {
    color: #718096;
    font-size: 13px;
    line-height: 1.8;
    margin-top: 10px;
}
.outfit-card {
    background: white;
    border-radius: 16px;
    padding: 22px;
    border: 1px solid #E5EAF1;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 2. API 키 설정
# ==========================================

try:
    KMA_API = unquote(st.secrets["kma_api"]).strip()
except Exception:
    st.error(
        "기상청 API 키가 없습니다. "
        "Streamlit Settings → Secrets에서 "
        "kma_api를 설정해주세요."
    )
    st.stop()

try:
    AIR_API = unquote(
        st.secrets.get("airkorea_api", "")
    ).strip()
except Exception:
    AIR_API = ""


# ==========================================
# 3. 지역 데이터
# ==========================================

REGIONS = {
    "서울특별시": {
        "grid": (60, 127),
        "districts": [
            "종로구", "중구", "용산구", "성동구",
            "광진구", "동대문구", "중랑구", "성북구",
            "강북구", "도봉구", "노원구", "은평구",
            "서대문구", "마포구", "양천구", "강서구",
            "구로구", "금천구", "영등포구", "동작구",
            "관악구", "서초구", "강남구", "송파구",
            "강동구"
        ]
    },
    "부산광역시": {
        "grid": (98, 76),
        "districts": [
            "중구", "서구", "동구", "영도구",
            "부산진구", "동래구", "남구", "북구",
            "해운대구", "사하구", "금정구", "강서구",
            "연제구", "수영구", "사상구", "기장군"
        ]
    },
    "대구광역시": {
        "grid": (89, 90),
        "districts": [
            "중구", "동구", "서구", "남구",
            "북구", "수성구", "달서구", "달성군",
            "군위군"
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
            "고성군", "양양군"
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

AIR_SIDO_MAP = {
    "서울특별시": "서울",
    "부산광역시": "부산",
    "대구광역시": "대구",
    "인천광역시": "인천",
    "광주광역시": "광주",
    "대전광역시": "대전",
    "울산광역시": "울산",
    "세종특별자치시": "세종",
    "경기도": "경기",
    "강원특별자치도": "강원",
    "충청북도": "충북",
    "충청남도": "충남",
    "전북특별자치도": "전북",
    "전라남도": "전남",
    "경상북도": "경북",
    "경상남도": "경남",
    "제주특별자치도": "제주"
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

    request_params = {
        **params,
        "serviceKey": KMA_API,
        "dataType": "JSON",
        "pageNo": 1,
        "numOfRows": 1000
    }

    response = requests.get(
        url,
        params=request_params,
        timeout=20
    )

    response.raise_for_status()

    try:
        data = response.json()
    except ValueError:
        raise Exception(
            "기상청 응답을 JSON으로 읽을 수 없습니다. "
            "API 인증키와 서비스 신청 상태를 확인해주세요."
        )

    response_data = data.get("response", {})
    header = response_data.get("header", {})

    if header.get("resultCode") != "00":
        raise Exception(
            header.get("resultMsg", "기상청 API 오류")
        )

    items = (
        response_data.get("body", {})
        .get("items", {})
        .get("item", [])
    )

    return items if isinstance(items, list) else []


# ==========================================
# 5. 기상청 발표 시각
# ==========================================

def latest_forecast_time():

    now = datetime.now(KST) - timedelta(minutes=15)

    hours = [2, 5, 8, 11, 14, 17, 20, 23]

    candidates = []

    for offset in [-1, 0]:

        date = now.date() + timedelta(days=offset)

        for hour in hours:

            candidate = datetime(
                date.year,
                date.month,
                date.day,
                hour,
                tzinfo=KST
            )

            if candidate <= now:
                candidates.append(candidate)

    if not candidates:
        raise Exception("사용 가능한 예보 발표 시각이 없습니다.")

    latest = max(candidates)

    return (
        latest.strftime("%Y%m%d"),
        latest.strftime("%H%M")
    )


def latest_observation_time():

    now = datetime.now(KST) - timedelta(minutes=40)

    return (
        now.strftime("%Y%m%d"),
        now.strftime("%H00")
    )


# ==========================================
# 6. 예보 데이터
# ==========================================

@st.cache_data(ttl=600, show_spinner=False)
def get_forecast(nx, ny):

    base_date, base_time = latest_forecast_time()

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
        raise Exception("예보 데이터가 비어 있습니다.")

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


# ==========================================
# 7. 현재 관측 데이터
# ==========================================

@st.cache_data(ttl=300, show_spinner=False)
def get_current_weather(nx, ny):

    base_date, base_time = latest_observation_time()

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
# 8. 날씨 상태
# ==========================================

def get_weather_icon(sky, pty):

    sky = str(sky)
    pty = str(pty)

    if pty == "1":
        return "🌧️", "비"

    if pty == "2":
        return "🌨️", "비/눈"

    if pty == "3":
        return "❄️", "눈"

    if pty == "4":
        return "🌧️", "소나기"

    if pty == "5":
        return "🌦️", "빗방울"

    if pty == "6":
        return "🌨️", "진눈깨비"

    if pty == "7":
        return "🌨️", "눈날림"

    if sky == "1":
        return "☀️", "맑음"

    if sky == "3":
        return "⛅", "구름 많음"

    if sky == "4":
        return "☁️", "흐림"

    return "🌤️", "날씨 정보 없음"


def to_float(value, default=0.0):

    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def rainfall_text(value):

    if value is None:
        return "정보 없음"

    value = str(value)

    if value == "강수없음":
        return "0 mm"

    return value


# ==========================================
# 9. 체감온도 참고 계산
# ==========================================

def calculate_feels_like(temp, wind, humidity):

    t = to_float(temp)
    w = to_float(wind)
    rh = to_float(humidity)

    # 추운 날 풍속에 따른 체감온도
    if t <= 10 and w > 4.8:

        result = (
            13.12
            + 0.6215 * t
            - 11.37 * (w ** 0.16)
            + 0.3965 * t * (w ** 0.16)
        )

        return round(result, 1)

    # 더운 날 열지수 참고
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
# 10. 미세먼지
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

    pm10_list = []
    pm25_list = []

    for item in items:

        pm10_value = item.get("pm10Value")
        pm25_value = item.get("pm25Value")

        if pm10_value not in [None, "", "-"]:
            pm10_list.append(float(pm10_value))

        if pm25_value not in [None, "", "-"]:
            pm25_list.append(float(pm25_value))

    pm10 = (
        round(sum(pm10_list) / len(pm10_list), 1)
        if pm10_list else None
    )

    pm25 = (
        round(sum(pm25_list) / len(pm25_list), 1)
        if pm25_list else None
    )

    return pm10, pm25


def air_grade(value):

    if value is None:
        return "정보 없음"

    if value <= 30:
        return "좋음"

    if value <= 80:
        return "보통"

    if value <= 150:
        return "나쁨"

    return "매우 나쁨"


# ==========================================
# 11. 옷차림 추천
# ==========================================

def recommend_outfit(temp):

    if temp < 0:
        return "🧥 두꺼운 패딩, 목도리, 장갑을 추천해요."

    if temp < 5:
        return "🧥 패딩이나 두꺼운 코트가 좋아요."

    if temp < 10:
        return "🧣 코트와 따뜻한 니트를 추천해요."

    if temp < 17:
        return "🧥 재킷이나 가디건을 준비하세요."

    if temp < 23:
        return "👕 긴팔 셔츠나 얇은 카디건이 좋아요."

    if temp < 28:
        return "👕 반팔이나 얇은 셔츠를 추천해요."

    return "🩳 통풍이 잘되는 가벼운 옷을 추천해요."


# ==========================================
# 12. 메인 제목
# ==========================================

st.markdown(
    '<div class="main-title">🌤️ WEATHER LAB</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'KOREA WEATHER DASHBOARD | 기상청 날씨 정보'
    '</div>',
    unsafe_allow_html=True
)

now = datetime.now(KST)

st.caption(
    now.strftime("%Y년 %m월 %d일 %A %H:%M")
)


# ==========================================
# 13. 사이드바
# ==========================================

with st.sidebar:

    st.title("⚙️ WEATHER SETTINGS")

    auto_refresh = st.toggle(
        "자동 새로고침",
        value=True
    )

    if auto_refresh:
        st_autorefresh(
            interval=600000,
            key="weather_auto_refresh"
        )

    st.caption("10분 간격으로 화면을 갱신합니다.")

    st.divider()

    st.subheader("📍 지역 선택")

    sido = st.selectbox(
        "시·도",
        list(REGIONS.keys())
    )

    district = st.selectbox(
        "시·군·구",
        REGIONS[sido]["districts"]
    )

    st.divider()

    if st.button("🔄 지금 새로고침", use_container_width=True):

        st.cache_data.clear()
        st.rerun()

    st.caption(
        "DATA SOURCE\n\n"
        "기상청 단기예보\n"
        "기상청 초단기실황\n"
        "에어코리아 대기질 정보"
    )


# ==========================================
# 14. 지역 데이터 불러오기
# ==========================================

nx, ny = REGIONS[sido]["grid"]

st.markdown(f"### 📍 {sido} {district}")

st.info(
    "현재 기본 버전은 시·도별 대표 격자 좌표를 사용합니다. "
    "따라서 같은 시·도 안에서는 시·군·구를 바꾸어도 "
    "동일한 예보가 표시될 수 있습니다."
)

try:

    with st.spinner("🌦️ 날씨 데이터를 불러오는 중입니다..."):

        forecast = get_forecast(nx, ny)

        observation = get_current_weather(nx, ny)

except Exception as error:

    st.error("날씨 데이터를 불러오지 못했습니다.")

    st.code(str(error))

    st.warning(
        "API 인증키, 활용 신청 상태, 호출 제한, "
        "기상청 API 응답 상태를 확인해주세요."
    )

    st.stop()


# ==========================================
# 15. 시간별 데이터 정리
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

forecast_rows.sort(
    key=lambda x: x["datetime"]
)

current_time = datetime.now(KST)

today_key = current_time.strftime("%Y%m%d")


# ==========================================
# 16. 현재 날씨 계산
# ==========================================

# 초단기실황의 T1H를 현재 기온으로 사용
current_temp = observation.get("T1H")

if current_temp is None:
    st.error("현재 기온 관측 자료가 없습니다.")
    st.stop()

# 현재 시간과 가장 가까운 예보 자료
nearest = min(
    forecast_rows,
    key=lambda x: abs(
        (x["datetime"] - current_time).total_seconds()
    )
)

current_forecast = nearest["values"]

sky = current_forecast.get("SKY", "1")
pty = current_forecast.get("PTY", "0")

icon, condition = get_weather_icon(sky, pty)

humidity = observation.get("REH", "--")
wind = observation.get("WSD", "--")

feels = calculate_feels_like(
    current_temp,
    wind,
    humidity
)


# ==========================================
# 17. 오늘의 최저 최고 기온
# ==========================================

today_temps = []

for row in forecast_rows:

    if row["datetime"].strftime("%Y%m%d") == today_key:

        temp = row["values"].get("TMP")

        if temp is not None:
            today_temps.append(float(temp))

today_min = min(today_temps) if today_temps else None
today_max = max(today_temps) if today_temps else None


# ==========================================
# 18. 현재 기온 대시보드
# ==========================================

st.markdown("## 🌡️ TODAY WEATHER")

left, right = st.columns([1.5, 1])

with left:

    minmax_text = "최저 --°C | 최고 --°C"

    if today_min is not None:

        minmax_text = (
            f"최저 {today_min:.1f}°C | "
            f"최고 {today_max:.1f}°C"
        )

    st.markdown(
        f"""
        <div class="hero">
            <div style="font-size:15px;color:#DCEBFA;">
                {sido} {district} · 현재 날씨
            </div>
            <div style="display:flex;align-items:center;gap:20px;">
                <div class="hero-temp">{float(current_temp):.1f}°</div>
                <div>
                    <div style="font-size:43px;">{icon}</div>
                    <div style="font-size:20px;font-weight:700;">
                        {condition}
                    </div>
                </div>
            </div>
            <div style="color:#DCEBFA;font-size:14px;">
                {minmax_text}
            </div>
            <div style="color:#DCEBFA;font-size:14px;margin-top:10px;">
                체감온도 {feels:.1f}°C
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with right:

    st.markdown(
        f"""
        <div class="weather-card" style="text-align:left;">
            <div class="card-title">🌡️ 체감온도</div>
            <div class="card-temp">{feels:.1f}°C</div>
            <hr>
            <div class="card-title">💧 습도</div>
            <div class="card-temp">{humidity}%</div>
            <hr>
            <div class="card-title">💨 풍속</div>
            <div class="card-temp">{wind} m/s</div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.caption(
    "현재 기온은 기상청 초단기실황 관측값입니다. "
    "체감온도는 기온·풍속·습도를 활용한 참고 추정치입니다."
)


# ==========================================
# 19. 미세먼지 데이터
# ==========================================

pm10 = None
pm25 = None

if AIR_API:

    try:
        air_sido = AIR_SIDO_MAP[sido]

        pm10, pm25 = get_air_quality(air_sido)

    except Exception:
        pass


# ==========================================
# 20. 날씨 주요 지표
# ==========================================

st.markdown("## 📊 WEATHER INDICATORS")

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "🌧️ 강수확률",
        f"{current_forecast.get('POP', '--')}%"
    )

with col2:

    st.metric(
        "💧 강수량",
        rainfall_text(current_forecast.get("PCP"))
    )

with col3:

    st.metric(
        "🌫️ 미세먼지 PM10",
        f"{pm10} μg/m³" if pm10 is not None else "정보 없음"
    )

with col4:

    st.metric(
        "🌫️ 초미세먼지 PM2.5",
        f"{pm25} μg/m³" if pm25 is not None else "정보 없음"
    )

if AIR_API:

    if pm10 is not None:

        st.caption(
            f"미세먼지: {air_grade(pm10)} | "
            f"초미세먼지: {air_grade(pm25)}"
        )

    else:

        st.warning(
            "에어코리아 자료를 가져오지 못했습니다."
        )

else:

    st.info(
        "미세먼지를 표시하려면 에어코리아 API 키를 "
        "Streamlit Secrets에 airkorea_api로 추가해주세요."
    )


# ==========================================
# 21. 옷차림 추천
# ==========================================

st.markdown("## 👕 TODAY OUTFIT")

outfit = recommend_outfit(
    float(current_temp)
)

st.markdown(
    f"""
    <div class="outfit-card">
        <div style="font-size:20px;font-weight:800;color:#243B5A;">
            오늘의 옷차림 추천
        </div>
        <div style="font-size:17px;color:#52647A;margin-top:15px;">
            {outfit}
        </div>
        <div style="font-size:12px;color:#8996A8;margin-top:12px;">
            현재 기온을 기준으로 한 참고 추천입니다.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 22. 3일 예보 카드
# ==========================================

st.markdown("## 📅 3-DAY FORECAST")

st.caption(
    "오늘부터 3일간 아침·정오·저녁의 날씨를 확인하세요."
)

periods = [
    ("아침", 9),
    ("정오", 12),
    ("저녁", 18)
]

for day_offset in range(3):

    target_date = (
        current_time.date()
        + timedelta(days=day_offset)
    )

    date_key = target_date.strftime("%Y%m%d")

    day_rows = [
        row for row in forecast_rows
        if row["datetime"].strftime("%Y%m%d") == date_key
    ]

    if not day_rows:

        st.warning(
            f"{target_date.strftime('%m월 %d일')} 예보가 없습니다."
        )

        continue

    temps = [
        float(row["values"]["TMP"])
        for row in day_rows
        if row["values"].get("TMP") is not None
    ]

    if temps:

        day_min = min(temps)
        day_max = max(temps)

        st.markdown(
            f"### {target_date.strftime('%m월 %d일')} "
            f"| 최저 {day_min:.1f}°C · 최고 {day_max:.1f}°C"
        )

    else:

        st.markdown(
            f"### {target_date.strftime('%m월 %d일')}"
        )

    cols = st.columns(3)

    for col, (period_name, hour) in zip(cols, periods):

        with col:

            target_hour = datetime(
                target_date.year,
                target_date.month,
                target_date.day,
                hour,
                tzinfo=KST
            )

            candidates = [
                row for row in day_rows
                if row["datetime"].hour == hour
            ]

            if not candidates:

                st.markdown(
                    f"""
                    <div class="weather-card">
                        <div class="card-title">{period_name}</div>
                        <div class="card-icon">❔</div>
                        <div class="card-detail">
                            예보 자료 없음
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                continue

            # 해당 시간과 가장 가까운 자료 선택
            row = min(
                candidates,
                key=lambda x: abs(
                    (x["datetime"] - target_hour).total_seconds()
                )
            )

            values = row["values"]

            temp = values.get("TMP", "--")
            pop = values.get("POP", "--")
            pcp = rainfall_text(values.get("PCP"))

            sky = values.get("SKY", "1")
            pty = values.get("PTY", "0")

            weather_icon, weather_name = get_weather_icon(
                sky, pty
            )

            wind_speed = values.get("WSD", 0)
            humidity_value = values.get("REH", 50)

            feels_value = calculate_feels_like(
                temp,
                wind_speed,
                humidity_value
            )

            st.markdown(
                f"""
                <div class="weather-card">
                    <div class="card-title">
                        {period_name} · {hour:02d}:00
                    </div>
                    <div class="card-icon">
                        {weather_icon}
                    </div>
                    <div style="color:#718096;font-size:14px;">
                        {weather_name}
                    </div>
                    <div class="card-temp">
                        {float(temp):.1f}°C
                    </div>
                    <div class="card-detail">
                        🌧️ 강수확률 {pop}%<br>
                        💧 강수량 {pcp}<br>
                        🌡️ 체감온도 {feels_value:.1f}°C
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")


# ==========================================
# 23. 기온 변화 그래프
# ==========================================

st.markdown("## 📈 TEMPERATURE TREND")

chart_data = []

for row in forecast_rows:

    dt = row["datetime"]

    if (
        current_time.date()
        <= dt.date()
        <= current_time.date() + timedelta(days=2)
    ):

        temp = row["values"].get("TMP")

        if temp is not None:

            chart_data.append({
                "시간": dt.strftime("%m/%d %H시"),
                "기온": float(temp)
            })

if chart_data:

    chart_df = pd.DataFrame(chart_data)

    st.line_chart(
        chart_df.set_index("시간"),
        y="기온",
        use_container_width=True
    )

else:

    st.info("기온 그래프 데이터가 없습니다.")


# ==========================================
# 24. 하단
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#8996A8;font-size:13px;">
        WEATHER LAB · KOREA WEATHER DASHBOARD<br>
        DATA SOURCE : 기상청 · 한국환경공단 에어코리아<br>
        날씨 정보는 참고용으로 제공됩니다.
    </div>
    """,
    unsafe_allow_html=True
)
