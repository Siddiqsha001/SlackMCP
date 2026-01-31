from fastmcp import FastMCP
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
import os
from dotenv import load_dotenv
#mcp server side
load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
if not SLACK_BOT_TOKEN:
    raise ValueError("SLACK_BOT_TOKEN not found in environment variables")
client = WebClient(token=SLACK_BOT_TOKEN)

mcp = FastMCP("Slack Automation MCP Server")

#Send a message to a channel
@mcp.tool()
def slack_send_message(channel_id: str, text: str) -> dict:
    """Send a message to a Slack channel."""
    try:
        response = client.chat_postMessage(channel=channel_id, text=text)
        return {"ok": True, "message_ts": response["ts"]}
    except SlackApiError as e:
        return {"ok": False, "error": str(e)}

#Standup tool - can be called from Claude or other MCP clients
@mcp.tool()
def slack_standup(user_name: str, channel_id: str, standup_text: str) -> dict:
    """Post a standup update to a Slack channel."""
    try:
        message = f"Hi {user_name}, starting your daily standup!\n{standup_text}"
        response = client.chat_postMessage(channel=channel_id, text=message)
        return {"ok": True, "message_ts": response["ts"], "message": message}
    except SlackApiError as e:
        return {"ok": False, "error": str(e)}

#Fetch conversation history
@mcp.tool()
def slack_fetch_conversation_history(channel_id: str, limit: int = 10) -> dict:
    """Fetch the latest messages from a channel."""
    try:
        response = client.conversations_history(channel=channel_id, limit=limit)
        return {"ok": True, "messages": response["messages"]}
    except SlackApiError as e:
        return {"ok": False, "error": str(e)}

#List all users
@mcp.tool()
def slack_list_users() -> dict:
    """List all users in the workspace."""
    try:
        response = client.users_list()
        users = [{"id": u["id"], "name": u["real_name"], "email": u.get("profile", {}).get("email", "")} for u in response["members"]]
        return {"ok": True, "users": users}
    except SlackApiError as e:
        return {"ok": False, "error": str(e)}

#Find user by email
@mcp.tool()
def slack_find_user_by_email(email: str) -> dict:
    """Find a user by email."""
    try:
        response = client.users_lookupByEmail(email=email)
        return {"ok": True, "user": response["user"]}
    except SlackApiError as e:
        return {"ok": False, "error": str(e)}

#List all channels
@mcp.tool()
def slack_list_channels() -> dict:
    """List all channels in the workspace."""
    try:
        response = client.conversations_list()
        channels = [{"id": c["id"], "name": c["name"]} for c in response["channels"]]
        return {"ok": True, "channels": channels}
    except SlackApiError as e:
        return {"ok": False, "error": str(e)}

#Schedule a message
@mcp.tool()
def slack_schedule_message(channel_id: str, text: str, post_at: str) -> dict:
    """Schedule a message to be sent later (post_at is a Unix timestamp)."""
    try:
        response = client.chat_scheduleMessage(channel=channel_id, text=text, post_at=post_at)
        return {"ok": True, "scheduled_message_id": response["scheduled_message_id"]}
    except SlackApiError as e:
        return {"ok": False, "error": str(e)}

#Create a new channel
@mcp.tool()
def slack_create_channel(name: str, is_private: bool = False, invite_user_id: str = None) -> dict:
    """Create a new channel and optionally invite a user to it.
    
    Args:
        name: Channel name (lowercase, no spaces, use hyphens)
        is_private: If True, creates a private channel (default: False for public)
        invite_user_id: Optional user ID to invite to the channel after creation
    
    Returns:
        dict with channel info, status, and instructions for joining
    
    Note: The channel won't appear in users' sidebars until they join it.
          Use Ctrl+K (Cmd+K on Mac) and search for the channel name to join.
    """
    try:
        # Create the channel
        response = client.conversations_create(name=name, is_private=is_private)
        channel = response["channel"]
        channel_id = channel["id"]
        
        result = {
            "ok": True, 
            "channel": {
                "id": channel_id,
                "name": channel["name"],
                "is_private": channel.get("is_private", False),
                "created": channel.get("created", 0)
            },
            "instructions": f"Channel #{channel['name']} created! To see it in Slack: Press Ctrl+K (Cmd+K on Mac), search '{name}', then click to join."
        }
        
        # Invite user if specified
        if invite_user_id:
            try:
                client.conversations_invite(channel=channel_id, users=invite_user_id)
                result["user_invited"] = True
                result["instructions"] = f"Channel #{channel['name']} created and you've been invited! Check your Slack sidebar or press Ctrl+K to find it."
            except SlackApiError as invite_error:
                invite_error_msg = invite_error.response.get("error", str(invite_error))
                if invite_error_msg == "already_in_channel":
                    result["user_invited"] = True
                else:
                    result["user_invited"] = False
                    result["invite_error"] = invite_error_msg
        
        return result
        
    except SlackApiError as e:
        error_msg = e.response.get("error", str(e))
        # Provide helpful error messages
        if error_msg == "missing_scope":
            return {
                "ok": False, 
                "error": "missing_scope",
                "message": "Bot needs 'channels:manage' and/or 'groups:write' permission. Go to Slack App settings > OAuth & Permissions > Bot Token Scopes and add these scopes."
            }
        elif error_msg == "name_taken":
            return {"ok": False, "error": "name_taken", "message": f"Channel '{name}' already exists"}
        elif error_msg == "invalid_name":
            return {"ok": False, "error": "invalid_name", "message": "Channel name must be lowercase, no spaces (use hyphens)"}
        else:
            return {"ok": False, "error": error_msg, "message": str(e)}

#Open a direct message
@mcp.tool()
def slack_open_dm(user_id: str) -> dict:
    """Open a direct message channel with a user."""
    try:
        response = client.conversations_open(users=user_id)
        return {"ok": True, "channel_id": response["channel"]["id"]}
    except SlackApiError as e:
        return {"ok": False, "error": str(e)}

#Add a reaction
@mcp.tool()
def slack_add_reaction(channel_id: str, timestamp: str, emoji: str) -> dict:
    """Add a reaction (emoji) to a message."""
    try:
        client.reactions_add(channel=channel_id, timestamp=timestamp, name=emoji)
        return {"ok": True}
    except SlackApiError as e:
        return {"ok": False, "error": str(e)}

#Search messages
@mcp.tool()
def slack_search_messages(channel_id: str, keyword: str, limit: int = 50) -> dict:
    """Search messages by keyword (custom search using history)."""
    try:
        history = client.conversations_history(channel=channel_id, limit=limit)
        matched = [msg for msg in history["messages"] if keyword.lower() in msg.get("text", "").lower()]
        return {"ok": True, "matches": matched}
    except SlackApiError as e:
        return {"ok": False, "error": str(e)}

if __name__ == "__main__":
    mcp.run()
