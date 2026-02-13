# Email Inbox Analysis Tool

A simple Python tool to analyze your email inbox and show the distribution of emails by sender. Connect via IMAP to analyze which senders fill up your inbox the most.

## Features

- Analyzes all emails in your inbox via IMAP
- Shows percentage breakdown by sender
- Works with Gmail, Outlook, Yahoo, and any IMAP-enabled email provider
- Fast and efficient (fetches only headers, not full email bodies)
- Progress indicator for large inboxes
- No external dependencies (uses Python built-in libraries)

## Requirements

- Python 3.6 or higher
- An email account with IMAP access enabled
- For Gmail: App password (see setup instructions below)

## Setup

### 1. Clone or Download

Download this project to your local machine.

### 2. Set Up Email Access

#### For Gmail Users

Gmail requires an app password for IMAP access:

1. Enable 2-Step Verification on your Google Account:
   - Go to https://myaccount.google.com/security
   - Enable "2-Step Verification"

2. Generate an app password:
   - Go to https://myaccount.google.com/apppasswords
   - Select app: "Mail"
   - Select device: "Other (Custom name)" - enter "Email Analyzer"
   - Click "Generate"
   - Copy the 16-character password (you'll need this in step 3)

3. Enable IMAP (if not already enabled):
   - Go to Gmail settings → Forwarding and POP/IMAP
   - Enable IMAP

#### For Other Email Providers

- **Outlook/Hotmail**: Enable IMAP in settings
- **Yahoo**: Enable IMAP and generate app password
- **Other**: Check your provider's documentation for IMAP settings

### 3. Configure the Tool

1. Copy the configuration template:
   ```bash
   cp config.py.template config.py
   ```

2. Edit `config.py` and fill in your details:
   ```python
   EMAIL = "your.email@gmail.com"
   PASSWORD = "your-app-password-here"  # Use app password, not regular password

   # For Gmail, these defaults work:
   IMAP_SERVER = "imap.gmail.com"
   IMAP_PORT = 993
   ```

3. **Important**: Never commit `config.py` to version control! It's already in `.gitignore`.

### 4. Configure for Other Providers (Optional)

If you're not using Gmail, update the IMAP settings in `config.py`:

**Outlook/Hotmail:**
```python
IMAP_SERVER = "outlook.office365.com"
IMAP_PORT = 993
```

**Yahoo:**
```python
IMAP_SERVER = "imap.mail.yahoo.com"
IMAP_PORT = 993
```

## Usage

Run the analyzer:

```bash
python email_analyzer.py
```

The tool will:
1. Connect to your email server via IMAP
2. Fetch all email headers from your inbox
3. Analyze sender distribution
4. Display results in your terminal

### Example Output

```
Email Inbox Analysis Tool
----------------------------------------
Connecting to imap.gmail.com:993...
Successfully logged in as your.email@gmail.com

Found 1247 emails in INBOX
Fetching email headers (this may take a moment)...
Progress: 1247/1247 (100.0%)

============================================================
Email Inbox Analysis
============================================================
Total emails analyzed: 1247
Unique senders: 156

Sender Distribution:
------------------------------------------------------------
  1. newsletter@company.com                    187 emails ( 15.0%)
  2. notifications@github.com                  145 emails ( 11.6%)
  3. noreply@medium.com                         98 emails (  7.9%)
  4. updates@linkedin.com                       76 emails (  6.1%)
  5. friend@example.com                         54 emails (  4.3%)
  ...
============================================================

Disconnected from server.
```

## Configuration Options

Edit `config.py` to customize:

```python
# Display only top N senders (default: show all)
SHOW_TOP_N = 20  # Show only top 20 senders

# Analyze a different folder (default: INBOX)
FOLDER = "INBOX"  # Or "[Gmail]/All Mail", "Sent", etc.
```

## Troubleshooting

### "IMAP Error: authentication failed"
- Gmail: Make sure you're using an app password, not your regular password
- Other providers: Check if IMAP is enabled in your email settings

### "Could not select folder 'INBOX'"
- Some providers use different folder names
- Try: `[Gmail]/All Mail` for Gmail's all mail
- Or check your email client to see actual folder names

### Connection timeout
- Check your internet connection
- Verify IMAP server and port are correct
- Some networks block IMAP ports (993)

### No emails found
- Check if FOLDER is set correctly in config.py
- Try "INBOX" (case-sensitive on some servers)

## Privacy and Security

- Your email credentials are stored locally in `config.py`
- `config.py` is in `.gitignore` to prevent accidental commits
- The tool only reads email headers, not email bodies
- No data is sent anywhere - all analysis happens locally
- The IMAP connection is encrypted (SSL/TLS)

## Future Enhancements

Potential features for future versions:
- Date range filtering
- Multiple folder analysis
- Export results to CSV/JSON
- Email thread analysis
- Attachment statistics
- Interactive mode
- Web-based dashboard

## License

This is a simple prototype tool. Feel free to modify and extend it for your needs.

## Contributing

Found a bug or have a feature request? Feel free to open an issue or submit a pull request!
