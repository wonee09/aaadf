# 🔧 문제 해결 가이드

## 🍎 Mac Apple Silicon (M1/M2/M3/M4) 관련 문제

### 1. PyTorch YOLO 모델 로딩 에러

**에러 메시지:**
```
_pickle.UnpicklingError: Weights only load failed.
Unsupported global: GLOBAL ultralytics.nn.tasks.DetectionModel
```

**원인:**
- PyTorch 2.6부터 보안 강화로 `weights_only=True`가 기본값으로 변경됨
- YOLO 모델 로딩 시 안전하지 않은 전역 클래스로 간주됨

**해결 방법:**
✅ 이미 `handler.py`에 수정되어 있습니다!

```python
# handler.py에 이미 포함된 코드
import torch.serialization
torch.serialization.add_safe_globals([
    'ultralytics.nn.tasks.DetectionModel',
    'ultralytics.nn.modules.block.C2f',
    'ultralytics.nn.modules.conv.Conv',
    'ultralytics.nn.modules.head.Detect',
])
```

**수동 해결 (필요시):**
```bash
# 1. PyTorch 다운그레이드 (권장하지 않음)
pip install torch==2.5.1

# 2. 또는 최신 ultralytics 사용
pip install --upgrade ultralytics
```

---

### 2. Docker 크로스 플랫폼 빌드 에러

**에러 메시지:**
```
RunPod: Exec format error
또는
standard_init_linux.go:228: exec user process caused: exec format error
```

**원인:**
- Mac M 시리즈는 ARM64 아키텍처
- RunPod 서버는 AMD64 (Intel/AMD) 아키텍처
- 플랫폼 불일치로 실행 불가

**해결 방법:**

#### 방법 1: 자동 배포 스크립트 사용 (권장)
```bash
./deploy.sh
```
스크립트가 자동으로 아키텍처를 감지하여 올바른 플랫폼으로 빌드합니다.

#### 방법 2: 수동 빌드
```bash
# Mac M 시리즈에서 RunPod용 빌드
docker build --platform linux/amd64 -t your-username/tennis-worker:latest .

# 푸시
docker push your-username/tennis-worker:latest
```

#### 방법 3: Docker Buildx 사용 (멀티 플랫폼)
```bash
# buildx 설정 (최초 1회)
docker buildx create --name multiplatform --use
docker buildx inspect --bootstrap

# 멀티 플랫폼 빌드 및 푸시
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t your-username/tennis-worker:latest \
  --push \
  .
```

**확인 방법:**
```bash
# 빌드된 이미지의 플랫폼 확인
docker inspect your-username/tennis-worker:latest | grep Architecture

# 출력 예시:
# "Architecture": "amd64"  ← 이게 나와야 함!
```

---

### 3. Docker 빌드가 너무 느림

**증상:**
- Mac M 시리즈에서 `--platform linux/amd64` 빌드 시 매우 느림
- 에뮬레이션으로 인한 성능 저하

**해결 방법:**

#### 방법 1: Docker Desktop 설정 최적화
```bash
# Docker Desktop → Settings → Resources
# - CPUs: 4개 이상 할당
# - Memory: 8GB 이상 할당
# - Swap: 2GB 이상
```

#### 방법 2: 빌드 캐시 활용
```bash
# 캐시를 활용한 빌드
docker build --platform linux/amd64 \
  --cache-from your-username/tennis-worker:latest \
  -t your-username/tennis-worker:latest \
  .
```

#### 방법 3: GitHub Actions 사용 (가장 빠름)
```yaml
# .github/workflows/build.yml
name: Build and Push Docker Image

on:
  push:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest  # AMD64 네이티브 빌드
    steps:
      - uses: actions/checkout@v3
      
      - name: Login to Docker Hub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}
      
      - name: Build and push
        uses: docker/build-push-action@v4
        with:
          context: .
          push: true
          tags: your-username/tennis-worker:latest
          platforms: linux/amd64
```

---

## 🐍 Python 관련 문제

### 4. 패키지 설치 에러

**에러 메시지:**
```
ERROR: Could not find a version that satisfies the requirement mediapipe
```

**해결 방법:**

```bash
# Python 버전 확인 (3.9 이상 필요)
python3 --version

# pip 업그레이드
pip install --upgrade pip

# 개별 설치 시도
pip install opencv-python-headless==4.9.0.80
pip install mediapipe==0.10.9
pip install ultralytics==8.1.0
pip install boto3==1.34.0
```

**Mac M 시리즈 특정 이슈:**
```bash
# Rosetta를 통한 x86_64 Python 사용 (최후의 수단)
arch -x86_64 /usr/bin/python3 -m venv venv_x86
source venv_x86/bin/activate
pip install -r requirements.txt
```

---

### 5. MediaPipe 설치 실패

**에러 메시지:**
```
ERROR: Failed building wheel for mediapipe
```

**해결 방법:**

```bash
# 1. Xcode Command Line Tools 설치 (Mac)
xcode-select --install

# 2. 사전 빌드된 wheel 사용
pip install mediapipe --no-build-isolation

# 3. 또는 conda 사용
conda install -c conda-forge mediapipe
```

---

## 🎥 FFmpeg 관련 문제

### 6. FFmpeg 명령어 실패

**에러 메시지:**
```
[Proxy] FFmpeg 에러: ...
```

