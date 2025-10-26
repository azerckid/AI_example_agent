import os
import time
from datetime import datetime

from dotenv import load_dotenv
import google.generativeai as genai
from google.api_core import exceptions
import requests

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found")
genai.configure(api_key=api_key)

def get_current_time():
    """Get the current time"""
    return {"time": datetime.now().strftime("%H:%M:%S")}

def get_weather(city="Seoul"):
    """Get current weather for a city"""
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return {"error": "OpenWeather API key not found. Please set the OPENWEATHER_API_KEY environment variable."}
    
    # 입력 검증 강화
    if not city or not isinstance(city, str):
        return {"error": "유효하지 않은 도시명입니다."}
    
    # 도시명 길이 제한 (보안상 과도하게 긴 입력 방지)
    if len(city) > 100:
        return {"error": "도시명이 너무 깁니다. 100자 이하로 입력해주세요."}
    
    # 특수 문자 필터링 (SQL 인젝션 방지)
    import re
    if not re.match(r'^[a-zA-Z\s\-\.\']+$', city):
        return {"error": "도시명에는 영문자, 공백, 하이픈, 점, 작은따옴표만 사용할 수 있습니다."}
    
    try:
        # API 키를 URL에 직접 노출하지 않도록 주의
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=kr"
        response = requests.get(url, timeout=10)  # 타임아웃 추가
        
        # 응답에서 민감한 정보 제거 (디버깅 시)
        if response.status_code != 200:
            print(f"API 요청 실패: {response.status_code}")  # API 키는 로그에 노출되지 않음

        if response.status_code == 404:
            return {
                "error": "city_not_found",
                "city": city,
                "message": f"도시 '{city}'를 찾을 수 없습니다. 도시 이름의 영문 철자가 정확한지 확인해 보세요. (예: Seoul, New York)"
            }
        elif response.status_code == 401:
            return {"error": "API 키가 유효하지 않습니다. OPENWEATHER_API_KEY를 확인해주세요."}
        elif response.status_code == 429:
            return {"error": "API 호출 한도를 초과했습니다. 잠시 후 다시 시도해주세요."}
        
        response.raise_for_status()
        
        data = response.json()
        
        # 필수 데이터 검증
        required_fields = ["name", "main", "weather", "wind"]
        for field in required_fields:
            if field not in data:
                return {"error": f"날씨 데이터에 필수 정보가 누락되었습니다: {field}"}
        
        return {
            "city": data["name"],
            "temperature": f"{data['main']['temp']}°C",
            "description": data["weather"][0]["description"],
            "humidity": f"{data['main']['humidity']}%",
            "wind_speed": f"{data['wind']['speed']} m/s"
        }
        
    except requests.exceptions.Timeout:
        return {"error": "날씨 정보 요청 시간이 초과되었습니다. 네트워크 상태를 확인해주세요."}
    except requests.exceptions.ConnectionError:
        return {"error": "네트워크 연결에 실패했습니다. 인터넷 연결을 확인해주세요."}
    except requests.exceptions.HTTPError as http_err:
        return {"error": f"API 요청 오류가 발생했습니다: {http_err}"}
    except Exception as e:
        return {"error": f"날씨 정보를 가져오는 중 예상치 못한 오류가 발생했습니다: {str(e)}"}

model = genai.GenerativeModel("gemini-1.5-flash")

# Gemini Tools 정의 (상수로 변경)
TOOLS = [
    {
        "function_declarations": [
            {
                "name": "get_current_time",
                "description": "Get the current time",
                "parameters": {"type": "object", "properties": {}, "required": []},
            },
            {
                "name": "get_weather",
                "description": "Get current weather information for a city",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "City name (e.g., Seoul, New York, London)",
                        }
                    },
                    "required": ["city"],
                },
            },
        ]
    }
]

# 사용 가능한 함수 매핑
AVAILABLE_FUNCTIONS = {
    "get_current_time": get_current_time,
    "get_weather": get_weather,
}

def format_message(role, content, content_type="text"):
    """메시지 형식을 표준화하는 함수"""
    if content_type == "text":
        return {"role": role, "parts": [{"text": content}]}
    elif content_type == "function_call":
        return {"role": role, "parts": [{"function_call": content}]}
    elif content_type == "function_response":
        return {"role": role, "parts": [{"function_response": content}]}
    else:
        return {"role": role, "parts": [{"text": str(content)}]}

