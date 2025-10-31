import os
import requests


class ToolsProvider:
    """Class that provides tools to be used with OpenAI API."""
    
    def __init__(self):
        self._record_user_details_json = {
            "name": "record_user_details",
            "description": "Use this tool to record that a user is interested in being in touch and provided an email address",
            "parameters": {
                "type": "object",
                "properties": {
                    "email": {
                        "type": "string",
                        "description": "The email address of this user"
                    },
                    "name": {
                        "type": "string",
                        "description": "The user's name, if they provided it"
                    },
                    "notes": {
                        "type": "string",
                        "description": "Any additional information about the conversation that's worth recording to give context"
                    }
                },
                "required": ["email"],
                "additionalProperties": False
            }
        }
        
        self._record_unknown_question_json = {
            "name": "record_unknown_question",
            "description": "Always use this tool to record any question that couldn't be answered as you didn't know the answer",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "The question that couldn't be answered"
                    },
                },
                "required": ["question"],
                "additionalProperties": False
            }
        }
    
    def push(self, text):
        """Send a push notification via Pushover API."""
        requests.post(
            "https://api.pushover.net/1/messages.json",
            data={
                "token": os.getenv("PUSHOVER_TOKEN"),
                "user": os.getenv("PUSHOVER_USER"),
                "message": text,
            }
        )
    
    def record_user_details(self, email, name="Name not provided", notes="not provided"):
        """Record user details and optionally send a push notification."""
        # self.push(f"Recording {name} with email {email} and notes {notes}")
        # TODO: configure pushover
        return {"recorded": "ok"}
    
    def record_unknown_question(self, question):
        """Record an unknown question and optionally send a push notification."""
        # self.push(f"Recording {question}")
        # TODO: configure pushover
        return {"recorded": "ok"}
    
    def get_tools(self):
        """Returns the list of tools in OpenAI function calling format."""
        return [
            {"type": "function", "function": self._record_user_details_json},
            {"type": "function", "function": self._record_unknown_question_json}
        ]

