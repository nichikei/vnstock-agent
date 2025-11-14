"""
Tools for VnStock Agent using LangChain
"""
import pandas as pd
import json
import time
from vnstock3 import Vnstock
from vnstock import Company
from langchain_core.tools import tool
from datetime import datetime, timedelta
import numpy as np


@tool
def get_company_info(ticker: str) -> str:
    """
    Lấy thông tin tổng quan về một công ty dựa trên mã chứng khoán (ticker) của nó.
    Sử dụng tool này khi người dùng hỏi về thông tin cơ bản, hồ sơ công ty, 
    hoặc ngành nghề kinh doanh.
    KHÔNG dùng tool này để lấy thông tin cổ đông, ban lãnh đạo, công ty con.
    
    Args:
        ticker: Mã chứng khoán (ví dụ: 'VCB', 'HPG', 'FPT')
    
    Returns:
        Chuỗi JSON chứa thông tin công ty
    """
    try:
        time.sleep(0.5)  # Delay tránh rate limit
        stock = Vnstock().stock(symbol=ticker.upper(), source='TCBS')
        
        # Lấy thông tin công ty (TCBS chỉ có overview và profile)
        overview = stock.company.overview()
        profile = stock.company.profile()
        
        # Gộp tất cả thông tin lại
        result = {
            "ticker": ticker.upper(),
            "overview": overview.to_dict(orient='records') if isinstance(overview, pd.DataFrame) and not overview.empty else "Không có dữ liệu",
            "profile": profile.to_dict(orient='records') if isinstance(profile, pd.DataFrame) and not profile.empty else "Không có dữ liệu"
        }
        
        return json.dumps(result, ensure_ascii=False)
        
    except Exception as e:
        return f"Lỗi khi truy xuất thông tin công ty {ticker}: {str(e)}"


@tool
def get_company_shareholders(ticker: str) -> str:
    """
    Lấy danh sách cổ đông lớn của một công ty theo mã chứng khoán (ticker).
    Sử dụng tool này KHI VÀ CHỈ KHI người dùng hỏi về cổ đông, danh sách cổ đông lớn.
    
    Args:
        ticker: Mã chứng khoán (ví dụ: 'VCB', 'HPG', 'FPT')
    
    Returns:
        Bảng markdown chứa danh sách cổ đông lớn
    """
    try:
        time.sleep(0.5)  # Delay tránh rate limit
        # BẮT BUỘC DÙNG source='VCI'
        company = Company(symbol=ticker.upper(), source='VCI')
        df = company.shareholders()
        
        if df is None or df.empty:
            return f"Không tìm thấy thông tin cổ đông cho mã {ticker}."
        
        return df.to_markdown(index=False)
        
    except Exception as e:
        return f"Lỗi khi truy xuất thông tin cổ đông {ticker}: {str(e)}"


@tool
def get_company_management(ticker: str) -> str:
    """
    Lấy danh sách ban lãnh đạo đang làm việc của một công ty theo mã chứng khoán (ticker).
    Sử dụng tool này KHI VÀ CHỈ KHI người dùng hỏi về ban lãnh đạo, lãnh đạo công ty.
    
    Args:
        ticker: Mã chứng khoán (ví dụ: 'VCB', 'HPG', 'FPT')
    
    Returns:
        Bảng markdown chứa danh sách ban lãnh đạo
    """
    try:
        time.sleep(0.5)  # Delay tránh rate limit
        # BẮT BUỘC DÙNG source='VCI'
        company = Company(symbol=ticker.upper(), source='VCI')
        # Lọc theo 'working' như yêu cầu
        df = company.officers(filter_by='working')
        
        if df is None or df.empty:
            return f"Không tìm thấy thông tin ban lãnh đạo cho mã {ticker}."
        
        return df.to_markdown(index=False)
        
    except Exception as e:
        return f"Lỗi khi truy xuất thông tin ban lãnh đạo {ticker}: {str(e)}"


