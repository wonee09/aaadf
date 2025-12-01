# 🏠 로컬 테스트 가이드

S3 없이 로컬 환경에서 테니스 하이라이트 추출 기능을 테스트하는 방법입니다.

## 🚀 빠른 시작 (3단계)

### 1️⃣ 환경 설정

자동 설정 스크립트를 실행하세요:

```bash
./setup_local.sh
```

이 스크립트는 다음을 자동으로 수행합니다:

- ✅ Python 버전 확인
- ✅ FFmpeg 설치 확인
- ✅ 가상환경 생성
- ✅ 필요한 패키지 설치
- ✅ 테스트 디렉토리 생성

### 2️⃣ 테스트 영상 준비

테니스 영상을 준비하세요:

```bash
# test_videos 폴더에 영상 파일 넣기
cp /path/to/your/tennis_video.mp4 ./test_videos/
```

**좋은 테스트 영상 조건:**

- ✅ 선수가 명확하게 보이는 영상
- ✅ 스윙 동작이 뚜렷한 영상
- ✅ 5분 이내 권장 (첫 테스트용)
- ✅ 해상도: 720p 이상 권장

### 3️⃣ 테스트 실행

```bash
# 가상환경 활성화
source venv/bin/activate

# 테스트 실행
python test_local_simple.py ./test_videos/your_video.mp4
```

결과물은 `output_highlight.mp4`로 저장됩니다!

---

## 📖 상세 사용법

### 기본 사용법

```bash
python test_local_simple.py <입력_영상> [출력_경로]
```

### 예시

```bash
# 기본 (output_highlight.mp4로 저장)
python test_local_simple.py ./test_videos/match.mp4

# 출력 경로 지정
python test_local_simple.py ./test_videos/match.mp4 ./output/my_highlight.mp4

# 도움말
python test_local_simple.py --help
```

---

## 🔧 수동 설정 (setup_local.sh 없이)

### macOS

```bash
# 1. FFmpeg 설치
brew install ffmpeg

# 2. 가상환경 생성
python3 -m venv venv
source venv/bin/activate

# 3. 패키지 설치
pip install -r requirements.txt

# 4. 디렉토리 생성
mkdir -p test_videos output
```

### Ubuntu/Debian

```bash
# 1. FFmpeg 설치
sudo apt-get update
sudo apt-get install -y ffmpeg

# 2. 가상환경 생성
python3 -m venv venv
source venv/bin/activate

# 3. 패키지 설치
pip install -r requirements.txt

# 4. 디렉토리 생성
mkdir -p test_videos output
```

### Windows

```powershell
# 1. FFmpeg 설치
# https://ffmpeg.org/download.html 에서 다운로드 후 PATH 추가

# 2. 가상환경 생성
python -m venv venv
.\venv\Scripts\activate

# 3. 패키지 설치
pip install -r requirements.txt

# 4. 디렉토리 생성
mkdir test_videos
mkdir output
```

---

## 📊 실행 예시

```bash
$ python test_local_simple.py ./test_videos/tennis_match.mp4

============================================================
🎾 테니스 하이라이트 로컬 테스트
============================================================
입력 파일: ./test_videos/tennis_match.mp4
출력 파일: ./output_highlight.mp4
============================================================

[Step 1/3] 프록시 영상 생성 중...
[Proxy] 프록시 영상 생성 중... (해상도: 640:360)
[Proxy] 프록시 영상 생성 완료: /tmp/xyz/proxy.mp4
✅ 프록시 영상 생성 완료

[Step 2/3] AI 분석 중 (MediaPipe + YOLO)...
[Analysis] 영상 분석 시작: /tmp/xyz/proxy.mp4
[Analysis] FPS: 30.0, 총 프레임: 9000
[Analysis] 진행률: 10.0%
[Analysis] 스윙 감지! 시간: 12.50초, 속도: 0.234
[Analysis] ✅ 하이라이트 추가: 11.50초 ~ 14.50초
[Analysis] 진행률: 20.0%
...
[Analysis] 분석 완료! 총 5개 하이라이트 발견
✅ 5개의 하이라이트 발견!

📋 하이라이트 구간:
  1. 11.50초 ~ 14.50초 (길이: 3.00초)
  2. 28.30초 ~ 31.30초 (길이: 3.00초)
  3. 45.70초 ~ 48.70초 (길이: 3.00초)
  4. 62.10초 ~ 65.10초 (길이: 3.00초)
  5. 89.40초 ~ 92.40초 (길이: 3.00초)

[Step 3/3] 하이라이트 영상 생성 중...
[Highlight] 하이라이트 영상 생성 중... (5개 구간)
[Highlight] 구간 1/5 추출 완료
[Highlight] 구간 2/5 추출 완료
...
[Highlight] 하이라이트 영상 생성 완료: ./output_highlight.mp4
✅ 하이라이트 영상 생성 완료: ./output_highlight.mp4

============================================================
🎉 테스트 완료!
============================================================
원본 크기: 125.43 MB
하이라이트 크기: 8.21 MB
압축률: 93.5%
============================================================

🧹 임시 파일 정리 완료
```