def validate_messages(messages):
    """메시지 형식의 유효성을 검사하는 함수"""
    if not isinstance(messages, list):
        return False
    
    for msg in messages:
        if not isinstance(msg, dict) or "role" not in msg or "parts" not in msg:
            return False
        if not isinstance(msg["parts"], list):
            return False
    
    return True

def call_ai(messages_history):
    """AI와 대화하고 필요한 경우 함수를 호출하는 함수"""
    try:
        # 1. 모델을 호출하여 응답(텍스트 또는 함수 호출)을 받습니다.
        response = model.generate_content(
            messages_history, 
            tools=TOOLS, 
            tool_config={'function_calling_config': 'auto'}
        )
        
        if not response.candidates:
            return "AI 응답을 생성할 수 없습니다."
            
        response_part = response.candidates[0].content.parts[0]
        
        if hasattr(response_part, 'function_call') and response_part.function_call:
            # 2. 모델이 함수 호출을 요청했습니다.
            function_call = response_part.function_call
            function_name = function_call.name
            args = {key: value for key, value in function_call.args.items()}
            
            # 3. 함수 호출 요청을 대화 기록에 추가
            messages_history.append({
                "role": "model", 
                "parts": [{"function_call": {"name": function_name, "args": args}}]
            })
            
            if function_name in AVAILABLE_FUNCTIONS:
                try:
                    # 4. 함수 실행
                    function_to_call = AVAILABLE_FUNCTIONS[function_name]
                    result = function_to_call(**args)

                    # 5. 함수 결과를 대화 기록에 추가
                    messages_history.append({
                        "role": "function", 
                        "parts": [{"function_response": {"name": function_name, "response": result}}]
                    })

                    # 6. 함수 실행 결과를 바탕으로 자연어 응답 생성
                    final_response = model.generate_content(messages_history)
                    return final_response.text if final_response.text else "함수 실행이 완료되었습니다."
                    
                except Exception as func_error:
                    error_msg = f"함수 '{function_name}' 실행 중 오류 발생: {str(func_error)}"
                    messages_history.append({
                        "role": "function", 
                        "parts": [{"function_response": {"name": function_name, "response": {"error": error_msg}}}]
                    })
                    return error_msg
            else:
                return f"지원하지 않는 함수 '{function_name}'입니다."
        else:
            # 모델이 직접 텍스트로 답변
            return response_part.text if hasattr(response_part, 'text') else "AI 응답을 생성할 수 없습니다."

    except exceptions.ResourceExhausted:
        return "API 할당량이 초과되었습니다. 잠시 후 다시 시도해주세요."
    except exceptions.InvalidArgument as e:
        return f"잘못된 요청입니다: {str(e)}"
    except Exception as e:
        return f"AI 응답 생성 중 오류가 발생했습니다: {str(e)}"

def main():
    """메인 채팅 루프"""
    messages = []
    
    print("=== Gemini AI 채팅 시작 ===")
    print("종료하려면 'quit', 'exit', '종료'를 입력하세요.")
    print("지원 기능: 시간 확인, 날씨 정보")
    print("-" * 50)
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # 입력 길이 제한 (DoS 공격 방지)
            if len(user_input) > 1000:
                print("입력이 너무 깁니다. 1000자 이하로 입력해주세요.")
                continue
                
            if user_input.lower() in ["quit", "exit", "종료"]:
                print("채팅을 종료합니다. 안녕히 가세요!")
                break
            
            # 사용자 메시지 추가
            user_message = format_message("user", user_input)
            messages.append(user_message)
            
            # AI 응답 생성
            ai_response = call_ai(messages)
            print(f"AI: {ai_response}")
            
            # AI 응답을 메시지에 추가
            ai_message = format_message("model", ai_response)
            messages.append(ai_message)
            
            # API 할당량 제한을 위한 지연
            time.sleep(1)
            
        except KeyboardInterrupt:
            print("\n\n채팅이 중단되었습니다.")
            break
        except Exception as e:
            print(f"오류가 발생했습니다: {str(e)}")
            continue

if __name__ == "__main__":
    main()
