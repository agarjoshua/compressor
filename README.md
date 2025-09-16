# Compressor

A simple Python application for file compression and decompression.

## Requirements
- Python 3.7+
- Pillow (Python Imaging Library)
- Tkinter (usually included with Python, but may require installation on some systems)

## Setup
1. Clone this repository or download the source code.
2. (Optional) Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install required dependencies:
    ```bash
    pip install Pillow
    ```
    Tkinter is typically included with Python. If you get an error about missing `tkinter`, install it using your system package manager:
    - **Ubuntu/Debian:**
       ```bash
       sudo apt-get install python3-tk
       ```
    - **Fedora:**
       ```bash
       sudo dnf install python3-tkinter
       ```
    - **Arch:**
       ```bash
       sudo pacman -S tk
       ```

## Usage
To run the application:

```bash
python main.py
```

This app provides a graphical interface for compressing images. Just run the script and follow the prompts.

## Notes
- Ensure you have Python installed and available in your PATH.
- For more advanced usage, edit `main.py` as needed.

## License
MIT License
