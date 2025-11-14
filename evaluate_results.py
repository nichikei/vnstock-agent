"""
Script đánh giá kết quả test của Agent AI Tài chính Việt Nam
So sánh câu trả lời với expected answers và tính điểm độ chính xác
"""
import json
import re
from typing import Dict, List, Tuple
from datetime import datetime

def extract_numbers(text: str) -> List[float]:
    """Trích xuất tất cả các số từ text"""
    # Loại bỏ dấu phẩy trong số
    text = text.replace(',', '')
    # Tìm tất cả các số (bao gồm số thập phân)
    numbers = re.findall(r'-?\d+\.?\d*', text)
    return [float(n) for n in numbers if n]

def extract_names(text: str) -> List[str]:
    """Trích xuất danh sách tên từ text"""
    # Tách theo dấu phẩy hoặc xuống dòng
    names = re.split(r'[,\n]', text)
    # Loại bỏ khoảng trắng và các ký tự đặc biệt
    names = [name.strip() for name in names if name.strip()]
    # Loại bỏ các dòng không phải tên (số, date, v.v.)
    names = [name for name in names if not re.match(r'^\d+', name) and len(name) > 2]
    return names

def compare_numbers(actual: str, expected: str, tolerance: float = 0.01) -> Tuple[bool, float]:
    """
    So sánh số liệu giữa actual và expected
    Returns: (is_match, similarity_score)
    """
    actual_nums = extract_numbers(actual)
    expected_nums = extract_numbers(expected)
    
    if not expected_nums:
        return True, 1.0  # Nếu không có số expected, coi như đúng
    
    if not actual_nums:
        return False, 0.0  # Nếu không có số actual nhưng có expected, sai
    
    # So sánh từng số
    matches = 0
    total = len(expected_nums)
    
    for exp_num in expected_nums:
        # Tìm số gần nhất trong actual
        closest = min(actual_nums, key=lambda x: abs(x - exp_num))
        # Kiểm tra xem có trong tolerance không
        if abs(closest - exp_num) / max(abs(exp_num), 1) <= tolerance:
            matches += 1
    
    similarity = matches / total if total > 0 else 0.0
    return similarity >= 0.8, similarity

def compare_names(actual: str, expected: str) -> Tuple[bool, float]:
    """
    So sánh danh sách tên
    Returns: (is_match, similarity_score)
    """
    actual_names = set(extract_names(actual))
    expected_names = set(extract_names(expected))
    
    if not expected_names:
        return True, 1.0
    
    if not actual_names:
        return False, 0.0
    
    # Tính Jaccard similarity
    intersection = len(actual_names & expected_names)
    union = len(actual_names | expected_names)
    
    similarity = intersection / union if union > 0 else 0.0
    return similarity >= 0.7, similarity

def compare_text(actual: str, expected: str) -> Tuple[bool, float]:
    """
    So sánh text tổng quát
    Returns: (is_match, similarity_score)
    """
    # Chuẩn hóa text
    actual_clean = actual.lower().strip()
    expected_clean = expected.lower().strip()
    
    # Nếu expected nằm trong actual (hoặc ngược lại), coi như đúng
    if expected_clean in actual_clean or actual_clean in expected_clean:
        return True, 1.0
    
    # Tính word overlap
    actual_words = set(actual_clean.split())
    expected_words = set(expected_clean.split())
    
    if not expected_words:
        return True, 1.0
    
    overlap = len(actual_words & expected_words)
    similarity = overlap / len(expected_words)
    
    return similarity >= 0.6, similarity

def evaluate_answer(question_id: int, category: str, actual: str, expected: str) -> Dict:
    """
    Đánh giá một câu trả lời
    """
    # Kiểm tra lỗi
    if actual.startswith("Lỗi") or actual.startswith("Xin lỗi") or actual.startswith("Rất tiếc"):
        return {
            "question_id": question_id,
            "category": category,
            "is_correct": False,
            "similarity": 0.0,
            "reason": "Agent trả về lỗi"
        }
    
    # Phân loại theo category và so sánh
    if category in ["historical_data", "calculation", "comparison", "technical_indicator"]:
        is_match, similarity = compare_numbers(actual, expected)
        method = "numbers"
    elif category == "company_info" and ("tên" in expected.lower() or "danh sách" in expected.lower()):
        is_match, similarity = compare_names(actual, expected)
        method = "names"
    else:
        is_match, similarity = compare_text(actual, expected)
        method = "text"
    
    return {
        "question_id": question_id,
        "category": category,
        "is_correct": is_match,
        "similarity": similarity,
        "method": method,
        "reason": f"So sánh bằng {method}, độ tương đồng: {similarity:.2%}"
    }

