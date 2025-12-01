# 실제 AI/FFmpeg 로직 (RunPod이 실행할 파일)
import runpod
import os
import time
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import List, Tuple
import cv2
import numpy as np
import mediapipe as mp
from ultralytics import YOLO
import boto3
from botocore.exceptions import ClientError
from urllib.parse import urlparse

# MediaPipe 초기화
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    static_image_mode=False,
    model_complexity=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# YOLO 모델은 필요할 때 로드 (lazy loading)
yolo_model = None

def get_yolo_model():
    """
    YOLO 모델을 lazy loading으로 로드합니다.
    PyTorch 2.6+ 호환성 문제를 우회합니다.
    """
    global yolo_model
    if yolo_model is None:
        # PyTorch 2.6+ weights_only 이슈 우회
        import torch
        original_load = torch.load
        
        def patched_load(f, map_location=None, pickle_module=None, *, weights_only=None, **kwargs):
            # weights_only를 False로 강제 설정 (신뢰할 수 있는 ultralytics 모델)
            return original_load(f, map_location=map_location, pickle_module=pickle_module, 
                               weights_only=False, **kwargs)
        
        # torch.load를 패치
        torch.load = patched_load
        
        try:
            yolo_model = YOLO('yolov8n.pt')  # Nano 모델
            print("[YOLO] 모델 로드 완료")
        finally:
            # 원래 함수로 복원
            torch.load = original_load
    
    return yolo_model

# S3 클라이언트 초기화
s3_client = boto3.client('s3')


def download_from_s3(s3_url: str, local_path: str) -> bool:
    """
    S3에서 파일을 다운로드합니다.
    
    Args:
        s3_url: S3 URL (s3://bucket/key 또는 https://... 형식)
        local_path: 로컬 저장 경로
    
    Returns:
        성공 여부
    """
    try:
        print(f"[S3 Download] 다운로드 시작: {s3_url}")
        
        # URL 파싱
        if s3_url.startswith('s3://'):
            parsed = urlparse(s3_url)
            bucket = parsed.netloc
            key = parsed.path.lstrip('/')
        elif 's3.amazonaws.com' in s3_url or 's3-' in s3_url:
            # https://bucket.s3.region.amazonaws.com/key 형식
            parts = s3_url.split('/')
            bucket = parts[2].split('.')[0]
            key = '/'.join(parts[3:])
        else:
            print(f"[S3 Download] 지원하지 않는 URL 형식: {s3_url}")
            return False
        
        s3_client.download_file(bucket, key, local_path)
        print(f"[S3 Download] 다운로드 완료: {local_path}")
        return True
    
    except ClientError as e:
        print(f"[S3 Download] 에러 발생: {e}")
        return False


def upload_to_s3(local_path: str, bucket: str, key: str) -> str:
    """
    S3에 파일을 업로드합니다.
    
    Args:
        local_path: 로컬 파일 경로
        bucket: S3 버킷 이름
        key: S3 키 (경로)
    
    Returns:
        S3 URL
    """
    try:
        print(f"[S3 Upload] 업로드 시작: {local_path} -> s3://{bucket}/{key}")
        s3_client.upload_file(local_path, bucket, key)
        s3_url = f"s3://{bucket}/{key}"
        print(f"[S3 Upload] 업로드 완료: {s3_url}")
        return s3_url
    
    except ClientError as e:
        print(f"[S3 Upload] 에러 발생: {e}")
        return None


def create_proxy_video(input_path: str, output_path: str, resolution: str = "640:360") -> bool:
    """
    FFmpeg를 사용하여 저화질 프록시 영상을 생성합니다.
    
    Args:
        input_path: 원본 영상 경로
        output_path: 프록시 영상 저장 경로
        resolution: 해상도 (기본값: 640x360)
    
    Returns:
        성공 여부
    """
    try:
        print(f"[Proxy] 프록시 영상 생성 중... (해상도: {resolution})")
        
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-vf', f'scale={resolution}',
            '-c:v', 'libx264',
            '-preset', 'ultrafast',
            '-crf', '28',
            '-an',  # 오디오 제거 (분석에 불필요)
            '-y',   # 덮어쓰기
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"[Proxy] 프록시 영상 생성 완료: {output_path}")
            return True
        else:
            print(f"[Proxy] FFmpeg 에러: {result.stderr}")
            return False
    
    except Exception as e:
        print(f"[Proxy] 예외 발생: {e}")
        return False