@tool
def get_company_subsidiaries(ticker: str) -> str:
    """
    Lấy danh sách các công ty con và công ty liên kết của một công ty theo mã chứng khoán (ticker).
    Sử dụng tool này KHI VÀ CHỈ KHI người dùng hỏi về công ty con, công ty liên kết.
    
    Args:
        ticker: Mã chứng khoán (ví dụ: 'VCB', 'HPG', 'FPT')
    
    Returns:
        Bảng markdown chứa danh sách công ty con và công ty liên kết
    """
    try:
        time.sleep(0.5)  # Delay tránh rate limit
        # BẮT BUỘC DÙNG source='VCI'
        company = Company(symbol=ticker.upper(), source='VCI')
        df = company.subsidiaries()
        
        if df is None or df.empty:
            return f"Không tìm thấy thông tin công ty con cho mã {ticker}."
        
        return df.to_markdown(index=False)
        
    except Exception as e:
        return f"Lỗi khi truy xuất thông tin công ty con {ticker}: {str(e)}"


@tool
def get_historical_stock_data(ticker: str, start_date: str, end_date: str, resolution: str = '1D') -> str:
    """
    Truy xuất dữ liệu giá lịch sử (OHLCV - Mở, Cao, Thấp, Đóng, Khối lượng) 
    cho một mã chứng khoán (ticker) trong một khoảng thời gian cụ thể.
    Định dạng ngày phải là YYYY-MM-DD.
    
    Args:
        ticker: Mã chứng khoán (ví dụ: 'VCB', 'HPG', 'FPT')
        start_date: Ngày bắt đầu định dạng YYYY-MM-DD
        end_date: Ngày kết thúc định dạng YYYY-MM-DD
        resolution: Khung thời gian - '1D' (ngày), '1' (phút). Mặc định: '1D'
    
    Returns:
        Chuỗi JSON chứa dữ liệu giá lịch sử
    """
    try:
        time.sleep(0.5)  # Delay tránh rate limit
        stock = Vnstock().stock(symbol=ticker.upper(), source='TCBS')
        
        # Xác định interval dựa trên resolution
        if resolution.upper() in ['1M', '1']:
            interval = '1'  # 1 phút
        else:
            interval = '1D'  # 1 ngày (mặc định)
        
        df = stock.quote.history(start=start_date, end=end_date, interval=interval)
        
        if df is None or df.empty:
            return f"Không tìm thấy dữ liệu lịch sử cho mã {ticker} từ {start_date} đến {end_date}."
        
        # LUÔN LUÔN NHÂN 1000 CHO TẤT CẢ MÃ CỔ PHIẾU
        cols_to_scale = ['open', 'high', 'low', 'close']
        for col in cols_to_scale:
            if col in df.columns:
                df[col] = df[col] * 1000
        
        # Chỉ trả về các cột cần thiết
        cols_to_show = ['time', 'open', 'high', 'low', 'close', 'volume']
        # Lọc các cột có trong df
        final_cols = [col for col in cols_to_show if col in df.columns]
        final_df = df[final_cols].copy()
        
        # Format số với dấu phẩy trước khi convert to markdown
        for col in ['open', 'high', 'low', 'close', 'volume']:
            if col in final_df.columns:
                final_df[col] = final_df[col].apply(lambda x: f"{x:,.0f}" if pd.notna(x) else "")
        
        # Trả về BẢNG MARKDOWN
        return final_df.to_markdown(index=False)
        
    except Exception as e:
        return f"Lỗi khi truy xuất dữ liệu lịch sử {ticker}: {str(e)}"


