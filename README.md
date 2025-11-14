# 🤖 Agent AI Tài chính Việt Nam

Agent AI thông minh sử dụng LangChain, Google Gemini và VnStock để trả lời các câu hỏi về thị trường chứng khoán Việt Nam.

## 📋 Tính năng

- ✅ Tra cứu thông tin doanh nghiệp (tổng quan, ban lãnh đạo, cổ đông lớn, công ty con)
- ✅ Truy xuất dữ liệu giá lịch sử (OHLCV)
- ✅ Tính toán chỉ số kỹ thuật: SMA (Simple Moving Average)
- ✅ Tính toán chỉ số kỹ thuật: RSI (Relative Strength Index)
- ✅ Xử lý ngày tháng thông minh ("10 ngày gần nhất", "tuần trước", v.v.)
- ✅ So sánh nhiều mã chứng khoán
- ✅ REST API với FastAPI

## 🛠️ Stack công nghệ

- **API Framework**: FastAPI
- **Agent Framework**: LangChain
- **LLM**: Google Gemini (gemini-1.5-pro)
- **Nguồn dữ liệu**: vnstock3
- **Phân tích dữ liệu**: Pandas, NumPy

## 📦 Cài đặt

### 1. Clone hoặc tạo project

```bash
cd d:\Codespace\vnstock_agent
```

### 2. Tạo môi trường ảo (khuyến nghị)

```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 3. Cài đặt dependencies

```powershell
pip install -r requirements.txt
```

### 4. Thiết lập Google API Key

Lấy API key từ [Google AI Studio](https://makersuite.google.com/app/apikey)

```powershell
# Windows PowerShell
$env:GOOGLE_API_KEY="your-google-api-key-here"
```

Hoặc tạo file `.env`:

```
GOOGLE_API_KEY=your-google-api-key-here
```

## 🚀 Chạy ứng dụng

### Khởi động Server

```powershell
# Thiết lập API key và chạy
$env:GOOGLE_API_KEY="your-google-api-key"
python -m uvicorn main:app --host 0.0.0.0 --port 9000 --reload
```

Server sẽ chạy tại: `http://localhost:9000`

**Swagger UI**: `http://localhost:9000/docs`

### Test với curl hoặc PowerShell

```powershell
# PowerShell
$body = @{ question = "Lấy dữ liệu OHLCV 10 ngày gần nhất HPG?" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:9000/ask" -Method POST -Body $body -ContentType "application/json"
```

## 📡 API Endpoints

### POST /ask

Gửi câu hỏi cho Agent

**Request:**
```json
{
  "question": "Thông tin về công ty VCB?"
}
```

**Response:**
```json
{
  "answer": "Ngân hàng TMCP Ngoại thương Việt Nam (Vietcombank)..."
}
```

### GET /health

Kiểm tra trạng thái server

**Response:**
```json
{
  "status": "healthy",
  "agent": "ready",
  "tools": ["get_company_info", "get_historical_stock_data", "calculate_sma", "calculate_rsi"]
}
```

## 🧪 Chạy Tests

```powershell
# Đảm bảo server đang chạy ở terminal khác
python test_agent_full.py
```

Script test sẽ:
- Đọc câu hỏi từ `test_questions.json`
- Gọi API `/ask` cho mỗi câu hỏi
- Hiển thị kết quả và thời gian xử lý
- Lưu kết quả vào file JSON

## 📝 Cấu trúc Project

```
vnstock_agent/
├── tools.py              # Định nghĩa 4 tools (get_company_info, get_historical_stock_data, calculate_sma, calculate_rsi)
├── agent_new.py          # Khởi tạo LLM, System Prompt và AgentExecutor
├── main_new.py           # FastAPI server với endpoint /ask
├── test_questions.json   # Danh sách câu hỏi test
├── test_agent_full.py    # Script test tự động
├── requirements.txt      # Dependencies
└── README.md            # File này
```

## 💡 Ví dụ sử dụng

### Câu hỏi về thông tin công ty

```
Q: "Thông tin về công ty VCB?"
A: Agent sẽ gọi get_company_info("VCB") và tổng hợp thông tin
```

### Câu hỏi về giá lịch sử

```
Q: "Giá HPG trong 10 ngày gần nhất?"
A: Agent tự tính start_date và gọi get_historical_stock_data("HPG", start_date, today)
```

### Câu hỏi về chỉ số kỹ thuật

```
Q: "Tính SMA 20 của FPT trong 3 tháng gần đây?"
A: Agent tính toán thời gian và gọi calculate_sma("FPT", start_date, today, 20)
```

### So sánh nhiều mã

```
Q: "So sánh HPG và VIC?"
A: Agent gọi get_company_info cho cả 2 mã và tổng hợp so sánh
```

## 🔧 Troubleshooting

### Lỗi import vnstock3

```powershell
pip uninstall vnstock
pip install vnstock3
```

### Lỗi Google API Key

Đảm bảo đã thiết lập `GOOGLE_API_KEY` trong môi trường:

```powershell
$env:GOOGLE_API_KEY="your-api-key"
echo $env:GOOGLE_API_KEY
```

### Server không khởi động

Kiểm tra port 9000 có bị chiếm không:

```powershell
netstat -ano | findstr :9000
```

## 📚 Tài liệu tham khảo

- [LangChain Documentation](https://python.langchain.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [VnStock Documentation](https://vnstock.site/)
- [Google Gemini API](https://ai.google.dev/)

## 🤝 Đóng góp

Mọi đóng góp đều được hoan nghênh! Hãy tạo issue hoặc pull request.

## 📄 License

MIT License

---

**Lưu ý**: Đây là công cụ phân tích dữ liệu, không phải lời khuyên đầu tư. Hãy thận trọng khi đưa ra quyết định tài chính.
