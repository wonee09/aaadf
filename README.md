# 🎾 Tennis Highlight Worker (RunPod Serverless)

테니스 영상에서 스윙 동작을 자동으로 감지하여 하이라이트 영상을 생성하는 RunPod Serverless Worker입니다.

## 📋 주요 기능

1. **S3 연동**: AWS S3에서 원본 영상 다운로드 및 결과물 업로드
2. **프록시 생성**: FFmpeg를 사용한 360p 저화질 프록시 영상 생성 (분석 속도 향상)
3. **AI 분석**:
   - **MediaPipe**: 선수의 포즈 추정 및 손목 속도 계산으로 스윙 감지
   - **YOLOv8 Nano**: 공(Ball) 또는 라켓 감지로 실제 플레이 검증
4. **하이라이트 편집**: 원본 화질로 하이라이트 구간만 추출 및 병합

## 🏗️ 아키텍처

```
[사용자] → [FastAPI (EC2)] → [RunPod Serverless Worker] → [S3]
                ↑                                              ↓
                └──────────── Webhook (완료 알림) ─────────────┘
```

### 처리 파이프라인

```
S3 다운로드 → 프록시 생성 (360p) → MediaPipe 분석 → YOLO 검증 → 하이라이트 생성 → S3 업로드
```

## 📦 기술 스택

- **Python 3.9**
- **FFmpeg**: 영상 변환 및 편집
- **MediaPipe**: 포즈 추정 (CPU 최적화)
- **YOLOv8 Nano**: 객체 감지 (경량 모델)
- **OpenCV**: 영상 처리
- **Boto3**: AWS S3 연동
- **RunPod**: Serverless GPU/CPU 플랫폼

## 🚀 빠른 시작

### 1. 로컬 테스트 (S3 없이) ⭐ 추천

가장 빠르게 시작하는 방법입니다:

```bash
# 자동 환경 설정
./setup_local.sh

# 가상환경 활성화
source venv/bin/activate

# 테스트 영상으로 실행
python test_local_simple.py ./test_videos/your_video.mp4
```

**📖 자세한 로컬 테스트 가이드**: [LOCAL_TEST.md](LOCAL_TEST.md) 참고

### 2. S3 연동 테스트

실제 S3와 연동하여 테스트:

```bash
# AWS 자격증명 설정
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=ap-northeast-2

# S3 URL로 테스트 (test_local.py 파일 내부의 S3 URL 수정 필요)
python test_local.py
```

### 3. Docker 이미지 빌드

```bash
# 이미지 빌드
docker build -t tennis-worker:latest .

# 🍎 Mac M1/M2/M3/M4 사용자는 반드시 플랫폼 지정!
docker build --platform linux/amd64 -t tennis-worker:latest .

# 로컬에서 Docker 테스트
docker run -e AWS_ACCESS_KEY_ID=$AWS_ACCESS_KEY_ID \
           -e AWS_SECRET_ACCESS_KEY=$AWS_SECRET_ACCESS_KEY \
           -e AWS_DEFAULT_REGION=$AWS_DEFAULT_REGION \
           tennis-worker:latest
```

> **⚠️ Mac Apple Silicon 사용자 주의사항**
> 
> M1/M2/M3/M4 맥북은 ARM64 아키텍처이지만, RunPod 서버는 AMD64(Intel/AMD) 아키텍처입니다.
> 
> 플랫폼을 지정하지 않으면 RunPod에서 **"Exec format error"**가 발생합니다.
> 
> `./deploy.sh` 스크립트는 자동으로 아키텍처를 감지하여 올바른 플랫폼으로 빌드합니다.

### 4. RunPod에 배포

#### 3-1. Docker Hub에 푸시

```bash
# Docker Hub 로그인
docker login

# 태그 지정
docker tag tennis-worker:latest your-dockerhub-username/tennis-worker:latest

# 푸시
docker push your-dockerhub-username/tennis-worker:latest
```

#### 3-2. RunPod 설정