def load_test_results(file_path: str) -> List[Dict]:
    """Đọc kết quả test từ file JSON"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Lỗi khi đọc file {file_path}: {e}")
        return []

def load_expected_answers(file_path: str = "expected_answers.json") -> Dict[int, str]:
    """Đọc expected answers từ file JSON"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return {item["id"]: item["expected_answer"] for item in data}
    except Exception as e:
        print(f"⚠️  Không tìm thấy file expected_answers.json, bỏ qua đánh giá: {e}")
        return {}

def evaluate_results(results_file: str):
    """Đánh giá toàn bộ kết quả test"""
    print("=" * 80)
    print("📊 ĐÁNH GIÁ KẾT QUẢ TEST")
    print("=" * 80)
    
    # Load test results
    results = load_test_results(results_file)
    if not results:
        print("❌ Không có kết quả test nào để đánh giá")
        return
    
    # Load expected answers
    expected_answers = load_expected_answers()
    if not expected_answers:
        print("⚠️  Không có expected answers để so sánh")
        print("💡 Tạo file expected_answers.json với format:")
        print('[{"id": 1, "expected_answer": "..."}, ...]')
        return
    
    print(f"📋 Tổng số câu hỏi: {len(results)}")
    print(f"📝 Số câu có expected answer: {len(expected_answers)}")
    print()
    
    # Đánh giá từng câu
    evaluations = []
    for result in results:
        qid = result.get("id")
        if qid not in expected_answers:
            continue
        
        category = result.get("category", "unknown")
        actual = result.get("answer", "")
        expected = expected_answers[qid]
        
        eval_result = evaluate_answer(qid, category, actual, expected)
        evaluations.append(eval_result)
        
        # In kết quả chi tiết
        status = "✅" if eval_result["is_correct"] else "❌"
        print(f"{status} Câu {qid} ({category}): {eval_result['reason']}")
    
    # Tổng kết
    print()
    print("=" * 80)
    print("📈 TỔNG KẾT")
    print("=" * 80)
    
    total = len(evaluations)
    if total == 0:
        print("❌ Không có câu nào được đánh giá")
        return
    
    correct = sum(1 for e in evaluations if e["is_correct"])
    avg_similarity = sum(e["similarity"] for e in evaluations) / total
    
    print(f"✅ Số câu đúng: {correct}/{total} ({correct/total*100:.1f}%)")
    print(f"📊 Độ tương đồng trung bình: {avg_similarity:.1%}")
    print()
    
    # Thống kê theo category
    print("📋 Thống kê theo category:")
    categories = {}
    for eval_result in evaluations:
        cat = eval_result["category"]
        if cat not in categories:
            categories[cat] = {"total": 0, "correct": 0, "similarity": 0}
        categories[cat]["total"] += 1
        if eval_result["is_correct"]:
            categories[cat]["correct"] += 1
        categories[cat]["similarity"] += eval_result["similarity"]
    
    for cat, stats in categories.items():
        accuracy = stats["correct"] / stats["total"] * 100
        avg_sim = stats["similarity"] / stats["total"]
        print(f"  - {cat}: {stats['correct']}/{stats['total']} ({accuracy:.1f}%), độ tương đồng: {avg_sim:.1%}")
    
    # Lưu kết quả đánh giá
    output_file = f"evaluation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    evaluation_summary = {
        "timestamp": datetime.now().isoformat(),
        "total_questions": total,
        "correct_answers": correct,
        "accuracy": correct / total,
        "average_similarity": avg_similarity,
        "category_stats": categories,
        "detailed_results": evaluations
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(evaluation_summary, f, ensure_ascii=False, indent=2)
    
    print()
    print(f"💾 Kết quả đánh giá đã được lưu vào: {output_file}")
    print("=" * 80)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python evaluate_results.py <test_results_file.json>")
        print("Ví dụ: python evaluate_results.py test_results_20251114_115917.json")
        sys.exit(1)
    
    results_file = sys.argv[1]
    evaluate_results(results_file)
