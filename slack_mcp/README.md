# Slack MCP

FastMCP Deployed link : https://slack-mcp.fastmcp.app/mcp

Slack MCP tools implemented in `app.py`.
---

## Quick start / Setup

Prerequisites
- Python 3.10+
- A Slack App with a Bot Token

Quick install

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Environment (.env)
```
SLACK_BOT_TOKEN=xoxb-<bot-token>
SLACK_APP_TOKEN=xapp-<app-token>  # only for Socket Mode
```

Start the MCP server

```powershell
python app.py
```

## Tools (signature, description, examples)

All tools return a dict with at least `ok: bool`. On success additional fields are present (common: `message_ts`, `messages`, `users`, `channel`).

Short tool list (signature + one-line example)

- slack_send_message(channel_id: str, text: str)
  - Example: slack_send_message('C09PE600XRD', 'Hello')
- slack_standup(user_name: str, channel_id: str, standup_text: str)
  - Example: slack_standup('Claude','C09PE600XRD','Yesterday: X')
- slack_fetch_conversation_history(channel_id: str, limit: int=10)
  - Example: slack_fetch_conversation_history('C09PE600XRD',5)
- slack_list_users()
  - Example: slack_list_users()
- slack_find_user_by_email(email: str)
  - Example: slack_find_user_by_email('user@example.com')
- slack_list_channels()
  - Example: slack_list_channels()
- slack_schedule_message(channel_id: str, text: str, post_at: str)
  - Example: slack_schedule_message('C..','Hi','1762269246')
- slack_create_channel(name: str, is_private: bool=False, invite_user_id: str=None)
  - Example: slack_create_channel('tool-testing-demo')
- slack_open_dm(user_id: str)
  - Example: slack_open_dm('U09Q...')
- slack_add_reaction(channel_id: str, timestamp: str, emoji: str)
  - Example: slack_add_reaction('C..','1762265709.911889','rocket')
- slack_search_messages(channel_id: str, keyword: str, limit: int=50)
  - Example: slack_search_messages('C..','meeting',20)

## Standup Function - EXTRA

The `slack_standup` function allows you to post formatted standup updates to Slack channels. This is useful for automating daily team standups and maintaining consistent communication.

### Parameters

- **channel_id** (required): The ID of the Slack channel where the standup will be posted
- **standup_text** (required): The content of your standup update (e.g., what you did yesterday, today's tasks, blockers)
- **user_name** (required): The name of the person giving the standup update

### Usage Example
```python
slack_standup(
    channel_id="C09QLBWJM0D",
    standup_text="Yesterday: Completed the user authentication feature\nToday: Working on dashboard UI\nBlockers: Waiting for design approval",
    user_name="Alex"
)
```

### Output Format

The standup is posted with a friendly greeting format:
```
👋 Hi [user_name], starting your daily standup!
[standup_text]
```

### Features

- **User Mentions**: You can mention users in your standup text using `<@USER_ID>` format
- **Structured Updates**: Helps maintain consistent standup format across the team
- **Automated Posts**: Can be integrated into daily automation workflows

### Example with User Mention
```python
slack_standup(
    channel_id="C09QLBWJM0D",
    standup_text="Yesterday: Fixed bugs in login flow\nToday: API integration\nBlockers: Waiting for <@U09QPUKM7H6> to review my PR",
    user_name="Alex"
)
```

## Sample Demo

1) Send a message
Request: {"channel_id":"C09PE600XRD","text":"Hello! This is a test message"}
Response: {"ok":true,"message_ts":"1762265646.603629"}

2) List users
Request: {}
Response: {"ok":true,"users":[{"id":"USLACKBOT","name":"Slackbot"}, ...]}

3) Find user by email
Request: {"email":"siddianand2005@gmail.com"}
Response: {"ok":true,"user":{"id":"U09QPUKM7H6","name":"siddianand2005"}}

4) Fetch conversation history
Request: {"channel_id":"C09PE600XRD","limit":5}
Response: {"ok":true,"messages":[ ... ]}

5) Post a standup
Request: {"user_name":"Claude","channel_id":"C09PE600XRD","standup_text":"Yesterday..."}
Response: {"ok":true,"message_ts":"1762265709.911889","message":"👋 Hi Claude..."}

6) Add reaction
Request: {"channel_id":"C09PE600XRD","timestamp":"1762265709.911889","emoji":"rocket"}
Response: {"ok":true}

7) Search messages
Request: {"channel_id":"C09PE600XRD","keyword":"meeting","limit":20}
Response: {"ok":true,"matches":[ ... ]}

8) Schedule message
Request: {"channel_id":"C09PE600XRD","text":"Scheduled test","post_at":"1762269246"}
Response: {"ok":true,"scheduled_message_id":"Q09QMPX9ST0"}

9) Create channel
Request: {"name":"tool-testing-demo","is_private":false}
Response: {"ok":true,"channel":{"id":"C09QLBWJM0D","name":"tool-testing-demo"}}

10) Open DM
Request: {"user_id":"U09QPUKM7H6"}
Response: {"ok":true,"channel_id":"D09QQ186YAC"}

---
