# ⚡ 빠른 시작 가이드

3분 안에 테니스 하이라이트 추출을 테스트해보세요!

## 🎯 3단계로 시작하기

### 1️⃣ 환경 설정 (1분)

```bash
./setup_local.sh
```

이 명령어 하나로 모든 설정이 완료됩니다!

### 2️⃣ 테스트 영상 준비 (30초)

```bash
# 테니스 영상을 test_videos 폴더에 복사
cp /path/to/your/tennis_video.mp4 ./test_videos/
```

### 3️⃣ 실행! (1분)

```bash
./demo.sh
```

끝! 🎉

---

## 📋 전체 명령어 (복사해서 사용)

```bash
# 1. 환경 설정
./setup_local.sh

# 2. 영상 준비
cp your_tennis_video.mp4 ./test_videos/

# 3. 데모 실행
./demo.sh
```

---

## 🎬 수동 실행 (더 세밀한 제어)

```bash
# 가상환경 활성화
source venv/bin/activate

# 특정 파일로 실행
python test_local_simple.py ./test_videos/match.mp4

# 출력 경로 지정
python test_local_simple.py ./test_videos/match.mp4 ./output/my_highlight.mp4
```

---

## ❓ 문제 해결

### FFmpeg가 없다고 나와요

```bash
# macOS
brew install ffmpeg

# Ubuntu
sudo apt-get install ffmpeg
```

### Python 패키지 에러

```bash
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 하이라이트를 못 찾아요

테니스 스윙이 명확한 영상을 사용하거나, `handler.py`에서 `velocity_threshold` 값을 낮춰보세요 (0.15 → 0.10).

---

## 📖 더 자세한 내용

- **로컬 테스트**: [LOCAL_TEST.md](LOCAL_TEST.md)
- **전체 문서**: [README.md](README.md)
- **배포 가이드**: README.md의 "RunPod에 배포" 섹션

---

## 🚀 다음 단계

로컬 테스트가 성공했다면:

1. **Docker 이미지 빌드**
   ```bash
   docker build -t tennis-worker .
   ```

2. **RunPod에 배포**
   ```bash
   ./deploy.sh
   ```

3. **프로덕션 사용**
   - FastAPI 서버와 연동
   - 실제 사용자 영상 처리

---

## 💡 팁

- ✅ 첫 테스트는 **5분 이내 짧은 영상**으로
- ✅ **720p 이상 해상도** 권장
- ✅ 스윙 동작이 **명확하게 보이는** 영상 사용
- ✅ 결과물은 `output/` 폴더에 저장됨

즐거운 코딩 되세요! 🎾