---

## 🎯 파라미터 튜닝

하이라이트가 너무 많거나 적을 때 조정할 수 있습니다.

### handler.py 수정

```python
# 1. 스윙 감지 민감도 조정
def analyze_video(proxy_path: str, velocity_threshold: float = 0.15):
    # 값을 높이면 → 강한 스윙만 감지 (하이라이트 감소)
    # 값을 낮추면 → 약한 스윙도 감지 (하이라이트 증가)

# 2. 하이라이트 구간 길이 조정
start_time = max(0, (swing_detected_frame / fps) - 1.0)  # 전 1초
end_time = min((swing_detected_frame / fps) + 2.0, ...)  # 후 2초

# 3. YOLO 신뢰도 조정
if (class_id == 32 or class_id == 43) and confidence > 0.3:
    # confidence 값을 낮추면 → 더 많은 공/라켓 감지
    # confidence 값을 높이면 → 확실한 것만 감지
```

---

## ❓ 문제 해결

### 🍎 Mac M1/M2/M3/M4 PyTorch 에러

```
_pickle.UnpicklingError: Weights only load failed.
Unsupported global: GLOBAL ultralytics.nn.tasks.DetectionModel
```

**해결 방법:**
✅ 이미 `handler.py`에 수정되어 있습니다! 최신 코드를 사용하세요.

수동으로 해결하려면:

```bash
# 최신 ultralytics 설치
pip install --upgrade ultralytics torch

# 또는 PyTorch 다운그레이드 (비권장)
pip install torch==2.5.1
```

자세한 내용은 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)를 참고하세요.

---

### 하이라이트를 찾지 못했어요

```
⚠️  하이라이트를 찾지 못했습니다.
```

**해결 방법:**

1. 테니스 스윙 동작이 명확한 영상인지 확인
2. `velocity_threshold` 값을 낮춰보기 (0.15 → 0.10)
3. 영상 해상도가 너무 낮지 않은지 확인 (최소 480p 권장)

### FFmpeg 에러

```
[Proxy] FFmpeg 에러: ...
```

**해결 방법:**

```bash
# FFmpeg 설치 확인
ffmpeg -version

# macOS
brew install ffmpeg

# Ubuntu
sudo apt-get install ffmpeg
```

### 패키지 설치 에러

```
ERROR: Could not find a version that satisfies the requirement ...
```

**해결 방법:**

```bash
# Python 버전 확인 (3.9 이상 필요)
python3 --version

# pip 업그레이드
pip install --upgrade pip

# 개별 설치 시도
pip install opencv-python-headless
pip install mediapipe
pip install ultralytics
```

### 메모리 부족

긴 영상 처리 시 메모리 부족이 발생할 수 있습니다.

**해결 방법:**

1. 영상을 짧게 자르기 (5-10분 단위)
2. 프록시 해상도 낮추기 (640:360 → 480:270)

---

## 📁 프로젝트 구조

```
tennis-worker/
├── test_videos/          # 테스트 영상 폴더
│   └── your_video.mp4
├── output/               # 결과물 저장 폴더
│   └── highlight.mp4
├── venv/                 # Python 가상환경
├── handler.py            # 핵심 로직
├── test_local_simple.py  # 로컬 테스트 스크립트 ⭐
├── setup_local.sh        # 환경 설정 스크립트 ⭐
└── requirements.txt      # Python 의존성
```

---

## 🎬 다음 단계

로컬 테스트가 성공했다면:

1. **Docker 이미지 빌드**

   ```bash
   docker build -t tennis-worker:latest .
   ```

2. **RunPod에 배포**

   ```bash
   ./deploy.sh
   ```

3. **FastAPI와 연동**
   - RunPod Endpoint URL 획득
   - FastAPI에서 RunPod API 호출

---

## 💡 팁

- 🎥 **첫 테스트는 짧은 영상으로**: 5분 이내 영상으로 빠르게 테스트
- 📊 **진행률 확인**: 터미널에서 실시간 진행률 확인 가능
- 🔧 **파라미터 실험**: 다양한 `velocity_threshold` 값으로 실험
- 💾 **결과물 확인**: 생성된 하이라이트 영상을 재생하여 품질 확인

---

## 📞 도움이 필요하신가요?

문제가 발생하면 다음 정보와 함께 이슈를 남겨주세요:

- 운영체제 및 버전
- Python 버전
- 에러 메시지 전체
- 사용한 영상의 특징 (길이, 해상도 등)
