# 1. 베이스 이미지 (가벼운 파이썬 3.9)
FROM python:3.9-slim

# 2. 작업 디렉토리 설정
WORKDIR /app

# 3. 필수 시스템 패키지 설치 (FFmpeg 및 OpenCV용 라이브러리)
# -y: 질문에 무조건 yes, --no-install-recommends: 필수만 설치해서 용량 줄이기
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# 4. 파이썬 라이브러리 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. 소스 코드 복사
COPY . .

# 6. 실행 명령어 (RunPod이 시작될 때 handler.py를 실행)
CMD [ "python", "-u", "handler.py" ]