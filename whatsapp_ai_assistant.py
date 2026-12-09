import os
import time
import tkinter as tk
from tkinter import ttk, messagebox

from dotenv import load_dotenv
from google import genai
from playwright.sync_api import sync_playwright, Error as PlaywrightError


# ================= CONFIGURATION =================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=API_KEY)

PROFILE = "whatsapp_v4_profile"
MY_NAME = "Khan Zaid"
MODEL = "gemini-3.5-flash-lite"

CHECK_INTERVAL = 3000
CONTEXT_LIMIT = 10


# ================= READ MESSAGES =================

def read_messages(page):

    messages = page.locator(
        '[data-pre-plain-text]'
    ).evaluate_all("""
        elements => elements.map(el => ({
            metadata: el.getAttribute('data-pre-plain-text'),
            text: el.innerText.trim()
        }))
    """)

    result = []

    for message in messages:

        metadata = message["metadata"]
        message_text = message["text"]

        if not metadata or not message_text:
            continue

        sender = metadata.split("] ", 1)[-1].removesuffix(": ")

        result.append({
            "sender": sender,
            "text": message_text,
            "type": "YOU" if sender == MY_NAME else "INCOMING",
            "id": metadata + message_text
        })

    return result


# ================= GEMINI REPLY =================

def generate_reply(messages, target_message):

    conversation = ""

    for msg in messages[-CONTEXT_LIMIT:]:

        role = "You" if msg["type"] == "YOU" else "Contact"

        conversation += f"{role}: {msg['text']}\n"

    prompt = f"""
You are helping me draft natural WhatsApp replies.

My name is Zaid.
Use natural Indian Hinglish when appropriate.

Instructions:
- Understand the conversation context.
- Reply directly to the latest incoming message.
- Keep the reply short and conversational.
- Do not invent personal information.
- Do not make promises on my behalf.
- If you do not know the answer, ask a relevant question.
- Return only the suggested reply.

Recent conversation:
{conversation}

Latest incoming message:
{target_message}

Suggested reply:
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text.strip()


# ================= APPROVAL WINDOW =================

def approval_popup(suggested_reply):

    result = {
        "approved": False,
        "reply": ""
    }

    root = tk.Tk()
    root.title("WhatsApp AI Reply Assistant")
    root.geometry("480x390")
    root.resizable(False, False)
    root.attributes("-topmost", True)

    def approve():

        edited_reply = reply_box.get(
            "1.0", tk.END
        ).strip()

        if not edited_reply:
            messagebox.showwarning(
                "Empty Reply",
                "Please enter a reply before sending."
            )
            return

        result["approved"] = True
        result["reply"] = edited_reply

        root.destroy()

    def reject():

        result["approved"] = False
        root.destroy()

    tk.Label(
        root,
        text="WhatsApp AI Reply Assistant",
        font=("Arial", 15, "bold")
    ).pack(pady=12)

    tk.Label(
        root,
        text="Review and edit Gemini's suggested reply:",
        font=("Arial", 10)
    ).pack(pady=5)

    reply_box = tk.Text(
        root,
        height=8,
        width=52,
        font=("Arial", 11),
        wrap="word"
    )

    reply_box.pack(padx=15, pady=8)

    reply_box.insert("1.0", suggested_reply)

    button_frame = tk.Frame(root)
    button_frame.pack(pady=15)

    ttk.Button(
        button_frame,
        text="Approve & Send",
        command=approve
    ).pack(side=tk.LEFT, padx=5)

    ttk.Button(
        button_frame,
        text="Reject",
        command=reject
    ).pack(side=tk.LEFT, padx=5)

    root.protocol("WM_DELETE_WINDOW", reject)

    root.mainloop()

    return result


# ================= SEND WHATSAPP MESSAGE =================

def send_message(page, reply):

    # Use the last contenteditable element as the chat composer.
    message_box = page.locator(
        '[contenteditable="true"]'
    ).last

    message_box.wait_for(
        state="visible",
        timeout=10000
    )

    message_box.fill(reply)
    message_box.press("Enter")

    print("[SUCCESS] Approved reply submitted to WhatsApp.")


# ================= MAIN PROGRAM =================

def main():

    contact_name = input(
        "Enter contact name: "
    ).strip()

    if not contact_name:
        print("[ERROR] Contact name cannot be empty.")
        return

    with sync_playwright() as p:

        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE,
            headless=False
        )

        page = (
            context.pages[0]
            if context.pages
            else context.new_page()
        )

        try:

            page.goto("https://web.whatsapp.com")

            print("[INFO] Waiting for WhatsApp...")

            page.locator('[role="textbox"]').first.wait_for(
                state="visible",
                timeout=120000
            )

            search_box = page.locator(
                '[role="textbox"]'
            ).first

            search_box.fill(contact_name)
            page.wait_for_timeout(2000)

            chat = page.get_by_title(
                contact_name,
                exact=True
            )

            if chat.count() != 1:
                print(
                    "[ERROR] Contact not found or multiple matches."
                )
                return

            chat.click()
            page.wait_for_timeout(3000)

            existing_messages = read_messages(page)

            seen_messages = {
                msg["id"] for msg in existing_messages
            }

            print("\n[INFO] Chat opened successfully.")
            print(
                f"[INFO] Existing messages ignored: "
                f"{len(seen_messages)}"
            )
            print("[INFO] Waiting for incoming messages...")
            print("[INFO] Press CTRL + C to stop.\n")

            while True:

                page.wait_for_timeout(CHECK_INTERVAL)

                current_messages = read_messages(page)

                for msg in current_messages:

                    if msg["id"] in seen_messages:
                        continue

                    seen_messages.add(msg["id"])

                    if msg["type"] == "YOU":
                        continue

                    print("\n========== NEW MESSAGE ==========")
                    print(f"Sender: {msg['sender']}")
                    print(f"Message: {msg['text']}")

                    print("\n[AI] Generating reply...")

                    try:

                        reply = generate_reply(
                            current_messages,
                            msg["text"]
                        )

                        print("\n========== GEMINI REPLY ==========")
                        print(reply)
                        print("==================================")

                        # Wait for your decision.
                        approval = approval_popup(reply)

                        if approval["approved"]:

                            print("[INFO] Sending approved reply...")

                            send_message(
                                page,
                                approval["reply"]
                            )

                        else:
                            print("[INFO] Reply rejected. Not sent.")

                    except Exception as e:

                        print(f"[ERROR] {e}")

        except KeyboardInterrupt:

            print("\n[INFO] Stopped by user.")

        except PlaywrightError as e:

            print(f"\n[BROWSER ERROR] {e}")

        finally:

            context.close()
            print("[INFO] Browser closed.")


if __name__ == "__main__":
    main()

