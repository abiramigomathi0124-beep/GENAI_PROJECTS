import pyautogui
import time

# Give time before automation starts
time.sleep(3)

# Open Notepad
pyautogui.hotkey('win', 'r')
time.sleep(2)

pyautogui.write('notepad')
pyautogui.press('enter')
time.sleep(3)

# Type welcome message
pyautogui.write(
    'Welcome to ABI TAILORS!'
    '\nThank you for your enquiry.'
    '\nWe will contact you shortly.',
    interval=0.05
)

# Save file
pyautogui.hotkey('ctrl', 's')
time.sleep(2)

pyautogui.write('customer_message.txt')
pyautogui.press('enter')