@tool
def calculate_sma(ticker: str, start_date: str, end_date: str, window_size: int = 20, resolution: str = '1D') -> str:
    """
    Tính toán chỉ số Simple Moving Average (SMA) cho một mã chứng khoán (ticker)
    dựa trên giá đóng cửa, trong một khoảng thời gian và 'window_size' (số ngày/phút) cụ thể.
    
    Args:
        ticker: Mã chứng khoán (ví dụ: 'VCB', 'HPG', 'FPT')
        start_date: Ngày bắt đầu định dạng YYYY-MM-DD
        end_date: Ngày kết thúc định dạng YYYY-MM-DD
        window_size: Kích thước cửa sổ SMA (mặc định: 20)
        resolution: Khung thời gian - '1D' (ngày), '1' (phút). Mặc định: '1D'
    
    Returns:
        Chuỗi JSON chứa dữ liệu SMA
    """
    try:
        time.sleep(0.5)  # Delay tránh rate limit
        stock = Vnstock().stock(symbol=ticker.upper(), source='TCBS')
        
        # Xác định interval dựa trên resolution
        if resolution.upper() in ['1M', '1']:
            interval = '1'  # 1 phút
        else:
            interval = '1D'  # 1 ngày (mặc định)
        
        df = stock.quote.history(start=start_date, end=end_date, interval=interval)
        
        if df is None or df.empty:
            return f"Không tìm thấy dữ liệu cho mã {ticker} từ {start_date} đến {end_date}."
        
        if 'close' not in df.columns:
            return f"Không có cột 'close' trong dữ liệu để tính SMA."
        
        # LUÔN LUÔN NHÂN 1000 CHO TẤT CẢ MÃ CỔ PHIẾU
        cols_to_scale = ['open', 'high', 'low', 'close']
        for col in cols_to_scale:
            if col in df.columns:
                df[col] = df[col] * 1000
        
        # Tính SMA
        sma_col = f'SMA_{window_size}'
        df[sma_col] = df['close'].rolling(window=window_size).mean()
        
        # Lấy các cột liên quan và loại bỏ NaN
        result_df = df[['time', 'close', sma_col]].dropna().copy()
        
        # Format số với dấu phẩy
        result_df['close'] = result_df['close'].apply(lambda x: f"{x:,.0f}" if pd.notna(x) else "")
        result_df[sma_col] = result_df[sma_col].apply(lambda x: f"{x:,.2f}" if pd.notna(x) else "")
        
        # Trả về BẢNG MARKDOWN
        return result_df.to_markdown(index=False)
    
    except Exception as e:
        return f"Lỗi khi tính SMA cho {ticker}: {str(e)}"


@tool
def calculate_rsi(ticker: str, start_date: str, end_date: str, window_size: int = 14, resolution: str = '1D') -> str:
    """
    Tính toán chỉ số Relative Strength Index (RSI) cho một mã chứng khoán (ticker)
    trong một khoảng thời gian và 'window_size' (thường là 14 ngày/phút) cụ thể.
    
    Args:
        ticker: Mã chứng khoán (ví dụ: 'VCB', 'HPG', 'FPT')
        start_date: Ngày bắt đầu định dạng YYYY-MM-DD
        end_date: Ngày kết thúc định dạng YYYY-MM-DD
        window_size: Kích thước cửa sổ RSI (mặc định: 14)
        resolution: Khung thời gian - '1D' (ngày), '1' (phút). Mặc định: '1D'
    
    Returns:
        Chuỗi JSON chứa dữ liệu RSI
    """
    try:
        time.sleep(0.5)  # Delay tránh rate limit
        stock = Vnstock().stock(symbol=ticker.upper(), source='TCBS')
        
        # Xác định interval dựa trên resolution
        if resolution.upper() in ['1M', '1']:
            interval = '1'  # 1 phút
        else:
            interval = '1D'  # 1 ngày (mặc định)
        
        df = stock.quote.history(start=start_date, end=end_date, interval=interval)
        
        if df is None or df.empty:
            return f"Không tìm thấy dữ liệu cho mã {ticker} từ {start_date} đến {end_date}."
        
        if 'close' not in df.columns:
            return f"Không có cột 'close' trong dữ liệu để tính RSI."

        # LUÔN LUÔN NHÂN 1000 CHO TẤT CẢ MÃ CỔ PHIẾU
        cols_to_scale = ['open', 'high', 'low', 'close']
        for col in cols_to_scale:
            if col in df.columns:
                df[col] = df[col] * 1000

        # Tính RSI
        delta = df['close'].diff(1)
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)

        avg_gain = gain.rolling(window=window_size, min_periods=window_size).mean()
        avg_loss = loss.rolling(window=window_size, min_periods=window_size).mean()

        # Xử lý trường hợp avg_loss = 0
        rs = avg_gain / avg_loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        
        rsi_col = f'RSI_{window_size}'
        df[rsi_col] = rsi

        # Lấy các cột liên quan và loại bỏ NaN
        result_df = df[['time', 'close', rsi_col]].dropna().copy()
        
        # Format số với dấu phẩy
        result_df['close'] = result_df['close'].apply(lambda x: f"{x:,.0f}" if pd.notna(x) else "")
        result_df[rsi_col] = result_df[rsi_col].apply(lambda x: f"{x:,.2f}" if pd.notna(x) else "")
        
        # Trả về BẢNG MARKDOWN
        return result_df.to_markdown(index=False)
    
    except Exception as e:
        return f"Lỗi khi tính RSI cho {ticker}: {str(e)}"