def calculate_wrist_velocity(pose_landmarks, prev_landmarks, fps: float) -> float:
    """
    손목 속도를 계산합니다 (스윙 감지용).
    
    Args:
        pose_landmarks: 현재 프레임의 포즈 랜드마크
        prev_landmarks: 이전 프레임의 포즈 랜드마크
        fps: 영상 FPS
    
    Returns:
        손목 속도 (픽셀/초)
    """
    if not pose_landmarks or not prev_landmarks:
        return 0.0
    
    # 오른손 손목 (16번 랜드마크)
    right_wrist = pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_WRIST]
    prev_right_wrist = prev_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_WRIST]
    
    # 거리 계산 (정규화된 좌표 기준)
    dx = right_wrist.x - prev_right_wrist.x
    dy = right_wrist.y - prev_right_wrist.y
    distance = np.sqrt(dx**2 + dy**2)
    
    # 속도 = 거리 / 시간
    velocity = distance * fps
    
    return velocity


def detect_ball_in_frame(frame: np.ndarray) -> bool:
    """
    YOLO를 사용하여 프레임에서 공(sports ball)을 감지합니다.
    
    Args:
        frame: 영상 프레임
    
    Returns:
        공 감지 여부
    """
    model = get_yolo_model()  # lazy loading
    results = model(frame, verbose=False)
    
    # COCO 데이터셋에서 sports ball은 클래스 32번
    for result in results:
        boxes = result.boxes
        for box in boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            
            # sports ball (32) 또는 tennis racket (43) 감지
            if (class_id == 32 or class_id == 43) and confidence > 0.3:
                return True
    
    return False


def analyze_video(proxy_path: str, velocity_threshold: float = 0.15) -> List[Tuple[float, float]]:
    """
    프록시 영상을 분석하여 하이라이트 구간을 추출합니다.
    
    Args:
        proxy_path: 프록시 영상 경로
        velocity_threshold: 스윙 감지 임계값
    
    Returns:
        하이라이트 구간 리스트 [(시작시간, 종료시간), ...]
    """
    print(f"[Analysis] 영상 분석 시작: {proxy_path}")
    
    cap = cv2.VideoCapture(proxy_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"[Analysis] FPS: {fps}, 총 프레임: {total_frames}")
    
    highlights = []
    prev_landmarks = None
    frame_idx = 0
    swing_detected_frame = None
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_idx += 1
        current_time = frame_idx / fps
        
        # 진행률 출력 (10% 단위)
        if frame_idx % (total_frames // 10) == 0:
            progress = (frame_idx / total_frames) * 100
            print(f"[Analysis] 진행률: {progress:.1f}%")
        
        # MediaPipe로 포즈 감지
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)
        
        if results.pose_landmarks:
            # 손목 속도 계산
            velocity = calculate_wrist_velocity(results.pose_landmarks, prev_landmarks, fps)
            
            # 스윙 감지 (임계값 초과)
            if velocity > velocity_threshold:
                swing_detected_frame = frame_idx
                print(f"[Analysis] 스윙 감지! 시간: {current_time:.2f}초, 속도: {velocity:.3f}")
            
            # 스윙 감지 후 0.5초 이내에 공 검증
            if swing_detected_frame and (frame_idx - swing_detected_frame) < fps * 0.5:
                has_ball = detect_ball_in_frame(frame)
                
                if has_ball:
                    # 하이라이트 구간 추가 (스윙 전 1초 ~ 후 2초)
                    start_time = max(0, (swing_detected_frame / fps) - 1.0)
                    end_time = min((swing_detected_frame / fps) + 2.0, total_frames / fps)
                    
                    highlights.append((start_time, end_time))
                    print(f"[Analysis] ✅ 하이라이트 추가: {start_time:.2f}초 ~ {end_time:.2f}초")
                    
                    swing_detected_frame = None  # 리셋
            
            prev_landmarks = results.pose_landmarks
    
    cap.release()
    print(f"[Analysis] 분석 완료! 총 {len(highlights)}개 하이라이트 발견")
    
    return highlights


