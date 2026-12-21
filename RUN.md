# How to Run FinWise_AI on Localhost

## Quick Steps to Run Your Application

### Step 1: Activate Virtual Environment (if you have one)

**Windows PowerShell:**
```powershell
cd E:\SPFT
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**
```cmd
cd E:\SPFT
.venv\Scripts\activate.bat
```

**If you don't have a virtual environment yet:**
```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

### Step 2: Install Dependencies

```powershell
pip install -r requirements.txt
```

### Step 3: Initialize Database (First Time Only)

```powershell
python setup.py
```

This will create the database and an admin user.

### Step 4: Run the Application

```powershell
python app.py
```

You should see output like:
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

### Step 5: Access the Application

Open your web browser and go to:
```
http://localhost:5000
```

or

```
http://127.0.0.1:5000
```

## First Login

1. **Create a new account:**
   - Click "Create an account" on the login page
   - Select "Parent Account"
   - Fill in your details
   - Click "Create Account"

2. **Or use the admin account** (if you ran setup.py):
   - Email: `admin@spft.com`
   - Password: `admin123`
   - ⚠️ **Change this password immediately after first login!**

## Troubleshooting

### Port 5000 Already in Use?

If you see an error that port 5000 is already in use:

1. **Option 1:** Close the other application using port 5000
2. **Option 2:** Change the port in `app.py`:
   - Open `app.py`
   - Find the last line: `socketio.run(app, debug=True, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)`
   - Change `port=5000` to `port=5001` (or any other available port)
   - Access at `http://localhost:5001`

### Module Not Found Errors?

Make sure you've installed all dependencies:
```powershell
pip install -r requirements.txt
```

### Database Errors?

If you see database-related errors:
```powershell
# Delete the old database (if exists)
Remove-Item database.db -ErrorAction SilentlyContinue

# Reinitialize
python setup.py
```

### WebSocket Connection Issues?

- Make sure you're accessing via `http://localhost:5000` (not `https://`)
- Check browser console (F12) for any errors
- Ensure Socket.IO CDN is loading (check Network tab)

## Running in Background (Optional)

If you want to keep the server running in the background:

**Windows PowerShell:**
```powershell
Start-Process python -ArgumentList "app.py" -WindowStyle Hidden
```

Or simply keep the terminal window open while using the application.

## Stopping the Server

Press `Ctrl + C` in the terminal where the server is running.

---

**That's it! Your application should now be running on localhost! 🚀**



