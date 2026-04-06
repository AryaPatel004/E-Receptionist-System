import cv2
import numpy as np
import face_recognition
import os
import easygui
import openpyxl
import random
import pywhatkit
import pyautogui
from pynput.keyboard import Controller, Key
import datetime
from gtts import gTTS
from playsound import playsound

keyboard = Controller()

# Function to speak a text message
message_counter = 1


def speakTextMessage(text):
    global message_counter
    myobj = gTTS(text=text, lang="en", slow=True)
    filename = f"message_{message_counter}.mp3"
    myobj.save(filename)
    playsound(".\\" + filename)  # Adding .\ before the filename
    message_counter += 1


# Welcome message
welcome_message = "Welcome to the E-Receptionist System. Please look at the camera for authentication."
speakTextMessage(welcome_message)

# Path for face images
path = r"C:\\Aksir project\\photu"
images = []
classNames = []
myList = os.listdir(path)

# Import images and get class names
for cl in myList:
    curImg = cv2.imread(f'{path}/{cl}')
    images.append(curImg)
    classNames.append(os.path.splitext(cl)[0])

# Function to find encodings
def findEncodings(images):
    encodeList = []
    for img in images:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encode = face_recognition.face_encodings(img)[0]
        encodeList.append(encode)
    return encodeList

# Get encodings of faces
encodeListKnown = []
encodeListKnown_path = r"C:\\Aksir project\\encodings.npy"

if os.path.exists(encodeListKnown_path):
    # Load existing encodings
    encodeListKnown = np.load(encodeListKnown_path, allow_pickle=True)
else:
    # If the file doesn't exist, get encodings and save them
    encodeListKnown = findEncodings(images)
    np.save(encodeListKnown_path, encodeListKnown)

# Function to add a new person's data
fieldNames = ["Name", "Gender (M/F/O)", "Phone Number", "E-Mail", "Job ID (7 digits)"]

def addPerson(img):
    global encodeListKnown  # Access the global variable

    # Ask the new employee if they want to add their details
    msg = "Do you want to add your details?"
    speakTextMessage(msg)
    response = easygui.ynbox("Do you want to add your details?", "Add Details", ('Yes', 'No'))
    if response:
        while True:
            fieldValues2 = easygui.enterbox("Enter the phone number in the format +91 xxxxxxxxxx", fieldNames[2])

            # Validate the phone number format
            if fieldValues2 is not None:
                if len(fieldValues2) == 13 and fieldValues2.startswith("+91"):
                    fieldNames[2] = fieldValues2
                    break
                else:
                    # Display error message and re-ask for the phone number
                    easygui.msgbox("Invalid phone number format! Please enter a 10-digit number starting with +91.")
            else:
                # Stop the camera if the input is None
                cap.release()
                cv2.destroyAllWindows()
                return False

        msg1 = "Please Enter valid information of the user"
        speakTextMessage(msg1)
        msg = "Enter the new employee's information"
        title = "New Employee"

        while True:
            fieldValues1 = easygui.enterbox(fieldNames[0])
            if fieldValues1 is not None and fieldValues1.isalpha():
                break
            else:
                easygui.msgbox("Invalid Name! Please enter alphabetic characters only.")

        while True:
            fieldValues3 = easygui.enterbox(fieldNames[1])
            if fieldValues3 is not None and fieldValues3.upper() in ['M', 'F', 'O']:
                break
            else:
                easygui.msgbox("Invalid Gender! Please enter M, F, or O.")

        while True:
            fieldValues4 = easygui.enterbox(fieldNames[4])
            if fieldValues4 is not None and len(str(fieldValues4)) == 7:
                break
            else:
                easygui.msgbox("Invalid Job ID! Please enter a 7-digit integer.")

        fieldValues5 = easygui.enterbox(fieldNames[3])

        fieldValues = [fieldValues1, fieldValues3, fieldValues2, fieldValues4, fieldValues5]

        # Open the existing Excel file
        excel_path = r"C:\\Aksir project\\Register_yourself.xlsx"
        try:
            wb = openpyxl.load_workbook(excel_path)
            ws = wb.active
        except FileNotFoundError:
            # If the file doesn't exist, create a new workbook and sheet
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.append(fieldNames)  # Add headers to the new sheet

        # Append the new employee's data to the Excel sheet
        ws.append(fieldValues)

        # Save the updated workbook
        wb.save(excel_path)

        # Save the person's image in the specified directory
        img_path = os.path.join(path, f'{fieldValues[0]}.jpg')
        cv2.imwrite(img_path, img)

        # Update the list of known faces
        images.append(img)
        classNames.append(fieldValues[0])
        encodeListKnown = np.concatenate((encodeListKnown, [face_recognition.face_encodings(img)[0]]), axis=0)
        np.save(encodeListKnown_path, encodeListKnown)  # Save updated encodings

        # Create and speak a text message
        text_msg = f"Welcome {fieldValues[0]}, your details have been added successfully."
        speakTextMessage(text_msg)
        return True
    else:
        # Stop the camera if the new employee doesn't want to add details
        not_allowed = "You are not allowed to enter the office"
        easygui.msgbox("You are not allowed to enter the office")
        speakTextMessage(not_allowed)
        exit()
        return False

