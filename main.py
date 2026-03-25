import json
from openai import OpenAI
from loguru import logger
import sys

from helpers.config import env
from tools.get_weather import _get_weather
from prompts.prompts import llm_prompt

# Lấy cấu hình từ env
model = env["llm"]["model"]
api_key = env["llm"]["api_key"]
base_url = env["llm"]["base_url"]

client = OpenAI(
    api_key=api_key,
    base_url=base_url
)

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Lấy thông tin thời tiết hiện tại của một thành phố",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "Tên thành phố, ví dụ: Hanoi, Ho Chi Minh"
                    },
                },
                "required": ["location"]
            },
        },
    }
]

def get_input(prompt):
    sys.stdout.write(prompt)
    sys.stdout.flush()
    # Đọc trực tiếp từ buffer dưới dạng byte để tránh crash
    line = sys.stdin.buffer.readline()
    # Giải mã với errors='ignore' để bỏ qua các byte rác như 0xc6
    return line.decode('utf-8', errors='ignore').strip()

def chat():
    messages = [{"role": "system", "content": llm_prompt["system_prompt"]}]
    
    while True:
        # user_input = input("\nBạn: ")
        user_input = get_input("\nBạn: ")
        if user_input.lower() in ["exit", "quit"]: 
            break
        
        messages.append({"role": "user", "content": user_input})
        
        # --- BẮN REQUEST LẦN 1 ---
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools
        )
        
        response_message = response.choices[0].message
        # logger.debug(f"Response message: {response_message}")
        
        # --- XỬ LÝ TOOL CALL ---
        if response_message.tool_calls:
            messages.append(response_message)
            
            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                
                if function_name == "get_weather":
                    # Parse argument từ chuỗi JSON
                    args = json.loads(tool_call.function.arguments)
                    location = args.get("location")
                    
                    # 2. Gọi hàm lấy thời tiết thực tế
                    result_obj = _get_weather(location=location)
                    
                    # 3. Chuyển đổi kết quả thành chuỗi văn bản (String)
                    if result_obj is None:
                        result_str = json.dumps({"error": "Không thể kết nối dịch vụ thời tiết."}, ensure_ascii=False)
                    elif hasattr(result_obj, "model_dump_json"):
                        # Dành cho Pydantic v2
                        result_str = result_obj.model_dump_json()
                    else:
                        # Fallback nếu là dict hoặc các kiểu khác
                        result_str = json.dumps(result_obj, ensure_ascii=False)
                    # logger.debug(f"result_str: {result_str}")
                    # 4. Lưu kết quả của tool vào lịch sử
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": result_str,
                    })
            
            # --- BẮN REQUEST LẦN 2: Để LLM tổng hợp câu trả lời ---
            second_response = client.chat.completions.create(
                model=model,
                messages=messages
            )
            
            final_content = second_response.choices[0].message.content
            if final_content:
                print(f"AI: {final_content}")
                messages.append({"role": "assistant", "content": final_content})
            
        else:
            # Trường hợp trả lời bình thường (ngoài lề)
            final_content = response_message.content
            print(f"AI: {final_content}")
            messages.append({"role": "assistant", "content": final_content})

if __name__ == "__main__":
    chat()