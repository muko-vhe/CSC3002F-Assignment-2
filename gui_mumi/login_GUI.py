import tkinter as tk
from tkinter import messagebox, simpledialog
import threading
import builtins

# Import your existing client
from client.client import ClientHandler
from gui_mumi.chat_window import ChatWindow


class LoginGUI:

    def __init__(self):

        # Create client
        self.client = ClientHandler()

        # Connect to server once
        try:
            self.client.connect()
        except Exception as e:
            print("Connection failed:", e)

        # Create window
        self.root = tk.Tk()
        self.root.title("404 Chat App")
        self.root.geometry("420x350")
        self.root.configure(bg="#1e1e2f")

        self.build_ui()

    # -------------------------
    # BUILD UI
    # -------------------------

    def build_ui(self):

        title = tk.Label(
            self.root,
            text="Welcome to the 404 Chat App",
            font=("Arial", 18, "bold"),
            bg="#1e1e2f",
            fg="white"
        )
        title.pack(pady=20)

        # Username
        tk.Label(self.root, text="Username", bg="#1e1e2f", fg="white").pack()
        self.username_entry = tk.Entry(self.root, width=30)
        self.username_entry.pack(pady=5)

        # Password
        tk.Label(self.root, text="Password", bg="#1e1e2f", fg="white").pack()
        self.password_entry = tk.Entry(self.root, show="*", width=30)
        self.password_entry.pack(pady=5)

        # Buttons
        button_frame = tk.Frame(self.root, bg="#1e1e2f")
        button_frame.pack(pady=20)

        login_btn = tk.Button(
            button_frame,
            text="Login",
            width=12,
            bg="#4CAF50",
            fg="white",
            command=self.login
        )
        login_btn.grid(row=0, column=0, padx=10)

        register_btn = tk.Button(
            button_frame,
            text="Register",
            width=12,
            bg="#2196F3",
            fg="white",
            command=self.register
        )
        register_btn.grid(row=0, column=1, padx=10)

        exit_btn = tk.Button(
            self.root,
            text="Exit",
            width=12,
            bg="#f44336",
            fg="white",
            command=self.root.quit
        )
        exit_btn.pack(pady=10)

    # -------------------------
    # LOGIN
    # -------------------------

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Enter username and password")
            return

        def login_thread():

            try:

                success = self.client.login(username, password)

                if success:

                    messagebox.showinfo("Success", "Login successful!")

                    # Start background threads
                    self.client.start_threads()
                    self.client.request_user_list()
                    ChatWindow(self.client, username)

                else:
                    messagebox.showerror("Login Failed", "Invalid credentials")

            except Exception as e:
                messagebox.showerror("Error", str(e))

        threading.Thread(target=login_thread, daemon=True).start()

    # -------------------------
    # REGISTER
    # -------------------------

    def register(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Enter username and password")
            return

        confirm = simpledialog.askstring(
            "Confirm Password",
            "Enter password again:",
            show="*"
        )

        if confirm != password:
            messagebox.showerror("Error", "Passwords do not match")
            return

        # Prepare fake inputs for existing register() method
        inputs = [username, password]

        def fake_input(prompt=""):
            return inputs.pop(0)

        def register_thread():

            try:

                original_input = builtins.input
                builtins.input = fake_input

                result = self.client.register()

                builtins.input = original_input

                if result:
                    messagebox.showinfo(
                        "Success",
                        "Registration successful!\nYou can now login."
                    )
                else:
                    messagebox.showerror(
                        "Registration Failed",
                        "Could not register user"
                    )

            except Exception as e:

                builtins.input = original_input
                messagebox.showerror("Error", str(e))

        threading.Thread(target=register_thread, daemon=True).start()

    # -------------------------
    # RUN GUI
    # -------------------------

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":

    app = LoginGUI()
    app.run()