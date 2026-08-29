# ZapDrop

A tiny, no-signup way to send a file from one device to another.

Upload a file, get a short code, share that code with whoever needs the file. They enter the code and download it. Once it's downloaded (or 30 minutes pass, whichever comes first), the file is gone for good.

**Live app:** https://zapdrop.streamlit.app/

## Why this exists

Sometimes email attachments get blocked by a corporate firewall, and a Drive or OneDrive link is too locked down to open on another network. ZapDrop sidesteps both problems. It's just a plain website, so it looks like any other page to most network filters, and there's nothing to sign into or install on either side.

## How to use it

### Sending a file

1. Open the app and go to the **Upload** tab.
2. Choose a file. You can also select several files at once, and they'll be zipped together automatically. (Browsers can't upload a whole folder directly, so zip it yourself first, or just select all the files inside it.)
3. Click **Get a share code**.
4. Copy the code shown and send it to the person you're sharing with (chat, text, whatever works). It's only shown once, so don't lose it.

### Receiving a file

1. Open the app and go to the **Download** tab.
2. Type in the code you were given.
3. Click **Fetch file**, then click **Download**.

That's it. No account, no app to install.

## Things to know

- **Files are never written to disk.** They sit in the server's memory only, so restarting or redeploying the app clears anything pending.
- **One code, one download.** As soon as a code is used successfully, it's deleted and can't be reused.
- **30 minute expiry.** If nobody redeems the code in time, the file is dropped automatically.
- **100 MB size limit.** Good for documents, photos, and most archives, not for large videos or huge datasets.
- **Not a vault.** The code is the only thing protecting a file, and the app is public on the internet. Great for quick, low-stakes transfers between your own devices or people you trust with the code. Not the place for anything highly sensitive or long-term.

## Running it yourself

```bash
pip install -r requirements.txt
streamlit run app.py
```

Deployed on [Streamlit Community Cloud](https://streamlit.io/cloud).
