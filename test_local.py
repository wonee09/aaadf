# 로컬에서만 쓸 테스트용 실행 파일
# RunPod 없이 handler.py의 process_video 함수를 직접 테스트합니다.

import sys
import os

# handler 모듈 import
from handler import process_video

def test_local():
    """
    로컬 환경에서 handler.py를 테스트합니다.
    실제 S3 URL을 넣어서 테스트하거나, 로컬 파일로 테스트할 수 있습니다.
    """
    
    # 테스트용 입력 데이터
    # 실제 S3 URL로 변경하거나, 로컬 테스트용 영상 경로를 사용하세요
    test_job = {
        "input": {
            "video_url": "s3://your-bucket/test-video.mp4",  # 여기에 실제 S3 URL 입력
            "output_bucket": "tennis-highlights",
            "output_key": "test/highlight_output.mp4"
        }
    }
    
    print("=" * 60)
    print("로컬 테스트 시작")
    print("=" * 60)
    print(f"입력 URL: {test_job['input']['video_url']}")
    print(f"출력 버킷: {test_job['input']['output_bucket']}")
    print(f"출력 키: {test_job['input']['output_key']}")
    print("=" * 60)
    print()
    
    # AWS 자격증명 확인
    if not os.getenv('AWS_ACCESS_KEY_ID'):
        print("[Warning] AWS_ACCESS_KEY_ID 환경변수가 설정되지 않았습니다.")
        print("S3 접근을 위해 AWS 자격증명을 설정해주세요:")
        print("  export AWS_ACCESS_KEY_ID=your_access_key")
        print("  export AWS_SECRET_ACCESS_KEY=your_secret_key")
        print("  export AWS_DEFAULT_REGION=ap-northeast-2")
        print()
    
    # 함수 실행
    try:
        result = process_video(test_job)
        
        print()
        print("=" * 60)
        print("테스트 결과")
        print("=" * 60)
        print(f"상태: {result.get('status', 'unknown')}")
        
        if result.get('error'):
            print(f"에러: {result['error']}")
        else:
            print(f"결과 URL: {result.get('result_url', 'N/A')}")
            print(f"하이라이트 개수: {result.get('highlights_count', 0)}")
            
            if result.get('highlights'):
                print("\n하이라이트 구간:")
                for idx, highlight in enumerate(result['highlights'], 1):
                    print(f"  {idx}. {highlight['start']:.2f}초 ~ {highlight['end']:.2f}초")
        
        print("=" * 60)
        
    except Exception as e:
        print(f"\n[Error] 테스트 실패: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # 사용법 출력
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help']:
        print("사용법:")
        print("  python test_local.py")
        print()
        print("환경변수 설정 (필수):")
        print("  export AWS_ACCESS_KEY_ID=your_access_key")
        print("  export AWS_SECRET_ACCESS_KEY=your_secret_key")
        print("  export AWS_DEFAULT_REGION=ap-northeast-2")
        print()
        print("test_local.py 파일 내부의 test_job 변수를 수정하여")
        print("테스트할 S3 URL과 출력 경로를 설정하세요.")
        sys.exit(0)
    
    test_local()