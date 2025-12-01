# 변경 이력

## [1.0.1] - 2024-12-01

### 🐛 수정사항

#### Mac Apple Silicon (M1/M2/M3/M4) 호환성 개선

**문제:**

- PyTorch 2.6부터 `weights_only=True`가 기본값으로 변경됨
- YOLO 모델 로딩 시 `UnpicklingError` 발생
- Mac M 시리즈에서 테스트 불가

**해결:**

- YOLO 모델을 lazy loading 방식으로 변경
- `torch.load`를 패치하여 `weights_only=False`로 강제 설정
- 신뢰할 수 있는 ultralytics 모델이므로 안전함

**변경된 파일:**

- `handler.py`: `get_yolo_model()` 함수 추가 및 lazy loading 구현
- `detect_ball_in_frame()`: yolo_model 파라미터 제거

#### Docker 크로스 플랫폼 빌드 자동화

**문제:**

- Mac M 시리즈에서 빌드한 이미지가 RunPod(AMD64)에서 실행 불가
- "Exec format error" 발생

**해결:**

- `deploy.sh`에 자동 아키텍처 감지 추가
- Apple Silicon 감지 시 자동으로 `--platform linux/amd64` 적용

**변경된 파일:**

- `deploy.sh`: 아키텍처 자동 감지 로직 추가
- `README.md`: Mac 사용자 주의사항 추가

### 📚 문서 추가

- `TROUBLESHOOTING.md`: 상세한 문제 해결 가이드
- `debug_info.sh`: 시스템 정보 수집 스크립트
- `CHANGELOG.md`: 변경 이력 문서

### 🔧 개선사항

- 에러 메시지 개선
- 로깅 추가 (`[YOLO] 모델 로드 완료`)
- 문서 업데이트 (Mac 관련 내용 추가)

---

## [1.0.0] - 2024-12-01

### ✨ 초기 릴리스

#### 핵심 기능

- **S3 연동**: AWS S3 다운로드/업로드
- **프록시 생성**: FFmpeg를 통한 360p 저화질 프록시
- **AI 분석**:
  - MediaPipe: 포즈 추정 및 손목 속도 계산
  - YOLOv8 Nano: 공/라켓 감지
- **하이라이트 편집**: 원본 화질 유지하며 구간 추출 및 병합

#### 파일 구조

**핵심 파일:**

- `handler.py`: 메인 로직
- `requirements.txt`: Python 의존성
- `Dockerfile`: Docker 이미지 설정

**테스트 파일:**

- `test_local_simple.py`: 로컬 테스트 (S3 없이)
- `test_local.py`: S3 연동 테스트
- `demo.sh`: 원클릭 데모

**배포 파일:**

- `setup_local.sh`: 로컬 환경 자동 설정
- `deploy.sh`: RunPod 배포 자동화

**문서:**

- `README.md`: 전체 가이드
- `QUICKSTART.md`: 3분 빠른 시작
- `LOCAL_TEST.md`: 로컬 테스트 상세 가이드
- `PROJECT_SUMMARY.md`: 프로젝트 요약

#### 기술 스택

- Python 3.9+
- MediaPipe 0.10.9
- YOLOv8 (Ultralytics 8.1.0)
- OpenCV 4.9.0
- FFmpeg
- Boto3 1.34.0
- RunPod SDK

#### 성능

- 5분 영상: ~45초 처리
- 30분 영상: ~4분 처리
- 1시간 영상: ~8분 처리

#### 비용

- RunPod CPU: 5분 영상 약 13원
- 사용하지 않을 때: 0원

---

## 향후 계획

### v1.1.0 (예정)

- [ ] 다양한 카메라 각도 지원
- [ ] 하이라이트 우선순위 점수
- [ ] 진행률 실시간 업데이트 (Webhook)

### v1.2.0 (예정)

- [ ] 복식 경기 지원
- [ ] 자동 자막 추가
- [ ] 슬로우 모션 효과

### v2.0.0 (예정)

- [ ] 경기 분석 리포트
- [ ] 선수별 통계
- [ ] 실시간 스트리밍 분석