# Function to verify the visitor via WhatsApp OTP
def verifyViaWhatsApp(chosen_employee_name):
    def generate_otp():
        global otp
        # Generate a 6-digit random OTP
        otp = random.randint(100000, 999999)
        return str(otp)

    def send_otp_via_whatsapp(phone_number):
        otp = generate_otp()
        message = f"Your OTP is: {otp}"

        try:
            pywhatkit.sendwhatmsg_instantly(f"+{phone_number}", message, 40, tab_close=True)
            keyboard.press(Key.enter)
            keyboard.release(Key.enter)
            print("OTP sent successfully!")
        except Exception as e:
            print(f"Error: {e}")

    field = "Phone number"
    while True:
        phone_number = easygui.enterbox("Enter the phone number in the format +91 xxxxxxxxxx", field)

        # Validate the phone number format
        if phone_number is not None:
            if len(phone_number) == 13 and phone_number.startswith("+91"):
                field = phone_number
                break
            else:
                # Display error message and re-ask for the phone number
                easygui.msgbox("Invalid phone number format! Please enter a 10-digit number starting with +91.")

    send_otp_via_whatsapp(phone_number)

    while True:
        OTP = "Enter the OTP"
        entered_otp = easygui.enterbox(OTP)
        if entered_otp is not None and len(str(entered_otp)) == 6:
            break
        else:
            easygui.msgbox("Invalid OTP! Please enter a 6-digit integer.")

    received_otp = str(otp)

    print("Received OTP:", received_otp)
    print("Entered OTP:", entered_otp)
    name = ""
    if received_otp == entered_otp:
        print("OTP verification successful!")
        verified = "OTP verified successfully"
        speakTextMessage(verified)
        # Get the name of the person who wants to meet the existing employee
        while True:
            name = easygui.enterbox("Enter your Name:")
            if name is not None and name.isalpha():
                break
            else:
                easygui.msgbox("Invalid name! Please enter alphabetic characters only.")

        # Get current date and time
        current_date = datetime.datetime.now().strftime("%Y-%m-%d")
        current_time = datetime.datetime.now().strftime("%H:%M:%S")

        # Open the existing Excel file
        meeting_log_path = r"C:\\Aksir project\\meet_existing_person.xlsx"
        try:
            wb = openpyxl.load_workbook(meeting_log_path)
            ws = wb.active
        except FileNotFoundError:
            # If the file doesn't exist, create a new workbook and sheet
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.append(["Date", "Name", "Phone number", "Person to meet", "Time"])  # Add headers to the new sheet

        # Append the details of the person to meet to the Excel sheet
        ws.append([current_date, name, phone_number, chosen_employee_name, current_time])
        wel = f"welcome {name}"
        speakTextMessage(wel)
        # Save the updated workbook
        wb.save(meeting_log_path)

    # Proceed with meeting an existing employee
    else:
        print("OTP verification failed!")
        failed_verification = "OTP verification failed!"
        speakTextMessage(failed_verification)

# Function to log correctly detected persons
def logDetectedPerson(name):
    # Get current date and time
    current_date = datetime.datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.datetime.now().strftime("%H:%M:%S")

    # Open the existing Excel file
    log_path = r"C:\\Aksir project\\person.xlsx"
    try:
        wb = openpyxl.load_workbook(log_path)
        ws = wb.active
    except FileNotFoundError:
        # If the file doesn't exist, create a new workbook and sheet
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(["Date", "Name", "Time"])  # Add headers to the new sheet

    # Append the details of the detected person to the Excel sheet
    ws.append([current_date, name, current_time])

    # Save the updated workbook
    wb.save(log_path)

# Initialize webcam
cap = cv2.VideoCapture(0)
welcome_flag = False

while True:
    success, img = cap.read()
    imgS = cv2.resize(img, (0, 0), None, 0.25, 0.25)
    imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

    facesCurFrame = face_recognition.face_locations(imgS)
    encodesCurFrame = face_recognition.face_encodings(imgS, facesCurFrame)

    for encodeFace, faceLoc in zip(encodesCurFrame, facesCurFrame):
        matches = face_recognition.compare_faces(encodeListKnown, encodeFace, tolerance=0.58)
        faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
        matchIndex = np.argmin(faceDis)
        name = "Unknown"
        if matches[matchIndex]:
            name = classNames[matchIndex].upper()
            y1, x2, y2, x1 = faceLoc
            y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.rectangle(img, (x1, y2 - 35), (x2, y2), (0, 255, 0), cv2.FILLED)
            cv2.putText(img, name, (x1 + 6, y2 - 6), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 2)
            if not welcome_flag:
                text_msg1 = f"Welcome {name}"
                speakTextMessage(text_msg1)
                welcome_flag = True

            # Log the detected person
            logDetectedPerson(name)
        else:
            # Ask if the unknown face is a new employee or a visitor
            msg = "Do you want to register yourself or do you want to meet an existing employee?"
            speakTextMessage(msg)
            options = ("Register Yourself", "Meet Existing Employee", "Cancel")
            response = easygui.buttonbox(msg, "Unknown Person", options)
            print("Response:", response)  # Debugging statement

            if response == "Register Yourself":
                print("Registering new employee...")  # Debugging statement
                if addPerson(img):
                    pass

            elif response == "Meet Existing Employee":
                # Get the list of existing employee names
                existing_employee_names = [name.capitalize() for name in classNames]

                # Display a multiple choice box with existing employee names as options
                chosen_employees = easygui.multchoicebox("Select the employee(s) you want to meet:", "Existing Employees", existing_employee_names)

                if chosen_employees:
                    # Verify and proceed with meeting the chosen existing employees
                    for chosen_employee_name in chosen_employees:
                        if verifyViaWhatsApp(chosen_employee_name):
                            # Proceed with meeting the chosen existing employee
                            pass
                        else:
                            # Verification failed, exit the program
                            exit()
                else:
                    # User closed the choice box without selecting, exit the program
                    exit()
            else:
                exit()
    cv2.imshow('E-Receptionist System', img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        cap.release()
        cv2.destroyAllWindows()
        break