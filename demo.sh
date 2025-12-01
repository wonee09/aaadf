#!/bin/bash

# 데모 실행 스크립트 - 한 번에 모든 것을 실행합니다

set -e

# 색상 정의
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}🎾 테니스 하이라이트 데모${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 1. 가상환경 확인
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}가상환경이 없습니다. setup_local.sh를 먼저 실행하세요.${NC}"
    echo -e "${BLUE}실행: ./setup_local.sh${NC}"
    exit 1
fi

# 2. 가상환경 활성화
echo -e "${BLUE}가상환경 활성화 중...${NC}"
source venv/bin/activate

# 3. 테스트 영상 확인
if [ ! -d "test_videos" ] || [ -z "$(ls -A test_videos 2>/dev/null)" ]; then
    echo ""
    echo -e "${YELLOW}⚠️  test_videos 폴더에 영상 파일이 없습니다.${NC}"
    echo ""
    echo -e "${BLUE}테스트 영상을 준비해주세요:${NC}"
    echo -e "  1. test_videos 폴더에 테니스 영상 복사"
    echo -e "  2. 다시 이 스크립트 실행"
    echo ""
    echo -e "${YELLOW}예시:${NC}"
    echo -e "  cp /path/to/your/tennis.mp4 ./test_videos/"
    echo ""
    exit 1
fi

# 4. 첫 번째 영상 파일 찾기
VIDEO_FILE=$(find test_videos -type f \( -name "*.mp4" -o -name "*.avi" -o -name "*.mov" -o -name "*.mkv" \) | head -n 1)

if [ -z "$VIDEO_FILE" ]; then
    echo -e "${YELLOW}⚠️  지원하는 영상 파일을 찾을 수 없습니다.${NC}"
    echo -e "${BLUE}지원 형식: .mp4, .avi, .mov, .mkv${NC}"
    exit 1
fi

echo -e "${GREEN}✅ 테스트 영상 발견: $VIDEO_FILE${NC}"
echo ""

# 5. 출력 디렉토리 생성
mkdir -p output

# 6. 데모 실행
OUTPUT_FILE="./output/demo_highlight_$(date +%Y%m%d_%H%M%S).mp4"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}데모 시작${NC}"
echo -e "${BLUE}========================================${NC}"
echo -e "입력: ${YELLOW}$VIDEO_FILE${NC}"
echo -e "출력: ${YELLOW}$OUTPUT_FILE${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

python test_local_simple.py "$VIDEO_FILE" "$OUTPUT_FILE"

# 7. 결과 확인
if [ -f "$OUTPUT_FILE" ]; then
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}🎉 데모 완료!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "${BLUE}결과물 위치:${NC}"
    echo -e "  ${YELLOW}$OUTPUT_FILE${NC}"
    echo ""
    echo -e "${BLUE}결과물 재생:${NC}"
    
    # OS에 따라 재생 명령어 제안
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo -e "  ${GREEN}open $OUTPUT_FILE${NC}"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo -e "  ${GREEN}xdg-open $OUTPUT_FILE${NC}"
    else
        echo -e "  영상 플레이어로 파일을 열어보세요"
    fi
    echo ""
    echo -e "${GREEN}========================================${NC}"
else
    echo ""
    echo -e "${YELLOW}⚠️  결과물이 생성되지 않았습니다.${NC}"
    echo -e "${BLUE}위의 로그를 확인해주세요.${NC}"
fi

