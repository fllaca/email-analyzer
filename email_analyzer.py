#!/usr/bin/env python3
"""
Email Inbox Analysis Tool
Analyzes sender distribution in your email inbox via IMAP
"""

import imaplib
import email
from email.header import decode_header
from collections import Counter
import sys
from typing import Dict, List, Tuple

try:
    import config
except ImportError:
    print("Error: config.py not found!")
    print("Please copy config.py.template to config.py and fill in your credentials.")
    sys.exit(1)


class IMAPConnection:
    """Handles IMAP connection and disconnection"""

    def __init__(self, server: str, port: int, email_addr: str, password: str):
        self.server = server
        self.port = port
        self.email = email_addr
        self.password = password
        self.connection = None

    def connect(self) -> imaplib.IMAP4_SSL:
        """Establish secure IMAP connection"""
        try:
            print(f"Connecting to {self.server}:{self.port}...")
            self.connection = imaplib.IMAP4_SSL(self.server, self.port)
            self.connection.login(self.email, self.password)
            print(f"Successfully logged in as {self.email}")
            return self.connection
        except imaplib.IMAP4.error as e:
            print(f"IMAP Error: {e}")
            print("\nPossible issues:")
            print("- Invalid credentials")
            print("- App password not enabled (required for Gmail)")
            print("- IMAP not enabled in email settings")
            sys.exit(1)
        except Exception as e:
            print(f"Connection error: {e}")
            sys.exit(1)

    def disconnect(self):
        """Close IMAP connection"""
        if self.connection:
            try:
                self.connection.close()
                self.connection.logout()
                print("\nDisconnected from server.")
            except:
                pass


class EmailAnalyzer:
    """Analyzes email inbox and generates sender statistics"""

    def __init__(self, imap_connection: imaplib.IMAP4_SSL, folder: str = "INBOX"):
        self.connection = imap_connection
        self.folder = folder
        self.sender_counts = Counter()
        self.total_emails = 0

    def decode_email_header(self, header_value: str) -> str:
        """Decode email header handling various encodings"""
        if not header_value:
            return ""

        decoded_parts = decode_header(header_value)
        decoded_string = ""

        for content, encoding in decoded_parts:
            if isinstance(content, bytes):
                try:
                    decoded_string += content.decode(encoding or 'utf-8', errors='replace')
                except:
                    decoded_string += content.decode('utf-8', errors='replace')
            else:
                decoded_string += content

        return decoded_string

    def extract_sender_email(self, from_header: str) -> str:
        """Extract email address from From header"""
        decoded = self.decode_email_header(from_header)

        # From header is typically in format: "Name <email@example.com>" or just "email@example.com"
        if '<' in decoded and '>' in decoded:
            start = decoded.find('<') + 1
            end = decoded.find('>')
            return decoded[start:end].strip()
        else:
            # Just the email address
            return decoded.strip()

    def fetch_and_analyze(self) -> Tuple[int, Dict[str, int]]:
        """Fetch all emails from inbox and analyze sender distribution"""
        try:
            # Select the mailbox
            status, messages = self.connection.select(self.folder, readonly=True)
            if status != 'OK':
                print(f"Error: Could not select folder '{self.folder}'")
                return 0, {}

            # Get all email IDs
            status, data = self.connection.search(None, 'ALL')
            if status != 'OK':
                print("Error: Could not search emails")
                return 0, {}

            email_ids = data[0].split()
            self.total_emails = len(email_ids)

            if self.total_emails == 0:
                print(f"No emails found in {self.folder}")
                return 0, {}

            print(f"\nFound {self.total_emails} emails in {self.folder}")
            print("Fetching email headers (this may take a moment)...")

            # Fetch headers for each email
            for i, email_id in enumerate(email_ids, 1):
                # Show progress every 50 emails or at the end
                if i % 50 == 0 or i == self.total_emails:
                    progress = (i / self.total_emails) * 100
                    print(f"Progress: {i}/{self.total_emails} ({progress:.1f}%)", end='\r')

                # Fetch only the header (faster than fetching entire email)
                status, msg_data = self.connection.fetch(email_id, '(BODY.PEEK[HEADER.FIELDS (FROM)])')

                if status == 'OK' and msg_data and msg_data[0]:
                    # Parse the email header
                    raw_email = msg_data[0][1]
                    email_message = email.message_from_bytes(raw_email)

                    # Extract sender
                    from_header = email_message.get('From', '')
                    if from_header:
                        sender_email = self.extract_sender_email(from_header)
                        if sender_email:
                            self.sender_counts[sender_email] += 1

            print()  # New line after progress indicator
            return self.total_emails, dict(self.sender_counts)

        except Exception as e:
            print(f"\nError during analysis: {e}")
            return 0, {}

    def display_results(self, show_top_n: int = None):
        """Display analysis results in formatted output"""
        if self.total_emails == 0:
            print("\nNo emails to analyze.")
            return

        print("\n" + "="*60)
        print("Email Inbox Analysis")
        print("="*60)
        print(f"Total emails analyzed: {self.total_emails}")
        print(f"Unique senders: {len(self.sender_counts)}")
        print("\nSender Distribution:")
        print("-"*60)

        # Sort by count (descending)
        sorted_senders = self.sender_counts.most_common(show_top_n)

        for rank, (sender, count) in enumerate(sorted_senders, 1):
            percentage = (count / self.total_emails) * 100
            print(f"{rank:3d}. {sender:40s} {count:5d} emails ({percentage:5.1f}%)")

        if show_top_n and len(self.sender_counts) > show_top_n:
            remaining = len(self.sender_counts) - show_top_n
            print(f"\n... and {remaining} more senders")

        print("="*60)


def main():
    """Main entry point"""
    print("Email Inbox Analysis Tool")
    print("-"*40)

    # Validate configuration
    if not hasattr(config, 'EMAIL') or not hasattr(config, 'PASSWORD'):
        print("Error: EMAIL and PASSWORD must be set in config.py")
        sys.exit(1)

    if config.EMAIL == "your.email@gmail.com" or config.PASSWORD == "your-app-password-here":
        print("Error: Please update config.py with your actual credentials")
        print("See config.py.template for instructions")
        sys.exit(1)

    # Connect to IMAP server
    imap_conn = IMAPConnection(
        server=config.IMAP_SERVER,
        port=config.IMAP_PORT,
        email_addr=config.EMAIL,
        password=config.PASSWORD
    )

    try:
        connection = imap_conn.connect()

        # Analyze emails
        analyzer = EmailAnalyzer(
            imap_connection=connection,
            folder=getattr(config, 'FOLDER', 'INBOX')
        )

        total, senders = analyzer.fetch_and_analyze()

        # Display results
        show_top_n = getattr(config, 'SHOW_TOP_N', None)
        analyzer.display_results(show_top_n=show_top_n)

    finally:
        imap_conn.disconnect()


if __name__ == "__main__":
    main()
