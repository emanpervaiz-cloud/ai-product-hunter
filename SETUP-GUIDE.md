# Instagram Auto-Reply Setup Guide 🚀

## Overview
This n8n workflow automatically monitors your Instagram videos for new comments and sends intelligent, personalized replies within minutes.

## Features ✨
- **Smart Reply Generation**: AI-powered responses based on comment sentiment
- **No Duplicate Replies**: Tracks already-replied comments in a database
- **Multiple Reply Types**: Greetings, questions, love/appreciation, and default responses
- **Error Handling**: Built-in error management
- **Scheduled Monitoring**: Checks for new comments every 5 minutes
- **Optional Notifications**: Get notified when replies are sent

## Prerequisites 📋

### 1. Instagram Business/Creator Account
- You MUST have an Instagram Business or Creator account
- Convert your personal account: Settings → Account → Switch to Professional Account

### 2. Facebook Developer Account
- Create account at: https://developers.facebook.com/
- Create a new app for Instagram API access

### 3. Instagram API Access Token
Follow these steps:
1. Go to Facebook Developers Console
2. Create a new App → Select "Business" type
3. Add Instagram Basic Display or Instagram Graph API
4. Generate Access Token with permissions:
   - `instagram_basic`
   - `instagram_manage_comments`
   - `pages_read_engagement`
   - `pages_manage_metadata`

### 4. n8n Installation
Choose one method:

#### Option A: Cloud (Easiest)
- Sign up at https://n8n.io/cloud/

#### Option B: Docker (Recommended for local)
```bash
docker run -it --rm --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n n8nio/n8n
```

#### Option C: npm
```bash
npm install n8n -g
n8n start
```

## Setup Instructions 🔧

