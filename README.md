# 🤖 AI Tài Chính Việt Nam - VNStock Agent

Agent AI trợ lý tài chính cho thị trường chứng khoán Việt Nam, sử dụng LangChain + Google Gemini.

## ⚡ Tính năng

- 📊 Truy vấn dữ liệu OHLCV lịch sử
- 🏢 Thông tin công ty (cổ đông, ban lãnh đạo, công ty con)
- 📈 Chỉ số kỹ thuật (SMA, RSI)
- 💬 Giao tiếp tự nhiên bằng tiếng Việt

## 🚀 Cài đặt & Chạy

```bash
# 1. Cài đặt dependencies
pip install -r requirements.txt

# 2. Tạo file .env với Google API Key
echo "GOOGLE_API_KEY=your_api_key_here" > .env

# 3. Chạy API server
python main.py
# Server chạy tại http://localhost:9000

# 4. Test agent
python test_agent.py
```

## 📝 Sử dụng

```python
import requests

response = requests.post(
    "http://localhost:9000/ask",
    json={"question": "Giá đóng cửa VCB 10 ngày gần nhất"}
)
print(response.json()["answer"])
```

## 🎯 Kết quả Test

**12/13 tests passed (92.3%)**

- ✅ Historical Data: 7/7
- ✅ Company Info: 4/4  
- ⚠️ Technical Indicators: 2/3 (RSI intraday bị giới hạn bởi VCI API)

---

**Tech Stack**: LangChain • Google Gemini 2.5-flash • VNStock3 • FastAPI
