"""
Root launcher for Image Steganography Cybersecurity Project.
Executes main.py inside steganography_project/
"""
import os
import sys

project_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "steganography_project")
sys.path.insert(0, project_dir)

if __name__ == "__main__":
    import main
    main.main()
