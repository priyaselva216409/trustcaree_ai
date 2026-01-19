"""
Quick runner: runs a subset of tests that don't require downloading large transformer models.
"""

from test_modules import (
    test_reasoning_module,
    test_audio_analysis,
    test_video_analysis,
    test_database
)

if __name__ == "__main__":
    print("\n=== Quick Test Runner: reasoning, audio, video, database ===\n")

    try:
        test_reasoning_module()
    except Exception as e:
        print(f"⚠️ Reasoning test error: {e}")

    try:
        test_audio_analysis()
    except Exception as e:
        print(f"⚠️ Audio test error: {e}")

    try:
        test_video_analysis()
    except Exception as e:
        print(f"⚠️ Video test error: {e}")

    try:
        test_database()
    except Exception as e:
        print(f"⚠️ Database test error: {e}")

    print("\n=== Quick tests completed ===\n")