### Step 1: Import Workflow
1. Open n8n (default: http://localhost:5678)
2. Click "Workflows" → "Import from File"
3. Select `instagram-auto-reply-workflow.json`
4. The workflow will be imported with all nodes configured

### Step 2: Configure Instagram Credentials
1. Click on any Instagram node in the workflow
2. Click "Create New Credential"
3. Select "Instagram API"
4. Enter your credentials:
   - **Access Token**: Your Instagram Graph API token
   - **Username**: Your Instagram username (optional)
5. Click "Save"

### Step 3: Configure Environment Variables
Add these to your n8n environment:

```bash
INSTAGRAM_USERNAME=your_instagram_username
INSTAGRAM_ACCESS_TOKEN=your_access_token
```

For Docker:
```bash
docker run -it --rm --name n8n \
  -p 5678:5678 \
  -e INSTAGRAM_USERNAME=your_username \
  -e INSTAGRAM_ACCESS_TOKEN=your_token \
  -v n8n_data:/home/node/.n8n \
  n8nio/n8n
```

### Step 4: Database Setup
The workflow uses SQLite to track replied comments. The database will be created automatically when you first run the workflow. No additional setup needed!

### Step 5: Customize Reply Messages (Optional)
1. Open the "Generate Smart Reply" node
2. Edit the reply templates in the JavaScript code:

```javascript
const replies = {
  greeting: [
    `Hi @${username}! 😊 Thanks for watching!`,
    // Add your custom greetings
  ],
  positive: [
    `Thank you @${username}! 💖 Your support means a lot!`,
    // Add your custom positive replies
  ],
  // ... more categories
};
```

### Step 6: Adjust Check Frequency
1. Click on "Schedule Trigger" node
2. Modify the interval (default: every 5 minutes)
3. Options: Every minute, 5 minutes, 15 minutes, hourly, etc.

**Note**: Instagram API has rate limits. Don't set it too frequently!

### Step 7: Activate Workflow
1. Click the toggle switch at the top right to "Active"
2. The workflow will now run automatically!

## How It Works 🔄

1. **Schedule Trigger**: Runs every 5 minutes
2. **Get Recent Videos**: Fetches your latest 10 media posts
3. **Filter Videos Only**: Only processes video posts
4. **Get Comments**: Retrieves all comments on each video
5. **Check Database**: Verifies if we've already replied
6. **Filter New Comments**: Only processes new, un-replied comments
7. **Generate Smart Reply**: Creates contextual reply based on comment
8. **Post Reply**: Sends the reply to Instagram
9. **Save to Database**: Records the reply to prevent duplicates
10. **Notify**: Optional notification (Slack, email, etc.)

## Smart Reply Categories 🤖

The workflow intelligently categorizes comments:

| Comment Type | Detection Keywords | Reply Style |
|--------------|-------------------|-------------|
| **Greeting** | hi, hello, hey | Friendly welcome |
| **Question** | Contains "?" | Helpful response |
| **Love/Appreciation** | love, heart, amazing, awesome | Gratitude with emotion |
| **Positive** | good, nice, cool, thanks | Appreciative |
| **Default** | Everything else | Generic thanks |

## Customization Options 🎨

### 1. Add More Reply Variations
Edit the `replies` object in "Generate Smart Reply" node to add more variety.

### 2. Filter Specific Keywords
Add a filter node to skip or prioritize certain comments:
```javascript
if (comment.includes('spam_word')) {
  return null; // Skip this comment
}
```

### 3. Add Delay Between Replies
To appear more human, add a "Wait" node between replies:
- Insert "Wait" node after "Filter New Comments"
- Set random delay: 30-120 seconds

### 4. Language Detection
Add language detection to reply in the commenter's language:
```javascript
const language = detectLanguage($json.comment_text);
// Select reply template based on language
```

## Troubleshooting 🔧

### Issue: "Authentication failed"
- **Solution**: Regenerate your Instagram access token
- Ensure your app has correct permissions
- Check if token has expired (they expire after 60 days)

### Issue: "No comments found"
- **Solution**: Verify your videos have comments
- Check Instagram API permissions
- Ensure your account is Business/Creator type

### Issue: "Rate limit exceeded"
- **Solution**: Reduce check frequency
- Instagram limits: ~200 API calls per hour per user
- Increase interval between checks

### Issue: "Database errors"
- **Solution**: Check n8n has write permissions
- Delete and reinitialize database: Run "Initialize Database" node manually

### Issue: "Duplicate replies"
- **Solution**: Database not saving correctly
- Check SQLite node configuration
- Verify comment_id is being captured

## API Rate Limits ⚠️

Instagram Graph API limits:
- **200 calls per hour** per user
- **App-level limits** vary by app tier

This workflow uses approximately:
- ~2-5 API calls per execution (depending on videos/comments)
- At 5-minute intervals: ~12 executions/hour = 24-60 calls/hour
- Well within limits! ✅

## Security Best Practices 🔒

1. **Never share your access token**
2. **Use environment variables** for sensitive data
3. **Regenerate tokens periodically** (every 60 days)
4. **Enable 2FA** on your Instagram account
5. **Monitor your API usage** in Facebook Developer Console

## Advanced Features 🚀

### Add Sentiment Analysis
Integrate with OpenAI or other AI services:
1. Add "HTTP Request" node
2. Send comment to sentiment analysis API
3. Generate contextual reply based on sentiment

### Multi-Language Support
1. Detect comment language
2. Maintain reply templates in multiple languages
3. Reply in commenter's language

### Auto-Like Comments
Add before replying:
1. Insert Instagram "Like Comment" node
2. Like the comment before replying

### Schedule Different Replies by Time
Reply differently based on time of day:
```javascript
const hour = new Date().getHours();
if (hour < 12) {
  reply = `Good morning @${username}! ☀️`;
} else if (hour < 18) {
  reply = `Good afternoon @${username}! 🌤️`;
} else {
  reply = `Good evening @${username}! 🌙`;
}
```

## Testing 🧪

### Test the Workflow
1. Leave a test comment on your own video
2. Click "Execute Workflow" manually in n8n
3. Check if reply appears on Instagram
4. Verify database entry was created

### Debug Mode
1. Enable "Save Executions" in workflow settings
2. View execution logs for each run
3. Check node outputs to debug issues

## Monitoring 📊

### View Execution History
1. Go to "Executions" tab in n8n
2. See all workflow runs and their status
3. Review any errors or failures

### Success Metrics
Track in your database:
```sql
SELECT COUNT(*) as total_replies FROM replied_comments;
SELECT COUNT(*) as today_replies FROM replied_comments WHERE DATE(replied_at) = DATE('now');
```

## FAQ ❓

**Q: Will this work with personal Instagram accounts?**
A: No, you need a Business or Creator account for API access.

**Q: Can I reply to DMs too?**
A: Not with this workflow. Instagram's API has limited DM access.

**Q: How do I stop the auto-replies?**
A: Simply deactivate the workflow in n8n (toggle to "Inactive").

**Q: Can I customize replies per video?**
A: Yes! Add logic to check media_id and customize replies accordingly.

**Q: Is this against Instagram's terms?**
A: No, as long as you use the official API and don't spam users.

## Support & Resources 📚

- **n8n Documentation**: https://docs.n8n.io/
- **Instagram Graph API**: https://developers.facebook.com/docs/instagram-api/
- **n8n Community**: https://community.n8n.io/

## Updates & Maintenance 🔄

### Token Refresh (Every 60 days)
1. Go to Facebook Developers Console
2. Generate new long-lived access token
3. Update in n8n credentials

### Workflow Updates
- Check for Instagram API changes
- Update node versions in n8n
- Backup your workflow regularly

## Conclusion 🎉

You now have a fully automated Instagram comment reply system! This workflow will help you:
- ✅ Engage with your audience 24/7
- ✅ Never miss a comment
- ✅ Build stronger community relationships
- ✅ Save hours of manual work

**Pro Tip**: Monitor the first few days to ensure replies are appropriate, then let it run automatically!

Happy automating! 🚀✨
