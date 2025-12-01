#!/bin/bash

# 테니스 하이라이트 Worker 배포 스크립트

set -e  # 에러 발생 시 즉시 중단

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}테니스 하이라이트 Worker 배포${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 1. Docker Hub 사용자명 확인
if [ -z "$DOCKER_USERNAME" ]; then
    echo -e "${YELLOW}Docker Hub 사용자명을 입력하세요:${NC}"
    read DOCKER_USERNAME
fi

IMAGE_NAME="$DOCKER_USERNAME/tennis-worker"
VERSION=${1:-latest}  # 첫 번째 인자로 버전 지정 가능, 기본값은 latest

echo -e "${GREEN}[1/4] Docker 이미지 빌드 중...${NC}"

# Mac M 시리즈 감지
ARCH=$(uname -m)
if [[ "$ARCH" == "arm64" ]]; then
    echo -e "${YELLOW}⚠️  Apple Silicon (M1/M2/M3/M4) 감지${NC}"
    echo -e "${YELLOW}   RunPod 호환을 위해 linux/amd64 플랫폼으로 빌드합니다...${NC}"
    docker build --platform linux/amd64 -t $IMAGE_NAME:$VERSION .
else
    echo -e "${GREEN}Intel/AMD 아키텍처 감지${NC}"
    docker build -t $IMAGE_NAME:$VERSION .
fi

echo ""
echo -e "${GREEN}[2/4] Docker Hub 로그인 확인...${NC}"
if ! docker info | grep -q "Username"; then
    echo -e "${YELLOW}Docker Hub에 로그인이 필요합니다.${NC}"
    docker login
fi

echo ""
echo -e "${GREEN}[3/4] Docker 이미지 푸시 중...${NC}"
docker push $IMAGE_NAME:$VERSION

# latest 태그도 함께 푸시 (버전이 latest가 아닌 경우)
if [ "$VERSION" != "latest" ]; then
    echo -e "${GREEN}[3.5/4] latest 태그도 푸시 중...${NC}"
    docker tag $IMAGE_NAME:$VERSION $IMAGE_NAME:latest
    docker push $IMAGE_NAME:latest
fi

echo ""
echo -e "${GREEN}[4/4] 배포 완료!${NC}"
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}배포된 이미지:${NC}"
echo -e "  ${YELLOW}$IMAGE_NAME:$VERSION${NC}"
if [ "$VERSION" != "latest" ]; then
    echo -e "  ${YELLOW}$IMAGE_NAME:latest${NC}"
fi
echo ""
echo -e "${GREEN}RunPod 설정:${NC}"
echo -e "  1. https://www.runpod.io/ 접속"
echo -e "  2. Serverless → New Endpoint 클릭"
echo -e "  3. Container Image: ${YELLOW}$IMAGE_NAME:$VERSION${NC}"
echo -e "  4. Environment Variables 설정:"
echo -e "     - AWS_ACCESS_KEY_ID"
echo -e "     - AWS_SECRET_ACCESS_KEY"
echo -e "     - AWS_DEFAULT_REGION"
echo -e "  5. Deploy 클릭"
echo -e "${GREEN}========================================${NC}"

