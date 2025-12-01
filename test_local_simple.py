#!/usr/bin/env python3
"""
로컬 파일로 간단하게 테스트하는 스크립트
S3 없이 로컬 영상 파일로 전체 파이프라인을 테스트합니다.
"""

import sys
import os
import tempfile
import shutil
from pathlib import Path

# handler 모듈에서 필요한 함수들만 import
from handler import (
    create_proxy_video,
    analyze_video,
    create_highlight_video
)


def test_with_local_file(video_path: str, output_path: str = None):
    """
    로컬 영상 파일로 전체 파이프라인을 테스트합니다.
    
    Args:
        video_path: 테스트할 로컬 영상 파일 경로
        output_path: 결과물 저장 경로 (기본값: ./output_highlight.mp4)
    """
    
    # 입력 파일 확인
    if not os.path.exists(video_path):
        print(f"❌ 파일을 찾을 수 없습니다: {video_path}")
        return False
    
    if output_path is None:
        output_path = "./output_highlight.mp4"
    
    print("=" * 60)
    print("🎾 테니스 하이라이트 로컬 테스트")
    print("=" * 60)
    print(f"입력 파일: {video_path}")
    print(f"출력 파일: {output_path}")
    print("=" * 60)
    print()
    
    # 임시 작업 디렉토리 생성
    work_dir = tempfile.mkdtemp()
    proxy_path = os.path.join(work_dir, "proxy.mp4")
    
    try:
        # 1. 프록시 영상 생성
        print("[Step 1/3] 프록시 영상 생성 중...")
        if not create_proxy_video(video_path, proxy_path):
            print("❌ 프록시 영상 생성 실패")
            return False
        print("✅ 프록시 영상 생성 완료\n")
        
        # 2. AI 분석 (MediaPipe + YOLO)
        print("[Step 2/3] AI 분석 중 (MediaPipe + YOLO)...")
        highlights = analyze_video(proxy_path)
        
        if not highlights:
            print("⚠️  하이라이트를 찾지 못했습니다.")
            print("\n💡 팁:")
            print("  - 테니스 스윙 동작이 명확한 영상을 사용하세요")
            print("  - velocity_threshold 값을 낮춰보세요 (기본값: 0.15)")
            return False
        
        print(f"✅ {len(highlights)}개의 하이라이트 발견!\n")
        
        # 하이라이트 구간 출력
        print("📋 하이라이트 구간:")
        for idx, (start, end) in enumerate(highlights, 1):
            duration = end - start
            print(f"  {idx}. {start:.2f}초 ~ {end:.2f}초 (길이: {duration:.2f}초)")
        print()
        
        # 3. 하이라이트 영상 생성
        print("[Step 3/3] 하이라이트 영상 생성 중...")
        if not create_highlight_video(video_path, highlights, output_path):
            print("❌ 하이라이트 영상 생성 실패")
            return False
        
        print(f"✅ 하이라이트 영상 생성 완료: {output_path}\n")
        
        # 파일 크기 확인
        input_size = os.path.getsize(video_path) / (1024 * 1024)  # MB
        output_size = os.path.getsize(output_path) / (1024 * 1024)  # MB
        
        print("=" * 60)
        print("🎉 테스트 완료!")
        print("=" * 60)
        print(f"원본 크기: {input_size:.2f} MB")
        print(f"하이라이트 크기: {output_size:.2f} MB")
        print(f"압축률: {(1 - output_size/input_size) * 100:.1f}%")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ 에러 발생: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # 임시 파일 정리
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir)
            print("\n🧹 임시 파일 정리 완료")


def main():
    """메인 함수"""
    
    # 사용법 출력
    if len(sys.argv) < 2 or sys.argv[1] in ['-h', '--help']:
        print("=" * 60)
        print("🎾 테니스 하이라이트 로컬 테스트")
        print("=" * 60)
        print("\n사용법:")
        print("  python test_local_simple.py <입력_영상_경로> [출력_경로]")
        print("\n예시:")
        print("  python test_local_simple.py ./test.mp4")
        print("  python test_local_simple.py ./test.mp4 ./my_highlight.mp4")
        print("\n필수 조건:")
        print("  - FFmpeg 설치 필요")
        print("  - Python 패키지: opencv-python, mediapipe, ultralytics")
        print("\n설치:")
        print("  pip install -r requirements.txt")
        print("=" * 60)
        sys.exit(0)
    
    # 인자 파싱
    video_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    # 테스트 실행
    success = test_with_local_file(video_path, output_path)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

