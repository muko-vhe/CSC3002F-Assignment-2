import tkinter as tk
from datetime import datetime


class ChatWindow:

    def __init__(self, client, username):
        self.client = client
        self.username = username

        self.current_chat = None

        # store messages per user
        self.chat_history = {}

        # track unread messages
        self.unread = {}

        self.root = tk.Toplevel()
        self.root.title("404 Chat App - Chats")
        self.root.geometry("900x600")
        self.root.configure(bg="#202123")

        self.build_ui()

        # register callback from client
        self.client.chat_message_callback = self.receive_message

        # start refreshing contacts
        self.refresh_contacts()

    def build_ui(self):

        main_frame = tk.Frame(self.root, bg="#202123")
        main_frame.pack(fill="both", expand=True)

        # =====================
        # CONTACT LIST
        # =====================

        contacts_frame = tk.Frame(main_frame, width=250, bg="#2b2d31")
        contacts_frame.pack(side="left", fill="y")

        tk.Label(
            contacts_frame,
            text="Chats",
            font=("Arial", 16, "bold"),
            bg="#2b2d31",
            fg="white"
        ).pack(pady=10)

        self.contacts_list = tk.Listbox(
            contacts_frame,
            bg="#2b2d31",
            fg="white",
            selectbackground="#5865F2",
            border=0,
            highlightthickness=0
        )

        self.contacts_list.pack(fill="both", expand=True, padx=10)
        self.contacts_list.bind("<<ListboxSelect>>", self.open_chat)

        # =====================
        # CHAT AREA
        # =====================

        chat_frame = tk.Frame(main_frame, bg="#313338")
        chat_frame.pack(side="right", fill="both", expand=True)

        self.chat_title = tk.Label(
            chat_frame,
            text="Select a chat",
            font=("Arial", 14, "bold"),
            bg="#313338",
            fg="white"
        )

        self.chat_title.pack(anchor="w", padx=10, pady=10)

        self.chat_area = tk.Text(
            chat_frame,
            bg="#313338",
            fg="white",
            state="disabled",
            wrap="word"
        )

        self.chat_area.pack(fill="both", expand=True, padx=10)

        # =====================
        # INPUT AREA
        # =====================

        input_frame = tk.Frame(chat_frame, bg="#313338")
        input_frame.pack(fill="x", pady=10)

        self.message_entry = tk.Entry(
            input_frame,
            bg="#404249",
            fg="white",
            insertbackground="white"
        )

        self.message_entry.pack(side="left", fill="x", expand=True, padx=10)
        self.message_entry.bind("<Return>", lambda e: self.send_message())

        send_button = tk.Button(
            input_frame,
            text="Send",
            bg="#5865F2",
            fg="white",
            command=self.send_message
        )

        send_button.pack(side="right", padx=10)

    # =====================
    # CONTACT REFRESH
    # =====================

    def refresh_contacts(self):

        self.contacts_list.delete(0, tk.END)

        if not hasattr(self.client, "contacts"):
            self.root.after(2000, self.refresh_contacts)
            return

        for user in sorted(self.client.contacts):

            display_name = user

            # show unread indicator
            if user in self.unread and self.unread[user] > 0:
                display_name = f"{user} ({self.unread[user]})"

            self.contacts_list.insert(tk.END, display_name)

        self.root.after(2000, self.refresh_contacts)

    # =====================
    # OPEN CHAT
    # =====================

    def open_chat(self, event):

        selection = self.contacts_list.curselection()
        if not selection:
            return

        index = selection[0]
        contact_display = self.contacts_list.get(index)

        # remove unread counter
        contact = contact_display.split(" (")[0]

        self.current_chat = contact
        self.unread[contact] = 0

        self.chat_title.config(text=f"Chat with {contact}")

        self.chat_area.config(state="normal")
        self.chat_area.delete("1.0", tk.END)

        history = self.chat_history.get(contact, [])

        for sender, timestamp, content, msg_type in history:

            if msg_type == "file":
                line = f"{sender} [{timestamp}]\n📎 File: {content}\n\n"
            else:
                line = f"{sender} [{timestamp}]\n{content}\n\n"

            self.chat_area.insert(tk.END, line)

        self.chat_area.config(state="disabled")
        self.chat_area.see(tk.END)

    # =====================
    # SEND MESSAGE
    # =====================

    def send_message(self):

        message = self.message_entry.get().strip()

        if not message or not self.current_chat:
            return

        receiver = self.current_chat

        self.client.send_text(receiver, message)

        timestamp = datetime.now().strftime("%H:%M:%S")

        # store locally
        self.chat_history.setdefault(receiver, []).append(
            ("You", timestamp, message, "text")
        )

        self.chat_area.config(state="normal")
        self.chat_area.insert(
            tk.END,
            f"You [{timestamp}]\n{message}\n\n"
        )

        self.chat_area.config(state="disabled")
        self.chat_area.see(tk.END)

        self.message_entry.delete(0, tk.END)

    # =====================
    # RECEIVE MESSAGE
    # =====================

    def receive_message(self, sender, content, timestamp, msg_type):

        # ensure thread-safe UI update
        self.root.after(
            0,
            self._update_chat,
            sender,
            content,
            timestamp,
            msg_type
        )

    def _update_chat(self, sender, content, timestamp, msg_type):

        # store message
        self.chat_history.setdefault(sender, []).append(
            (sender, timestamp, content, msg_type)
        )

        # if not current chat → mark unread
        if sender != self.current_chat:

            self.unread[sender] = self.unread.get(sender, 0) + 1
            return

        self.chat_area.config(state="normal")

        if msg_type == "text":

            self.chat_area.insert(
                tk.END,
                f"{sender} [{timestamp}]\n{content}\n\n"
            )

        elif msg_type == "file":

            self.chat_area.insert(
                tk.END,
                f"{sender} [{timestamp}]\n📎 File: {content}\n\n"
            )

        elif msg_type == "group":

            self.chat_area.insert(
                tk.END,
                f"{sender} [{timestamp}]\n{content}\n\n"
            )

        self.chat_area.config(state="disabled")
        self.chat_area.see(tk.END)