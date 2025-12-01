#!/bin/bash

# 디버그 정보 수집 스크립트

echo "=========================================="
echo "🔍 시스템 디버그 정보"
echo "=========================================="
echo ""

echo "📅 수집 시간: $(date)"
echo ""

echo "=========================================="
echo "1. 시스템 정보"
echo "=========================================="
uname -a
echo ""

echo "아키텍처: $(uname -m)"
echo "OS: $(uname -s)"
echo ""

if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "macOS 버전:"
    sw_vers
    echo ""
    
    echo "프로세서:"
    sysctl -n machdep.cpu.brand_string
    echo ""
fi

echo "=========================================="
echo "2. Python 정보"
echo "=========================================="
if command -v python3 &> /dev/null; then
    python3 --version
    echo "Python 경로: $(which python3)"
else
    echo "❌ Python3가 설치되지 않았습니다."
fi
echo ""

if [ -d "venv" ]; then
    echo "가상환경: ✅ 존재함"
    if [ -f "venv/bin/python" ]; then
        echo "가상환경 Python: $(venv/bin/python --version)"
    fi
else
    echo "가상환경: ❌ 없음"
fi
echo ""

echo "=========================================="
echo "3. 주요 패키지 버전"
echo "=========================================="
if [ -d "venv" ] && [ -f "venv/bin/pip" ]; then
    source venv/bin/activate
    echo "torch: $(pip show torch 2>/dev/null | grep Version | cut -d' ' -f2 || echo '미설치')"
    echo "ultralytics: $(pip show ultralytics 2>/dev/null | grep Version | cut -d' ' -f2 || echo '미설치')"
    echo "mediapipe: $(pip show mediapipe 2>/dev/null | grep Version | cut -d' ' -f2 || echo '미설치')"
    echo "opencv-python: $(pip show opencv-python-headless 2>/dev/null | grep Version | cut -d' ' -f2 || echo '미설치')"
    echo "boto3: $(pip show boto3 2>/dev/null | grep Version | cut -d' ' -f2 || echo '미설치')"
    echo "runpod: $(pip show runpod 2>/dev/null | grep Version | cut -d' ' -f2 || echo '미설치')"
    deactivate
else
    echo "⚠️  가상환경이 활성화되지 않았습니다."
fi
echo ""

echo "=========================================="
echo "4. FFmpeg 정보"
echo "=========================================="
if command -v ffmpeg &> /dev/null; then
    ffmpeg -version | head -n1
    echo "FFmpeg 경로: $(which ffmpeg)"
else
    echo "❌ FFmpeg가 설치되지 않았습니다."
fi
echo ""

echo "=========================================="
echo "5. Docker 정보"
echo "=========================================="
if command -v docker &> /dev/null; then
    docker --version
    echo "Docker 경로: $(which docker)"
    echo ""
    
    echo "Docker 실행 상태:"
    if docker info &> /dev/null; then
        echo "✅ Docker가 실행 중입니다."
        echo ""
        echo "Docker 리소스:"
        docker info 2>/dev/null | grep -E "CPUs|Total Memory|Architecture"
    else
        echo "❌ Docker가 실행되지 않았습니다."
    fi
else
    echo "❌ Docker가 설치되지 않았습니다."
fi
echo ""

echo "=========================================="
echo "6. 디스크 공간"
echo "=========================================="
df -h . | head -n2
echo ""

echo "=========================================="
echo "7. 메모리 정보"
echo "=========================================="
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "총 메모리: $(sysctl -n hw.memsize | awk '{print $1/1024/1024/1024 " GB"}')"
    vm_stat | head -n5
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    free -h
else
    echo "메모리 정보를 가져올 수 없습니다."
fi
echo ""

echo "=========================================="
echo "8. 프로젝트 파일 확인"
echo "=========================================="
echo "필수 파일:"
[ -f "handler.py" ] && echo "✅ handler.py" || echo "❌ handler.py"
[ -f "requirements.txt" ] && echo "✅ requirements.txt" || echo "❌ requirements.txt"
[ -f "Dockerfile" ] && echo "✅ Dockerfile" || echo "❌ Dockerfile"
[ -f "test_local_simple.py" ] && echo "✅ test_local_simple.py" || echo "❌ test_local_simple.py"
echo ""

echo "디렉토리:"
[ -d "test_videos" ] && echo "✅ test_videos/" || echo "❌ test_videos/"
[ -d "output" ] && echo "✅ output/" || echo "❌ output/"
[ -d "venv" ] && echo "✅ venv/" || echo "❌ venv/"
echo ""

echo "=========================================="
echo "9. AWS 설정 (민감 정보 제외)"
echo "=========================================="
if [ -n "$AWS_ACCESS_KEY_ID" ]; then
    echo "AWS_ACCESS_KEY_ID: ✅ 설정됨 (${AWS_ACCESS_KEY_ID:0:4}****)"
else
    echo "AWS_ACCESS_KEY_ID: ❌ 미설정"
fi

if [ -n "$AWS_SECRET_ACCESS_KEY" ]; then
    echo "AWS_SECRET_ACCESS_KEY: ✅ 설정됨 (****)"
else
    echo "AWS_SECRET_ACCESS_KEY: ❌ 미설정"
fi

if [ -n "$AWS_DEFAULT_REGION" ]; then
    echo "AWS_DEFAULT_REGION: ✅ $AWS_DEFAULT_REGION"
else
    echo "AWS_DEFAULT_REGION: ❌ 미설정"
fi
echo ""

echo "=========================================="
echo "10. 네트워크 연결 테스트"
echo "=========================================="
echo "GitHub 연결:"
if ping -c 1 github.com &> /dev/null; then
    echo "✅ GitHub 연결 가능"
else
    echo "❌ GitHub 연결 실패"
fi

echo "Docker Hub 연결:"
if ping -c 1 hub.docker.com &> /dev/null; then
    echo "✅ Docker Hub 연결 가능"
else
    echo "❌ Docker Hub 연결 실패"
fi
echo ""

echo "=========================================="
echo "✅ 디버그 정보 수집 완료"
echo "=========================================="
echo ""
echo "이 정보를 이슈 제보 시 함께 첨부해주세요:"
echo "  ./debug_info.sh > debug_output.txt"
echo ""

