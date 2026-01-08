# 🚀 Quick Start Guide

## ✅ System is Running

Both servers are now running with the updated code that includes team member creation.

**Frontend**: http://localhost:3000  
**Backend**: http://localhost:5000

---

## 🎯 How to Use (Fixed)

### Step 1: Create a Team Member
1. Open http://localhost:3000 in your browser
2. In the left panel "Create Team Member":
   - Team ID: `team-1` (default)
   - Member Name: Enter a name (e.g., "Alice")
   - Email: Enter an email (e.g., "alice@example.com")
3. Click "Create Member"
4. You'll see a success message and the member will appear in the list below

### Step 2: Select the Team Member
- Click on the created member in the "Team Members" list
- You'll see a green checkmark "✓ Member selected"

### Step 3: Submit a Mood
1. In the right panel "Submit Your Mood":
   - Click on a mood emoji (😢 😕 😐 🙂 😄)
   - Click "Submit Mood"
2. You'll see a success message

### Step 4: View Dashboard
- The dashboard automatically updates
- See team average, submissions, and alerts
- Click "Refresh Dashboard" to manually refresh

### Step 5: Explore Features
- **Team Members Tab**: See all team members' moods for today
- **7-Day Trend Tab**: View historical mood data
- **Alerts Tab**: Check active alerts

---

## 🔧 What Changed

### Backend Updates
- Added `/api/admin/team-members` endpoint to create team members
- Added `/api/admin/team-members/<team_id>` endpoint to list team members
- Team members must be created before submitting moods

### Frontend Updates
- Added "Create Team Member" panel
- Shows list of existing team members
- Click to select a member
- Prevents mood submission without a selected member
- Better error messages

---

## 📝 Example Workflow

```
1. Create Team Member
   Name: "Alice"
   Email: "alice@example.com"
   ↓
2. Select Member
   Click on "Alice" in the list
   ↓
3. Submit Mood
   Click 😄 (Very Happy)
   ↓
4. View Dashboard
   See team average: 😄 (5.0)
   Submissions: 1
   ↓
5. Create More Members
   Repeat steps 1-3 for more team members
   ↓
6. See Team Stats
   Dashboard updates with all submissions
```

---

## 🎨 UI Features

### Create Team Member Panel
- Input fields for name and email
- Create button
- List of existing members
- Click to select a member

### Submit Mood Panel
- Shows "✓ Member selected" when ready
- 5 emoji mood buttons
- Submit button
- Real-time feedback

### Dashboard
- Team statistics (average, submissions, members)
- Active alerts display
- Refresh button

### Tabs
- **Team Members**: Today's submissions
- **7-Day Trend**: Historical data
- **Alerts**: Active alerts

---

## ✨ Key Features Now Working

✅ Create team members  
✅ Select team members  
✅ Submit moods  
✅ View dashboard  
✅ See team statistics  
✅ Track trends  
✅ Monitor alerts  
✅ Real-time updates  

---

## 🐛 Troubleshooting

### "Team member not found" Error
- **Solution**: Create a team member first using the "Create Team Member" panel

### No team members showing
- **Solution**: Refresh the page or create a new member

### Dashboard not updating
- **Solution**: Click "Refresh Dashboard" button

### Can't submit mood
- **Solution**: Make sure a team member is selected (green checkmark visible)

---

## 📞 API Endpoints (For Reference)

### Create Team Member
```bash
POST /api/admin/team-members
{
  "team_id": "team-1",
  "user_id": "user-1",
  "name": "Alice",
  "email": "alice@example.com"
}
```

### Get Team Members
```bash
GET /api/admin/team-members/team-1
```

### Submit Mood
```bash
POST /api/mood/checkin
{
  "team_member_id": "member-id",
  "emoji": "😄",
  "timestamp": "2026-01-07T10:30:00"
}
```

### Get Dashboard
```bash
GET /api/dashboard/team-1
```

---

## 🎉 You're Ready!

1. Open http://localhost:3000
2. Create a team member
3. Submit a mood
4. View the dashboard

**Enjoy tracking your team's mood!**

---

**Status**: ✅ System Running  
**Frontend**: http://localhost:3000  
**Backend**: http://localhost:5000
