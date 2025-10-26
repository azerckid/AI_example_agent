# Gemini AI Chat Agent

Google Gemini AI를 활용한 대화형 채팅 에이전트입니다. 실시간 날씨 정보와 현재 시간을 제공하는 기능이 포함되어 있습니다.

## ✨ 주요 기능

- 🤖 **Gemini AI 대화**: Google의 최신 Gemini 1.5 Flash 모델 사용
- 🌤️ **실시간 날씨 정보**: OpenWeatherMap API를 통한 전 세계 날씨 조회
- ⏰ **현재 시간 확인**: 실시간 시간 정보 제공
- 🔧 **함수 호출**: AI가 자동으로 필요한 함수를 호출하여 정보 제공

## 🚀 시작하기

### 필수 요구사항

- Python 3.13+
- UV (패키지 관리자)
- Google Gemini API 키
- OpenWeatherMap API 키

### 설치

1. **저장소 클론**
   ```bash
   git clone <repository-url>
   cd example-agent
   ```

2. **의존성 설치**
   ```bash
   uv sync
   ```

3. **환경 변수 설정**
   
   `.env` 파일을 생성하고 다음 내용을 추가하세요:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   OPENWEATHER_API_KEY=your_openweather_api_key_here
   ```

### API 키 발급

#### Google Gemini API 키
1. [Google AI Studio](https://makersuite.google.com/app/apikey) 방문
2. "Create API Key" 클릭
3. 생성된 API 키를 `.env` 파일에 추가

#### OpenWeatherMap API 키
1. [OpenWeatherMap](https://openweathermap.org/api) 방문
2. 무료 계정 생성
3. API 키를 `.env` 파일에 추가

## 🎯 사용법

### 기본 실행
```bash
python main.py
```

### 대화 예시
```
=== Gemini AI 채팅 시작 ===
종료하려면 'quit', 'exit', '종료'를 입력하세요.
지원 기능: 시간 확인, 날씨 정보
--------------------------------------------------
You: 현재 시간이 뭐야?
AI: 현재 시간은 14:30:25입니다.

You: 서울 날씨 어때?
AI: Seoul의 현재 날씨: 22°C, 맑음, 습도 65%, 풍속 3.2 m/s

You: New York weather
AI: New York의 현재 날씨: 15°C, 흐림, 습도 78%, 풍속 5.1 m/s
```

## 🛠️ 프로젝트 구조

```
example-agent/
├── main.py              # 메인 채팅 애플리케이션
├── pyproject.toml       # 프로젝트 설정 및 의존성
├── uv.lock             # 의존성 잠금 파일
├── .env                # 환경 변수 (Git에서 제외)
├── .gitignore          # Git 무시 파일 목록
└── README.md           # 프로젝트 문서
```

## 📦 주요 의존성

- `google-generativeai`: Google Gemini AI API
- `python-dotenv`: 환경 변수 관리
- `requests`: HTTP 요청 처리
- `ipywidgets`: Jupyter 노트북 위젯 (개발용)

## 🔧 개발

### 개발 환경 설정
```bash
# 개발 의존성 설치
uv sync --group dev

# Jupyter 노트북 실행
jupyter notebook
```

### 코드 품질 도구
```bash
# 린팅
ruff check .

# 포맷팅
ruff format .
```

## 🌍 지원하는 기능

### 날씨 정보
- **지원 도시**: 전 세계 모든 도시
- **언어**: 한국어, 영어 도시명 모두 지원
- **정보**: 온도, 날씨 상태, 습도, 풍속

### 시간 정보
- **형식**: HH:MM:SS
- **지역**: 시스템 시간 기준

## 🚨 문제 해결

### 일반적인 오류

1. **API 키 오류**
   ```
   GEMINI_API_KEY not found
   ```
   → `.env` 파일에 올바른 API 키가 설정되었는지 확인

2. **날씨 정보 오류**
   ```
   도시 'InvalidCity'를 찾을 수 없습니다
   ```
   → 도시명의 영문 철자를 확인하세요

3. **네트워크 오류**
   ```
   네트워크 연결에 실패했습니다
   ```
   → 인터넷 연결 상태를 확인하세요

### 디버깅

환경 변수가 제대로 로드되었는지 확인:
```python
import os
from dotenv import load_dotenv

load_dotenv()
print(f"Gemini API Key: {'설정됨' if os.getenv('GEMINI_API_KEY') else '설정되지 않음'}")
print(f"Weather API Key: {'설정됨' if os.getenv('OPENWEATHER_API_KEY') else '설정되지 않음'}")
```

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 지원

문제가 발생하거나 질문이 있으시면 이슈를 생성해주세요.

---

**주의**: API 키는 절대 공개하지 마세요. `.env` 파일은 Git에 커밋되지 않도록 설정되어 있습니다.
