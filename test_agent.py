"""
Script test cho Agent AI Tài chính Việt Nam
Đọc các câu hỏi từ test_questions.json và gọi API /ask
"""
import json
import requests
import time
from datetime import datetime

# Cấu hình API
API_BASE_URL = "http://localhost:9000"
ASK_ENDPOINT = f"{API_BASE_URL}/ask"

def load_test_questions(file_path="test_questions.json"):
    """Đọc danh sách câu hỏi test từ file JSON"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            questions = json.load(f)
        return questions
    except Exception as e:
        print(f"❌ Lỗi khi đọc file {file_path}: {e}")
        return []

def test_api_health():
    """Kiểm tra API có hoạt động không"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ API đang hoạt động bình thường")
            return True
        else:
            print(f"❌ API trả về status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Không thể kết nối đến API: {e}")
        print(f"💡 Hãy đảm bảo server đang chạy: python main.py hoặc uvicorn main:app --port 9000")
        return False

def ask_question(question, timeout=120):
    """Gọi API /ask với một câu hỏi"""
    try:
        payload = {"question": question}
        response = requests.post(ASK_ENDPOINT, json=payload, timeout=timeout)
        
        if response.status_code == 200:
            data = response.json()
            return data.get("answer", "Không có câu trả lời")
        else:
            return f"Lỗi API: {response.status_code} - {response.text}"
    except Exception as e:
        return f"Lỗi khi gọi API: {str(e)}"

def run_tests():
    """Chạy tất cả các test"""
    print("=" * 80)
    print("🚀 BẮT ĐẦU TEST AGENT AI TÀI CHÍNH VIỆT NAM")
    print("=" * 80)
    print(f"⏰ Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Kiểm tra API health
    if not test_api_health():
        return
    
    print()
    
    # Đọc danh sách câu hỏi
    questions = load_test_questions()
    if not questions:
        print("❌ Không có câu hỏi nào để test")
        return
    
    print(f"📋 Tìm thấy {len(questions)} câu hỏi test\n")
    
    # Chạy từng test
    results = []
    for i, item in enumerate(questions, 1):
        question_id = item.get("id", i)
        question = item.get("question", "")
        category = item.get("category", "unknown")
        description = item.get("description", "")
        
        print("-" * 80)
        print(f"📝 Test #{question_id}: {category}")
        print(f"❓ Câu hỏi: {question}")
        if description:
            print(f"📌 Mô tả: {description}")
        print()
        
        # Gọi API với timeout tùy theo loại câu hỏi
        start_time = time.time()
        # Tăng timeout cho technical indicator câu hỏi
        timeout = 300 if category == "technical_indicator" else 120
        answer = ask_question(question, timeout=timeout)
        elapsed_time = time.time() - start_time
        
        print(f"💬 Câu trả lời:")
        print(answer)
        print()
        print(f"⏱️  Thời gian xử lý: {elapsed_time:.2f}s")
        
        # Lưu kết quả
        results.append({
            "id": question_id,
            "question": question,
            "category": category,
            "answer": answer,
            "elapsed_time": elapsed_time,
            "status": "success" if not answer.startswith("Lỗi") else "error"
        })
        
        # Nghỉ một chút giữa các request
        if i < len(questions):
            time.sleep(2)
    
    # Tổng kết
    print()
    print("=" * 80)
    print("📊 KẾT QUẢ TEST")
    print("=" * 80)
    
    success_count = sum(1 for r in results if r["status"] == "success")
    error_count = len(results) - success_count
    total_time = sum(r["elapsed_time"] for r in results)
    
    print(f"✅ Thành công: {success_count}/{len(results)}")
    print(f"❌ Lỗi: {error_count}/{len(results)}")
    print(f"⏱️  Tổng thời gian: {total_time:.2f}s")
    print(f"⏱️  Trung bình: {total_time/len(results):.2f}s/câu hỏi")
    
    # Lưu kết quả ra file
    output_file = f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 Kết quả đã được lưu vào: {output_file}")
    print("=" * 80)

if __name__ == "__main__":
    run_tests()
