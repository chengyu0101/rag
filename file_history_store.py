import os
import json
from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict
from typing import Sequence
from langchain_core.chat_history import BaseChatMessageHistory
import config_data as config


def get_file_chat_message_history(session_id):
    return FileChatMessageHistory(session_id, config.file_chat_message_history_path)


class FileChatMessageHistory(BaseChatMessageHistory):

    def __init__(self, sesssion_id, storage_path):
        self.session_id = sesssion_id
        # 不同会话Id文件所存储的位置
        self.storage_path = storage_path
        self.file_path = os.path.join(self.storage_path, self.session_id)
        # 确保文件夹是存在的
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

    def add_message(self, message: BaseMessage) -> None:
        all_messages = list(self.messages)
        all_messages.append(message)

        new_messages = [message_to_dict(m) for m in all_messages]

        # 将消息列表写入文件
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(new_messages, f)

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        all_messages = list(self.messages)
        all_messages.extend(messages)

        new_messages = [message_to_dict(m) for m in all_messages]

        # 将消息列表写入文件
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(new_messages, f)

    @property
    def messages(self) -> list[BaseMessage]:
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                messages_data = json.load(f)
            return messages_from_dict(messages_data)
        except:
            return []

    def clear(self) -> None:
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump([], f)
