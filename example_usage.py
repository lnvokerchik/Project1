#!/usr/bin/env python3
"""
Example usage of the Facial Asymmetry Detector

This script demonstrates different ways to use the FacialAsymmetryDetector class.
"""

from facial_asymmetry_detector import FacialAsymmetryDetector
import cv2


def example_basic_usage():
    """
    Example 1: Basic usage with default settings
    This is the simplest way to use the detector.
    """
    print("Example 1: Basic Usage")
    print("-" * 50)
    
    detector = FacialAsymmetryDetector()
    detector.run(camera_index=0)  # Use default camera


def example_process_single_image():
    """
    Example 2: Process a single image file
    This shows how to analyze a static image instead of live video.
    """
    print("Example 2: Process Single Image")
    print("-" * 50)
    
    # Load an image
    image_path = "face_image.jpg"  # Replace with your image path
    image = cv2.imread(image_path)
    
    if image is None:
        print(f"Error: Could not load image from {image_path}")
        return
    
    # Create detector
    detector = FacialAsymmetryDetector()
    
    # Process the image
    processed_image, results = detector.process_frame(image)
    
    if results:
        print(f"\nAnalysis Results:")
        print(f"Overall Asymmetry: {results['overall_asymmetry']*100:.2f}%")
        print(f"Eye Asymmetry: {results['eye_asymmetry']*100:.2f}%")
        print(f"Eyebrow Asymmetry: {results['eyebrow_asymmetry']*100:.2f}%")
        print(f"Cheek Asymmetry: {results['cheek_asymmetry']*100:.2f}%")
        print(f"Mouth Asymmetry: {results['mouth_asymmetry']*100:.2f}%")
        print(f"Status: {'ABNORMALITY DETECTED' if results['abnormality_detected'] else 'NORMAL'}")
        
        # Save the processed image
        cv2.imwrite("analyzed_face.jpg", processed_image)
        print(f"\nSaved analysis to analyzed_face.jpg")
    else:
        print("No face detected in image")


def example_custom_thresholds():
    """
    Example 3: Using custom asymmetry thresholds
    This shows how to adjust sensitivity of abnormality detection.
    """
    print("Example 3: Custom Thresholds")
    print("-" * 50)
    
    detector = FacialAsymmetryDetector()
    
    # Customize thresholds (default: WARNING=0.10, ABNORMALITY=0.15)
    detector.WARNING_THRESHOLD = 0.08   # More sensitive warning
    detector.ASYMMETRY_THRESHOLD = 0.12 # More sensitive abnormality detection
    
    print(f"Using custom thresholds:")
    print(f"  Warning threshold: {detector.WARNING_THRESHOLD*100}%")
    print(f"  Abnormality threshold: {detector.ASYMMETRY_THRESHOLD*100}%")
    
    detector.run(camera_index=0)


def example_video_file_analysis():
    """
    Example 4: Process a video file
    This shows how to analyze facial asymmetry in a recorded video.
    """
    print("Example 4: Video File Analysis")
    print("-" * 50)
    
    video_path = "face_video.mp4"  # Replace with your video path
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Error: Could not open video {video_path}")
        return
    
    detector = FacialAsymmetryDetector()
    
    frame_count = 0
    asymmetry_scores = []
    
    print("Processing video...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Process frame
        processed_frame, results = detector.process_frame(frame)
        
        if results:
            asymmetry_scores.append(results['overall_asymmetry'])
        
        # Display (optional)
        cv2.imshow('Video Analysis', processed_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        
        frame_count += 1
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Calculate statistics
    if asymmetry_scores:
        import numpy as np
        avg_asymmetry = np.mean(asymmetry_scores)
        max_asymmetry = np.max(asymmetry_scores)
        min_asymmetry = np.min(asymmetry_scores)
        
        print(f"\nVideo Analysis Complete:")
        print(f"  Frames processed: {frame_count}")
        print(f"  Average asymmetry: {avg_asymmetry*100:.2f}%")
        print(f"  Maximum asymmetry: {max_asymmetry*100:.2f}%")
        print(f"  Minimum asymmetry: {min_asymmetry*100:.2f}%")


def example_programmatic_control():
    """
    Example 5: Programmatic control with custom processing
    This shows advanced usage with custom frame processing logic.
    """
    print("Example 5: Programmatic Control")
    print("-" * 50)
    
    detector = FacialAsymmetryDetector()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
    
    print("Recording asymmetry data. Press 'q' to quit.")
    
    frame_count = 0
    high_asymmetry_frames = []
    
    while frame_count < 300:  # Process 300 frames
        ret, frame = cap.read()
        if not ret:
            break
        
        # Process frame
        processed_frame, results = detector.process_frame(frame)
        
        if results:
            # Check for high asymmetry and save those frames
            if results['overall_asymmetry'] > 0.12:
                high_asymmetry_frames.append({
                    'frame_number': frame_count,
                    'asymmetry': results['overall_asymmetry'],
                    'image': processed_frame.copy()
                })
                print(f"Frame {frame_count}: High asymmetry detected ({results['overall_asymmetry']*100:.2f}%)")
        
        cv2.imshow('Programmatic Control', processed_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        
        frame_count += 1
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Save high asymmetry frames
    print(f"\nFound {len(high_asymmetry_frames)} frames with high asymmetry")
    for i, frame_data in enumerate(high_asymmetry_frames):
        filename = f"high_asymmetry_frame_{frame_data['frame_number']}.png"
        cv2.imwrite(filename, frame_data['image'])
        print(f"  Saved: {filename}")


def main():
    """Main function to run examples."""
    print("=" * 50)
    print("Facial Asymmetry Detector - Usage Examples")
    print("=" * 50)
    print("\nAvailable examples:")
    print("1. Basic usage (live camera)")
    print("2. Process single image")
    print("3. Custom thresholds")
    print("4. Video file analysis")
    print("5. Programmatic control")
    print("\nSelect an example (1-5) or press Enter for basic usage: ", end="")
    
    choice = input().strip()
    
    if choice == "2":
        example_process_single_image()
    elif choice == "3":
        example_custom_thresholds()
    elif choice == "4":
        example_video_file_analysis()
    elif choice == "5":
        example_programmatic_control()
    else:
        # Default: basic usage
        example_basic_usage()


if __name__ == "__main__":
    main()