def create_highlight_video(original_path: str, highlights: List[Tuple[float, float]], output_path: str) -> bool:
    """
    원본 영상에서 하이라이트 구간만 추출하여 새로운 영상을 생성합니다.
    
    Args:
        original_path: 원본 영상 경로
        highlights: 하이라이트 구간 리스트
        output_path: 출력 영상 경로
    
    Returns:
        성공 여부
    """
    if not highlights:
        print("[Highlight] 하이라이트가 없습니다.")
        return False
    
    try:
        print(f"[Highlight] 하이라이트 영상 생성 중... ({len(highlights)}개 구간)")
        
        # 임시 디렉토리에 각 구간을 개별 파일로 저장
        temp_dir = tempfile.mkdtemp()
        segment_files = []
        concat_list_path = os.path.join(temp_dir, 'concat_list.txt')
        
        for idx, (start, end) in enumerate(highlights):
            segment_path = os.path.join(temp_dir, f'segment_{idx}.mp4')
            
            cmd = [
                'ffmpeg',
                '-i', original_path,
                '-ss', str(start),
                '-to', str(end),
                '-c', 'copy',
                '-y',
                segment_path
            ]
            
            subprocess.run(cmd, capture_output=True)
            segment_files.append(segment_path)
            print(f"[Highlight] 구간 {idx+1}/{len(highlights)} 추출 완료")
        
        # concat 리스트 파일 생성
        with open(concat_list_path, 'w') as f:
            for segment in segment_files:
                f.write(f"file '{segment}'\n")
        
        # 모든 구간을 하나로 합치기
        cmd = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', concat_list_path,
            '-c', 'copy',
            '-y',
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        # 임시 파일 정리
        shutil.rmtree(temp_dir)
        
        if result.returncode == 0:
            print(f"[Highlight] 하이라이트 영상 생성 완료: {output_path}")
            return True
        else:
            print(f"[Highlight] FFmpeg 에러: {result.stderr}")
            return False
    
    except Exception as e:
        print(f"[Highlight] 예외 발생: {e}")
        return False


def process_video(job):
    """
    RunPod이 호출하는 핵심 함수입니다.
    전체 파이프라인: S3 다운로드 → 프록시 생성 → MediaPipe 분석 → YOLO 검증 → 하이라이트 생성 → S3 업로드
    """
    job_input = job["input"]
    
    # 1. 입력값 받기
    video_url = job_input.get("video_url")
    output_bucket = job_input.get("output_bucket", "tennis-highlights")
    output_key = job_input.get("output_key", f"highlights/{int(time.time())}.mp4")
    
    if not video_url:
        return {"error": "video_url is required"}

    print(f"=" * 60)
    print(f"[Job Start] 영상 분석 시작: {video_url}")
    print(f"=" * 60)
    
    # 임시 작업 디렉토리 생성
    work_dir = tempfile.mkdtemp()
    original_path = os.path.join(work_dir, "original.mp4")
    proxy_path = os.path.join(work_dir, "proxy.mp4")
    highlight_path = os.path.join(work_dir, "highlight.mp4")
    
    try:
        # 2. S3에서 원본 영상 다운로드
        print("\n[Step 1/5] S3 다운로드 중...")
        if not download_from_s3(video_url, original_path):
            return {"error": "Failed to download video from S3"}
        
        # 3. 프록시 영상 생성 (360p 저화질)
        print("\n[Step 2/5] 프록시 영상 생성 중...")
        if not create_proxy_video(original_path, proxy_path):
            return {"error": "Failed to create proxy video"}
        
        # 4. MediaPipe + YOLO 분석
        print("\n[Step 3/5] AI 분석 중 (MediaPipe + YOLO)...")
        highlights = analyze_video(proxy_path)
        
        if not highlights:
            print("[Warning] 하이라이트를 찾지 못했습니다.")
            return {
                "status": "completed",
                "message": "No highlights found",
                "highlights_count": 0
            }
        
        # 5. 하이라이트 영상 생성 (원본 화질)
        print("\n[Step 4/5] 하이라이트 영상 생성 중...")
        if not create_highlight_video(original_path, highlights, highlight_path):
            return {"error": "Failed to create highlight video"}
        
        # 6. S3에 업로드
        print("\n[Step 5/5] S3 업로드 중...")
        result_url = upload_to_s3(highlight_path, output_bucket, output_key)
        
        if not result_url:
            return {"error": "Failed to upload to S3"}
        
        # 7. 임시 파일 정리
        shutil.rmtree(work_dir)
        
        print(f"\n" + "=" * 60)
        print(f"[Job Complete] 작업 완료!")
        print(f"하이라이트 개수: {len(highlights)}")
        print(f"결과 URL: {result_url}")
        print(f"=" * 60)
        
        # 결과 리턴
        return {
            "status": "completed",
            "result_url": result_url,
            "highlights_count": len(highlights),
            "highlights": [{"start": s, "end": e} for s, e in highlights]
        }
    
    except Exception as e:
        print(f"\n[Error] 예외 발생: {e}")
        import traceback
        traceback.print_exc()
        
        # 에러 발생 시에도 임시 파일 정리
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir)
        
        return {
            "error": str(e),
            "status": "failed"
        }


# RunPod 시작 (이 코드가 있어야 서버리스로 동작함)
if __name__ == "__main__":
    runpod.serverless.start({"handler": process_video})