"""
Root main launcher for Image Steganography Cybersecurity Project.
Allows executing 'python main.py' directly from the workspace root.
"""
import os
import sys

project_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "steganography_project")
sys.path.insert(0, project_dir)

if __name__ == "__main__":
    import main
    main.main()