**해결 방법:**

```bash
# FFmpeg 설치 확인
ffmpeg -version

# Mac
brew install ffmpeg

# Ubuntu
sudo apt-get update
sudo apt-get install ffmpeg

# FFmpeg 권한 확인
which ffmpeg
ls -l $(which ffmpeg)
```

---

## 🤖 AI 모델 관련 문제

### 7. YOLO 모델 다운로드 실패

**증상:**
- 첫 실행 시 모델 다운로드 중 멈춤
- 네트워크 타임아웃

**해결 방법:**

```bash
# 수동으로 모델 다운로드
wget https://github.com/ultralytics/assets/releases/download/v8.1.0/yolov8n.pt

# 또는 curl 사용
curl -L -o yolov8n.pt https://github.com/ultralytics/assets/releases/download/v8.1.0/yolov8n.pt

# 프로젝트 루트에 배치
mv yolov8n.pt ./
```

---

### 8. 하이라이트를 찾지 못함

**증상:**
```
⚠️  하이라이트를 찾지 못했습니다.
```

**원인:**
- 스윙 동작이 명확하지 않음
- 임계값이 너무 높음
- 카메라 각도 문제

**해결 방법:**

#### 1. 임계값 조정
```python
# handler.py 수정
def analyze_video(proxy_path: str, velocity_threshold: float = 0.10):
    # 기본값 0.15 → 0.10으로 낮춤 (더 민감하게)
```

#### 2. YOLO 신뢰도 조정
```python
# handler.py의 detect_ball_in_frame 함수
if (class_id == 32 or class_id == 43) and confidence > 0.2:
    # 기본값 0.3 → 0.2로 낮춤
```

#### 3. 프록시 해상도 높이기
```python
# handler.py
create_proxy_video(original_path, proxy_path, resolution="1280:720")
# 기본값 640:360 → 1280:720으로 높임
```

---

## 💾 메모리 관련 문제

### 9. 메모리 부족 에러

**증상:**
```
MemoryError: Unable to allocate ...
Killed
```

**해결 방법:**

#### 방법 1: 프록시 해상도 낮추기
```python
# handler.py
create_proxy_video(original_path, proxy_path, resolution="480:270")
```

#### 방법 2: 영상 분할 처리
```bash
# FFmpeg로 영상을 10분 단위로 분할
ffmpeg -i input.mp4 -c copy -map 0 -segment_time 600 -f segment output%03d.mp4

# 각 부분을 개별 처리
python test_local_simple.py output000.mp4
python test_local_simple.py output001.mp4
```

#### 방법 3: Docker 메모리 증가
```bash
# Docker Desktop → Settings → Resources
# Memory: 8GB → 16GB로 증가
```

---

## 🔐 AWS S3 관련 문제

### 10. S3 다운로드/업로드 실패

**에러 메시지:**
```
An error occurred (403) when calling the GetObject operation: Forbidden
```

**해결 방법:**

```bash
# 1. AWS 자격증명 확인
aws configure list
echo $AWS_ACCESS_KEY_ID
echo $AWS_SECRET_ACCESS_KEY

# 2. S3 권한 테스트
aws s3 ls s3://your-bucket/

# 3. IAM 정책 확인 (필수 권한)
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::your-bucket/*",
        "arn:aws:s3:::your-bucket"
      ]
    }
  ]
}
```

---

## 🐳 Docker 관련 추가 문제

### 11. Docker 빌드 시 패키지 설치 실패

**에러 메시지:**
```
ERROR: Could not install packages due to an OSError
```

**해결 방법:**

```dockerfile
# Dockerfile에 추가
RUN pip install --no-cache-dir --upgrade pip setuptools wheel
RUN pip install --no-cache-dir -r requirements.txt
```

---

### 12. Docker 컨테이너 실행 시 즉시 종료

**증상:**
- 컨테이너가 시작되자마자 종료됨
- 로그에 에러 없음

**해결 방법:**

```bash
# 로그 확인
docker logs <container_id>

# 인터랙티브 모드로 디버깅
docker run -it --entrypoint /bin/bash tennis-worker:latest

# 내부에서 수동 실행
python handler.py
```

---

## 📞 추가 도움이 필요하신가요?

### 이슈 제보 시 포함할 정보

1. **시스템 정보**
   ```bash
   uname -a
   python3 --version
   docker --version
   ffmpeg -version
   ```

2. **에러 로그**
   - 전체 에러 메시지
   - 스택 트레이스

3. **재현 방법**
   - 실행한 명령어
   - 사용한 영상 특징 (길이, 해상도)

4. **환경**
   - 로컬 / Docker / RunPod
   - Mac M 시리즈 / Intel / Linux

### 유용한 디버깅 명령어

```bash
# 전체 시스템 정보 수집
./debug_info.sh > debug_output.txt

# Python 패키지 버전 확인
pip list | grep -E "torch|ultralytics|mediapipe|opencv"

# Docker 이미지 상세 정보
docker inspect tennis-worker:latest

# 디스크 공간 확인
df -h

# 메모리 사용량 확인
free -h  # Linux
vm_stat  # Mac
```

---

**마지막 업데이트**: 2024년 12월

문제가 해결되지 않으면 GitHub Issues에 위 정보와 함께 문의해주세요!

