## 文件转换后端服务（server）

FastAPI 实现的文档转换服务，用于接收浏览器上传的 Word（`.docx`）文件，转换为 Markdown 文本并返回给前端。

后端代码入口：`src/main.py`，主要对外提供：

- `GET /health`：健康检查
- `POST /convert`：上传 Word 文件，返回 Markdown 文本

---

## 一、环境准备

### 1. 必备工具

- Python：**3.13 及以上**（建议使用 `pyenv` 或系统自带的 3.13+）
- 推荐：[`uv`](https://docs.astral.sh/uv/)（Python 包/环境管理工具，本项目已提供 `pyproject.toml`、`uv.toml`、`uv.lock`）

> 如果暂时不想使用 `uv`，也可以使用传统的 `python -m venv` + `pip`，见后文「方式二」。

### 2. 克隆项目并进入后端目录

```bash
git clone <你的仓库地址>
cd fileTransform/server
```

> 说明：这里假设仓库名为 `fileTransform`，请根据实际路径调整。

---

## 二、安装依赖

### 方式一：使用 uv（推荐）

1. 安装 `uv`（仅需一次）：

   - macOS / Linux：
     ```bash
     curl -LsSf https://astral.sh/uv/install.sh | sh
     ```
   - Windows（PowerShell）：
     ```powershell
     irm https://astral.sh/uv/install.ps1 | iex
     ```

2. 在 `server` 目录下同步依赖（会自动创建/更新 `.venv` 虚拟环境）：

   ```bash
   cd fileTransform/server
   uv sync
   ```

3. 激活虚拟环境（可选，但便于本地直接运行 Python/uvicorn）：

   - macOS / Linux：
     ```bash
     source .venv/bin/activate
     ```
   - Windows（PowerShell）：
     ```powershell
     .venv\Scripts\Activate.ps1
     ```

### 方式二：使用 venv + pip（备选方案）

1. 创建虚拟环境：

   ```bash
   cd fileTransform/server
   python -m venv .venv
   ```

2. 激活虚拟环境：

   - macOS / Linux：
     ```bash
     source .venv/bin/activate
     ```
   - Windows（PowerShell）：
     ```powershell
     .venv\Scripts\Activate.ps1
     ```

3. 安装依赖（与 `pyproject.toml` 中保持一致）：

   ```bash
   pip install "fastapi>=0.115.0" "uvicorn[standard]>=0.30.0" "python-multipart>=0.0.9" "markitdown[docx]>=0.1.4"
   ```

---

## 三、启动开发服务

后端服务默认监听在 `http://127.0.0.1:8000`。

### 方式一：使用 uv 启动（推荐）

在 `server` 目录下执行：

```bash
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

说明：

- `src.main:app`：`src/main.py` 中定义的 `app = FastAPI(...)`
- `--reload`：代码变更后自动重启，开发阶段建议开启
- `--host 0.0.0.0`：允许局域网其他设备访问（仅在需要时使用）
- `--port 8000`：服务端口，可按需修改

### 方式二：在虚拟环境中直接使用 uvicorn

在已激活的虚拟环境中（见上文）：

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 四、接口使用说明

### 1. 健康检查

- 方法：`GET`
- 地址：`/health`
- 返回示例：

  ```json
  { "status": "ok" }
  ```

### 2. 文档转换接口

- 方法：`POST`
- 地址：`/convert`
- 请求类型：`multipart/form-data`
- 字段：
  - `file`：必填，Word 文档（仅支持 `.docx`）

返回示例：

```json
{
  "markdown": "# 标题\n\n这里是从 Word 转换出来的 Markdown 文本..."
}
```

错误示例（文件格式不正确等）：

```json
{ "detail": "仅支持 .docx 格式的 Word 文件" }
```

---

## 五、给新同学的快速上手流程（TL;DR）

1. 安装 Python 3.13+ 和 `uv`。
2. 克隆仓库并进入后端目录：
   ```bash
   git clone <你的仓库地址>
   cd fileTransform/server
   ```
3. 同步依赖：
   ```bash
   uv sync
   ```
4. 启动开发服务：
   ```bash
   uv run uvicorn src.main:app --reload --port 8000
   ```
5. 浏览器访问 `http://127.0.0.1:8000/health`，看到 `{"status":"ok"}` 说明后端服务启动成功。
