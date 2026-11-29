
class AgentCommunication:
    def __init__(self):
        self.messages = []

    # Send a message from one agent to another
    def send_message(self, sender, receiver, message,
                     message_type="information"):

        message_record = {
            "sender": sender,
            "receiver": receiver,
            "message": message,
            "message_type": message_type
        }

        self.messages.append(message_record)
        return message_record

    # Get all messages received by a particular agent
    def get_messages_for(self, receiver):
        return [
            message for message in self.messages
            if message["receiver"] == receiver
        ]

    # Get all messages sent by a particular agent
    def get_messages_from(self, sender):
        return [
            message for message in self.messages
            if message["sender"] == sender
        ]

    # Get complete communication history
    def get_all_messages(self):
        return self.messages

    # Send a challenge to another agent
    def send_challenge(self, sender, receiver, message):
        return self.send_message(
            sender,
            receiver,
            message,
            "challenge"
        )

    # Send a correction or response
    def send_correction(self, sender, receiver, message):
        return self.send_message(
            sender,
            receiver,
            message,
            "correction"
        )
