import cv2
import numpy as np
import pyttsx3
from tkinter import *
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

# ---------- Initialize ----------
engine = pyttsx3.init()
image_path = ""
hidden_text_global = ""

# ---------- Functions ----------

def select_image():
    global image_path
    image_path = filedialog.askopenfilename(
        filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
    )
    if image_path:
        img = Image.open(image_path)
        img = img.resize((250, 250))
        img = ImageTk.PhotoImage(img)
        image_label.config(image=img)
        image_label.image = img


def hide_text():
    if image_path == "":
        messagebox.showerror("Error", "Please select an image")
        return

    secret_text = text_entry.get()
    if secret_text == "":
        messagebox.showerror("Error", "Please enter secret text")
        return

    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    secret_text += "####"
    binary = ''.join(format(ord(c), '08b') for c in secret_text)

    index = 0
    for i in range(gray.shape[0]):
        for j in range(gray.shape[1]):
            if index < len(binary):
                gray[i][j] = (gray[i][j] & 254) | int(binary[index])
                index += 1

    cv2.imwrite("stego_image.png", gray)
    messagebox.showinfo("Success", "Text hidden successfully!\nSaved as stego_image.png")


def extract_text():
    global hidden_text_global

    try:
        img = cv2.imread("stego_image.png", 0)
    except:
        messagebox.showerror("Error", "Stego image not found")
        return

    binary_data = ""
    for i in range(img.shape[0]):
        for j in range(img.shape[1]):
            binary_data += str(img[i][j] & 1)

    chars = []
    for i in range(0, len(binary_data), 8):
        byte = binary_data[i:i+8]
        char = chr(int(byte, 2))
        chars.append(char)
        if ''.join(chars).endswith("####"):
            break

    hidden_text_global = ''.join(chars).replace("####", "")
    result_label.config(text="Hidden Text: " + hidden_text_global)


def convert_to_speech():
    if hidden_text_global == "":
        messagebox.showerror("Error", "No text found! Please extract text first.")
        return

    engine.say(hidden_text_global)
    engine.runAndWait()

# ---------- GUI ----------

root = Tk()
root.title("Image Steganography System")
root.geometry("500x650")
root.config(bg="#e6e6fa")

Label(root, text="Image Steganography System",
      font=("Arial", 16, "bold"),
      bg="#e6e6fa").pack(pady=10)

image_label = Label(root, bg="#e6e6fa")
image_label.pack()

Button(root, text="Select Image",
       command=select_image,
       bg="#9370db", fg="white",
       width=20).pack(pady=10)

Label(root, text="Enter Secret Text:",
      bg="#e6e6fa").pack()

text_entry = Entry(root, width=40)
text_entry.pack(pady=5)

Button(root, text="Hide Text",
       command=hide_text,
       bg="#4b0082", fg="white",
       width=20).pack(pady=10)

Button(root, text="Extract Text",
       command=extract_text,
       bg="#6a5acd", fg="white",
       width=20).pack(pady=10)

Button(root, text="Convert to Speech",
       command=convert_to_speech,
       bg="#ff69b4", fg="white",
       width=20).pack(pady=10)

result_label = Label(root, text="",
                     bg="#e6e6fa",
                     font=("Arial", 12, "bold"))
result_label.pack(pady=20)

root.mainloop()