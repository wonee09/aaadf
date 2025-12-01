#!/bin/bash

# 로컬 개발 환경 설정 스크립트

set -e

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}🎾 테니스 하이라이트 로컬 환경 설정${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 1. Python 버전 확인
echo -e "${BLUE}[1/5] Python 버전 확인 중...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python3가 설치되지 않았습니다.${NC}"
    echo -e "${YELLOW}Python 3.9 이상을 설치해주세요.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✅ Python $PYTHON_VERSION 감지${NC}"
echo ""

# 2. FFmpeg 확인
echo -e "${BLUE}[2/5] FFmpeg 확인 중...${NC}"
if ! command -v ffmpeg &> /dev/null; then
    echo -e "${YELLOW}⚠️  FFmpeg가 설치되지 않았습니다.${NC}"
    echo ""
    echo -e "${YELLOW}설치 방법:${NC}"
    echo -e "  macOS:   ${GREEN}brew install ffmpeg${NC}"
    echo -e "  Ubuntu:  ${GREEN}sudo apt-get install ffmpeg${NC}"
    echo -e "  Windows: ${GREEN}https://ffmpeg.org/download.html${NC}"
    echo ""
    read -p "FFmpeg 설치 후 Enter를 눌러 계속하세요..."
else
    FFMPEG_VERSION=$(ffmpeg -version | head -n1 | cut -d' ' -f3)
    echo -e "${GREEN}✅ FFmpeg $FFMPEG_VERSION 감지${NC}"
fi
echo ""

# 3. 가상환경 생성
echo -e "${BLUE}[3/5] Python 가상환경 설정 중...${NC}"
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}가상환경을 생성합니다...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✅ 가상환경 생성 완료${NC}"
else
    echo -e "${GREEN}✅ 기존 가상환경 발견${NC}"
fi
echo ""

# 4. 가상환경 활성화 및 패키지 설치
echo -e "${BLUE}[4/5] Python 패키지 설치 중...${NC}"
source venv/bin/activate

echo -e "${YELLOW}pip 업그레이드 중...${NC}"
pip install --upgrade pip > /dev/null 2>&1

echo -e "${YELLOW}의존성 패키지 설치 중... (시간이 걸릴 수 있습니다)${NC}"
pip install -r requirements.txt

echo -e "${GREEN}✅ 패키지 설치 완료${NC}"
echo ""

# 5. 테스트 디렉토리 생성
echo -e "${BLUE}[5/5] 테스트 디렉토리 생성 중...${NC}"
mkdir -p test_videos
mkdir -p output

echo -e "${GREEN}✅ 디렉토리 생성 완료${NC}"
echo ""

# 완료 메시지
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}🎉 로컬 환경 설정 완료!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}다음 단계:${NC}"
echo ""
echo -e "1. 가상환경 활성화:"
echo -e "   ${GREEN}source venv/bin/activate${NC}"
echo ""
echo -e "2. 테스트 영상 준비:"
echo -e "   ${GREEN}./test_videos/${NC} 폴더에 테니스 영상 파일을 넣으세요"
echo ""
echo -e "3. 테스트 실행:"
echo -e "   ${GREEN}python test_local_simple.py ./test_videos/your_video.mp4${NC}"
echo ""
echo -e "${BLUE}💡 샘플 영상이 필요하신가요?${NC}"
echo -e "   유튜브에서 테니스 영상을 다운로드하거나"
echo -e "   직접 촬영한 영상을 사용하세요."
echo ""
echo -e "${GREEN}========================================${NC}"

