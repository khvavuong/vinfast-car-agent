# Sử dụng Python image chính thức
FROM python:3.11-slim

# Cài đặt uv để quản lý package nhanh hơn (tùy chọn nhưng khuyến khích)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Copy các file quản lý phụ thuộc
COPY pyproject.toml uv.lock ./

# Cài đặt dependencies (sử dụng --system để cài vào python môi trường chính của container)
RUN uv pip install --system .
RUN uv pip install --system langgraph-cli[inmem]

# Copy toàn bộ mã nguồn
COPY . .

# Railway sẽ cung cấp biến môi trường PORT, chúng ta cần bind vào đó
ENV PORT=8080
ENV HOST=0.0.0.0

# Chạy langgraph dev (phù hợp cho lab/demo)
# Lưu ý: --host 0.0.0.0 là bắt buộc để Railway có thể truy cập được
CMD ["langgraph", "dev", "--host", "0.0.0.0", "--port", "8080"]
