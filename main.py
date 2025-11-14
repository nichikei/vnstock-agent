"""
FastAPI Server cho Agent AI Tài chính Việt Nam
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agent import agent_executor
import logging

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Khởi tạo FastAPI app
app = FastAPI(
    title="VnStock AI Agent API",
    description="Agent AI trả lời câu hỏi về thị trường chứng khoán Việt Nam",
    version="1.0.0"
)

# Model cho request
class QuestionRequest(BaseModel):
    question: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "Thông tin về công ty VCB?"
            }
        }

# Model cho response
class AnswerResponse(BaseModel):
    answer: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "Ngân hàng TMCP Ngoại thương Việt Nam (Vietcombank)..."
            }
        }

@app.get("/")
async def root():
    """
    Health check endpoint
    """
    return {
        "status": "ok",
        "message": "VnStock AI Agent API đang hoạt động",
        "version": "1.0.0"
    }

def clean_agent_response(text: str) -> str:
    """
    Loại bỏ thought process và output không mong muốn từ câu trả lời của agent
    """
    import re
    
    # Nếu text rỗng hoặc None, trả về ngay
    if not text or not text.strip():
        return text
    
    # Loại bỏ toàn bộ phần thought process nếu có
    # Pattern: từ đầu text đến khi gặp câu trả lời thực (bảng hoặc text tiếng Việt)
    if re.search(r'(?i)\b(thought|I need to|I have already)\b', text):
        # Tìm vị trí bắt đầu của phần trả lời thực (bảng markdown hoặc text tiếng Việt)
        # Ưu tiên tìm bảng markdown trước
        table_match = re.search(r'\|[^\n]+\|', text)
        # Hoặc tìm câu tiếng Việt bắt đầu (Dưới đây, Chi tiết, Tổng, Danh sách, Phùng, v.v.)
        vn_text_match = re.search(r'(Dưới đây|Chi tiết|Tổng|Danh sách|Phùng|Nguyễn|Lỗi:)', text, re.IGNORECASE)
        
        if table_match or vn_text_match:
            # Lấy vị trí bắt đầu sớm nhất
            start_pos = float('inf')
            if table_match:
                start_pos = min(start_pos, table_match.start())
            if vn_text_match:
                start_pos = min(start_pos, vn_text_match.start())
            
            # Chỉ giữ lại phần từ start_pos trở đi
            text = text[int(start_pos):].strip()
    
    # Xóa các dòng trống thừa
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()

@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Endpoint chính để hỏi Agent
    
    Args:
        request: QuestionRequest chứa câu hỏi
        
    Returns:
        AnswerResponse chứa câu trả lời
    """
    try:
        logger.info(f"Nhận câu hỏi: {request.question}")
        
        # Gọi agent để xử lý (LangGraph trả về khác format)
        result = agent_executor.invoke({"messages": [("user", request.question)]})
        
        # Lấy câu trả lời từ messages cuối cùng
        messages = result.get("messages", [])
        if messages:
            last_message = messages[-1]
            # Đảm bảo answer là string
            if hasattr(last_message, 'content'):
                content = last_message.content
                # Nếu content là list, lấy text từ phần tử đầu tiên
                if isinstance(content, list) and len(content) > 0:
                    if isinstance(content[0], dict) and 'text' in content[0]:
                        answer = str(content[0]['text'])
                    else:
                        answer = str(content[0])
                else:
                    answer = str(content)
            else:
                answer = str(last_message)
            
            # Làm sạch câu trả lời để loại bỏ thought process
            answer = clean_agent_response(answer)
        else:
            answer = "Xin lỗi, tôi không thể trả lời câu hỏi này."
        
        logger.info(f"Trả lời: {answer[:100] if len(answer) > 100 else answer}...")
        
        return AnswerResponse(answer=answer)
        
    except Exception as e:
        logger.error(f"Lỗi khi xử lý câu hỏi: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Lỗi khi xử lý câu hỏi: {str(e)}"
        )

@app.get("/health")
async def health_check():
    """
    Health check endpoint chi tiết
    """
    return {
        "status": "healthy",
        "agent": "ready",
        "tools": ["get_company_info", "get_historical_stock_data", "calculate_sma", "calculate_rsi"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=9000)