1. [RunPod](https://www.runpod.io/) 로그인
2. **Serverless** → **New Endpoint** 클릭
3. 설정:
   - **Container Image**: `your-dockerhub-username/tennis-worker:latest`
   - **Container Disk**: 10GB
   - **Environment Variables**:
     - `AWS_ACCESS_KEY_ID`: your_access_key
     - `AWS_SECRET_ACCESS_KEY`: your_secret_key
     - `AWS_DEFAULT_REGION`: ap-northeast-2
   - **GPU Type**: CPU (또는 RTX 3060 이상)
   - **Max Workers**: 5 (동시 처리 개수)
   - **Idle Timeout**: 5초 (비용 절감)

4. **Deploy** 클릭

## 📡 API 사용법

### 입력 (Input)

```json
{
  "input": {
    "video_url": "s3://your-bucket/videos/tennis-match.mp4",
    "output_bucket": "tennis-highlights",
    "output_key": "highlights/match-123.mp4"
  }
}
```

| 필드 | 타입 | 필수 | 설명 |
|------|------|------|------|
| `video_url` | string | ✅ | S3 원본 영상 URL (s3://... 형식) |
| `output_bucket` | string | ❌ | 결과물 저장할 S3 버킷 (기본값: tennis-highlights) |
| `output_key` | string | ❌ | 결과물 S3 키 (기본값: highlights/{timestamp}.mp4) |

### 출력 (Output)

#### 성공 시

```json
{
  "status": "completed",
  "result_url": "s3://tennis-highlights/highlights/match-123.mp4",
  "highlights_count": 5,
  "highlights": [
    {"start": 12.5, "end": 15.5},
    {"start": 28.3, "end": 31.3},
    {"start": 45.7, "end": 48.7},
    {"start": 62.1, "end": 65.1},
    {"start": 89.4, "end": 92.4}
  ]
}
```

#### 하이라이트 없음

```json
{
  "status": "completed",
  "message": "No highlights found",
  "highlights_count": 0
}
```

#### 에러 시

```json
{
  "error": "Failed to download video from S3",
  "status": "failed"
}
```

## 🔧 커스터마이징

### 스윙 감지 민감도 조정

`handler.py`의 `analyze_video` 함수에서 `velocity_threshold` 값을 조정하세요:

```python
def analyze_video(proxy_path: str, velocity_threshold: float = 0.15):
    # velocity_threshold 값을 높이면 → 더 강한 스윙만 감지 (하이라이트 감소)
    # velocity_threshold 값을 낮추면 → 약한 스윙도 감지 (하이라이트 증가)
```

### 하이라이트 구간 길이 조정

`handler.py`의 `analyze_video` 함수에서 구간 길이를 조정하세요:

```python
# 현재: 스윙 전 1초 ~ 후 2초 (총 3초)
start_time = max(0, (swing_detected_frame / fps) - 1.0)  # 전 1초
end_time = min((swing_detected_frame / fps) + 2.0, ...)  # 후 2초

# 예: 스윙 전 2초 ~ 후 3초 (총 5초)로 변경
start_time = max(0, (swing_detected_frame / fps) - 2.0)
end_time = min((swing_detected_frame / fps) + 3.0, ...)
```

### 프록시 해상도 변경

더 빠른 처리를 원하면 해상도를 낮추세요:

```python
# 현재: 640x360
create_proxy_video(original_path, proxy_path, resolution="640:360")

# 더 빠르게: 480x270
create_proxy_video(original_path, proxy_path, resolution="480:270")

# 더 정확하게: 1280x720
create_proxy_video(original_path, proxy_path, resolution="1280:720")
```

## 📊 성능 및 비용

### 예상 처리 시간 (CPU 기준)

| 영상 길이 | 프록시 생성 | AI 분석 | 하이라이트 생성 | 총 시간 |
|-----------|-------------|---------|----------------|---------|
| 5분 | ~10초 | ~30초 | ~5초 | **~45초** |
| 30분 | ~1분 | ~3분 | ~15초 | **~4분 15초** |
| 1시간 | ~2분 | ~6분 | ~30초 | **~8분 30초** |

### RunPod 비용 (2024년 기준)

- **CPU (16 vCPU)**: $0.0003/초 ≈ $0.018/분
  - 5분 영상 처리: 약 **13원** (45초 × $0.0003 × 1,300원)
  - 30분 영상 처리: 약 **100원** (4분 × $0.018 × 1,300원)

- **GPU (RTX 3060)**: $0.0015/초 ≈ $0.09/분
  - 더 빠르지만 테니스 분석은 CPU로 충분합니다.

## 🐛 트러블슈팅

### 1. S3 다운로드 실패

```
[S3 Download] 에러 발생: An error occurred (403) when calling the GetObject operation: Forbidden
```

**해결**: AWS 자격증명 확인 및 S3 버킷 권한 확인

```bash
# 자격증명 확인
aws s3 ls s3://your-bucket/

# IAM 정책에 다음 권한 필요:
# - s3:GetObject (다운로드)
# - s3:PutObject (업로드)
```

### 2. FFmpeg 에러

```
[Proxy] FFmpeg 에러: ...
```

**해결**: Dockerfile에서 FFmpeg가 제대로 설치되었는지 확인

```bash
# 컨테이너 내부에서 확인
docker run -it tennis-worker:latest /bin/bash
ffmpeg -version
```

### 3. YOLO 모델 다운로드 실패

```
Downloading yolov8n.pt from https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt...
```

**해결**: 첫 실행 시 자동으로 다운로드됩니다. 네트워크 연결을 확인하세요.

### 4. 하이라이트가 너무 많거나 적음

**해결**: `velocity_threshold` 값을 조정하세요 (위의 커스터마이징 섹션 참고)

## 📝 라이선스

MIT License

## 🤝 기여

이슈 및 PR 환영합니다!

## 📧 문의

프로젝트 관련 문의사항은 이슈로 남겨주세요.

