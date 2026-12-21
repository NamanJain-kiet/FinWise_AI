# Quick Start Guide - FinWise_AI

## 🚀 Fast Setup (5 minutes)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Initialize Database
```bash
python setup.py
```

### Step 3: Run Application
```bash
python app.py
```

### Step 4: Access Application
Open your browser and go to: `http://localhost:5000`

## 👤 First Steps

### 1. Create a Parent Account
- Click "Create an account" on login page
- Select "Parent Account"
- Fill in your details
- Login with your credentials

### 2. Create a Child Account (Optional)
- After logging in as parent, go to "Children" in sidebar
- Click "Add Child Account"
- Fill in child's details
- Child can now login separately

### 3. Add Your First Transaction
- On dashboard, use the "Add Transaction" form
- Enter amount, select category, add description
- Click "Add"

### 4. Add Bank Account (Optional)
- Go to "Bank Accounts" in sidebar
- Click "Add Bank Account"
- Enter bank details (account numbers are encrypted)

## 🎯 Key Features to Try

1. **Spending Limits**: Create a child account and try adding a transaction over ₹2000
2. **Approval Workflow**: Parent will see notification, can approve/deny
3. **Location Tracking**: Click "📍 Get Location" when adding transaction
4. **AI Assistant**: Click "🤖 AI Assistant" in sidebar, try voice commands
5. **Currency Conversion**: Change preferred currency in Profile
6. **Transaction Map**: View all transaction locations on map

## 🔧 Configuration (Optional)

### Enable Email Notifications
Set environment variables:
```bash
export SMTP_SERVER="smtp.gmail.com"
export SMTP_PORT="587"
export SMTP_USER="your-email@gmail.com"
export SMTP_PASSWORD="your-app-password"
```

### Enable Google Maps
```bash
export GOOGLE_MAPS_API_KEY="your-api-key"
```

## 📱 Testing Checklist

- [ ] Create parent account
- [ ] Create child account  
- [ ] Add transaction (under ₹2000)
- [ ] Add transaction (over ₹2000) - requires approval
- [ ] Parent approves transaction
- [ ] View transaction map
- [ ] Add bank account
- [ ] Download monthly HTML report
- [ ] Test AI assistant
- [ ] Enable 2FA

## 🆘 Troubleshooting

**Port already in use?**
- Change port in `app.py`: `socketio.run(app, port=5001)`

**Database errors?**
- Delete `database.db` and run `python setup.py` again

**WebSocket not working?**
- Check browser console for errors
- Ensure Socket.IO CDN is loaded

**Email not sending?**
- Check SMTP credentials
- For Gmail, use App Password (not regular password)

## 📚 Next Steps

- Read full [README.md](README.md) for detailed documentation
- Explore all features in the dashboard
- Set up production deployment (see README)

---

**Happy Tracking! 💰**



