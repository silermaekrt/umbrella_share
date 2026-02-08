# -*- coding: utf-8 -*-
"""
二维码生成工具
用于雨伞二维码生成和扫码处理
"""
import io
import base64
import qrcode
from PIL import Image


def generate_qrcode(data: str, box_size: int = 10, border: int = 2) -> str:
    """
    生成二维码并返回 Base64 图片

    Args:
        data: 二维码内容（如雨伞编码 'UMB-001'）
        box_size: 每个小格子的像素大小，默认10
        border: 边框宽度（格子数），默认2

    Returns:
        str: Base64 编码的图片字符串（可直接在前端显示）
    """
    # 创建二维码
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)

    # 生成图片
    img = qr.make_image(fill_color="black", back_color="white")
    
    # 转换为 Base64
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    base64_str = base64.b64encode(buffer.getvalue()).decode()
    
    return f"data:image/png;base64,{base64_str}"


def generate_qrcode_bytes(data: str, box_size: int = 10, border: int = 2) -> bytes:
    """
    生成二维码并返回字节数据

    Args:
        data: 二维码内容
        box_size: 每个小格子的像素大小
        border: 边框宽度

    Returns:
        bytes: PNG 图片的字节数据
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def generate_qrcode_with_logo(data: str, logo_path: str = None, box_size: int = 10) -> str:
    """
    生成带Logo的二维码（更美观，适合打印）

    Args:
        data: 二维码内容
        logo_path: Logo 图片路径（可选）
        box_size: 每个小格子的像素大小

    Returns:
        str: Base64 编码的图片字符串
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,  # 高容错率，留出 Logo 空间
        box_size=box_size,
        border=2,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white").convert('RGB')

    # 如果有 Logo，中间插入
    if logo_path:
        try:
            logo = Image.open(logo_path)
            # 计算 Logo 位置和大小（二维码的 1/4）
            logo_size = img.size[0] // 4
            logo.thumbnail((logo_size, logo_size))
            
            # 计算居中位置
            pos = ((img.size[0] - logo.size[0]) // 2, (img.size[1] - logo.size[1]) // 2)
            img.paste(logo, pos)
        except Exception:
            pass  # Logo 加载失败就跳过

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    base64_str = base64.b64encode(buffer.getvalue()).decode()
    
    return f"data:image/png;base64,{base64_str}"


def parse_qrcode_content(content: str) -> dict:
    """
    解析二维码内容

    Args:
        content: 扫描得到的原始内容

    Returns:
        dict: 解析结果
    """
    result = {
        "type": "unknown",
        "code": None,
        "raw": content,
    }

    # 1. 纯雨伞编码格式：UMB-001, SHOP001-001
    if content.startswith("UMB-") or content.startswith("SHOP"):
        result["type"] = "umbrella"
        result["code"] = content

    # 2. URL 格式：https://api.example.com/scan?code=UMB-001
    elif "?" in content and "code=" in content:
        result["type"] = "umbrella"
        try:
            from urllib.parse import parse_qs, urlparse
            parsed = urlparse(content)
            query = parse_qs(parsed.query)
            result["code"] = query.get("code", [content])[0]
        except Exception:
            result["code"] = content

    return result

