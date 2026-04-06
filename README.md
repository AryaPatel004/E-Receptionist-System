# E-Receptionist System

An AI-assisted receptionist system built with Python, OpenCV, and face recognition for office entry, employee registration, and visitor verification.

## Features

- Face recognition based employee authentication
- New employee registration with image capture and encoding updates
- Visitor flow for meeting existing employees
- WhatsApp OTP verification for visitors
- Voice prompts using `gTTS` and local MP3 playback
- Excel-based logging for employee and visitor records

## Project Files

- `ERec.py`: main application
- `ERec.spec`: PyInstaller spec file for packaging
- `person.xlsx`: log of recognized employees
- `Register.xlsx`: registration workbook included with the project
- `message_1.mp3` to `message_6.mp3`: generated or bundled voice message files

## Tech Stack

- Python
- OpenCV
- `face_recognition`
- NumPy
- EasyGUI
- OpenPyXL
- gTTS
- `playsound`
- `pywhatkit`
- `pyautogui`
- `pynput`

## How It Works

1. The system starts the webcam and loads known face images.
2. Known users are recognized and logged into an Excel sheet.
3. Unknown users can either:
   - register themselves as a new employee, or
   - request to meet an existing employee
4. Visitors are verified with a WhatsApp OTP flow.
5. Voice prompts guide the user through each step.

## Running The Project

Install the required Python packages, then run:

```powershell
python ERec.py
```

## Important Notes

- The current code uses hardcoded Windows paths such as `C:\\Aksir project\\...`.
- To run this on another machine, update those paths in `ERec.py`.
- The app expects a webcam and a local folder of employee face images.
- WhatsApp OTP flow depends on browser automation and a working WhatsApp Web session.

## Packaging

This project includes a PyInstaller spec file:

```powershell
pyinstaller ERec.spec
```

## Future Improvements

- Replace hardcoded paths with relative project paths
- Add a `requirements.txt`
- Separate employee and visitor data files clearly
- Improve input validation and error handling
- Add setup instructions for the image dataset folder
