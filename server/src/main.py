from __future__ import annotations

import os
import tempfile
from typing import Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from markitdown import MarkItDown


app = FastAPI(
    title="File Transform Service",
    description="将浏览器上传的 Word (.docx) 文件转换为 Markdown 文本并返回",
    version="0.1.0",
)


# 允许的文件扩展名和 MIME 类型
ALLOWED_EXTENSIONS = {".docx"}
ALLOWED_MIME_TYPES = {
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/msword",
}


@app.get("/health")
async def health_check() -> dict[str, str]:
    """健康检查接口，便于前端/运维探活。"""
    return {"status": "ok"}


@app.post("/convert")
async def convert_word_to_markdown(file: UploadFile = File(...)) -> dict[str, str]:
    """
    接收浏览器上传的 Word 文件并转换为 Markdown 文本。

    请求：
      - 方法: POST
      - 路径: /convert
      - Body: multipart/form-data, 字段名为 `file`

    响应：
      - 200: JSON 对象，形如 { "markdown": "..." }
      - 4xx/5xx: JSON 错误信息，字段为 { "detail": "错误原因" }
    """
    if file is None:
        raise HTTPException(status_code=400, detail="请上传一个 Word 文件")

    if not file.filename:
        raise HTTPException(status_code=400, detail="上传文件缺少文件名")

    _, ext = os.path.splitext(file.filename)
    ext = ext.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="仅支持 .docx 格式的 Word 文件")

    # 简单检查 MIME 类型（有些浏览器可能不会严格设置，这里不做强校验）
    content_type = (file.content_type or "").lower()
    if content_type and content_type not in ALLOWED_MIME_TYPES:
        # 放宽限制：仅在 content_type 明确为非 Word 类型时拒绝
        raise HTTPException(status_code=400, detail="文件 Content-Type 非 Word 文档")

    # 读取完整文件内容（一般 Word 文档不会太大，直接读入内存足够）
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="上传文件内容为空")

    tmp_path: Optional[str] = None
    try:
        # 将上传内容写入临时文件，然后交给 markitdown 处理
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        md = MarkItDown()
        try:
            result = md.convert(tmp_path)
        except Exception as e:  # pragma: no cover - 转换库内部异常
            raise HTTPException(status_code=500, detail=f"文件转换失败: {e}") from e

        # 优先尝试从结果对象中获取 markdown 字段
        markdown_text = getattr(result, "markdown", None)
        if markdown_text is None:
            # 部分版本可能仅有 text_content，作为兜底
            markdown_text = getattr(result, "text_content", None)

        if markdown_text is None:
            # 最后的兜底：直接转成字符串
            markdown_text = str(result)

        if not isinstance(markdown_text, str):
            markdown_text = str(markdown_text)

        return {"markdown": markdown_text}
    finally:
        # 清理临时文件，避免磁盘占用
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                # 清理失败不影响主流程
                pass


def main() -> None:
    """预留 CLI 入口，方便使用 `python -m` 启动时提示如何运行服务。"""
    import textwrap

    message = textwrap.dedent(
        """
        这是文件转换服务的后端模块。

        推荐在 server 目录下使用 uvicorn 启动 HTTP 服务，例如：

          cd server
          uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000

        然后从浏览器或前端代码向 POST /convert 发送 multipart/form-data 请求，
        字段名为 `file`，即可收到 Markdown 文本。
        """
    ).strip()
    print(message)


if __name__ == "__main__":
    main()
