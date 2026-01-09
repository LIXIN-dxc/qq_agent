import requests
import json
from typing import Dict, List, Optional, Union


class LLOneBotConfig:
    """LLOneBot基础配置类"""

    def __init__(self, base_url: str = "http://127.0.0.1:3000", access_token: str = None):
        self.base_url = base_url.rstrip('/')
        self.access_token = access_token
        self.headers = {}

        if access_token:
            self.headers = {"Authorization": f"Bearer {access_token}"}

    def _make_request(self, endpoint: str, data: Dict = None) -> Dict:
        """发送API请求的通用方法"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = requests.post(url, json=data or {}, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"status": "failed", "retcode": -1, "msg": f"Request error: {str(e)}"}


class MessageHandler(LLOneBotConfig):
    """消息处理类 - 负责各种消息的发送和接收"""

    def send_private_msg(self, user_id: int, message: Union[str, List], auto_escape: bool = False) -> Dict:
        """
        发送私聊消息
        :param user_id: 对方QQ号
        :param message: 消息内容，可以是字符串或消息段列表
        :param auto_escape: 是否自动转义CQ码
        """
        data = {
            "user_id": user_id,
            "message": message,
            "auto_escape": auto_escape
        }
        return self._make_request("/send_private_msg", data)

    def send_group_msg(self, group_id: int, message: Union[str, List], auto_escape: bool = False) -> Dict:
        """
        发送群聊消息
        :param group_id: 群号
        :param message: 消息内容
        """
        data = {
            "group_id": group_id,
            "message": message,
            "auto_escape": auto_escape
        }
        return self._make_request("/send_group_msg", data)

    def send_msg(self, message_type: str, target_id: int, message: Union[str, List], auto_escape: bool = False) -> Dict:
        """
        通用发送消息方法
        :param message_type: 消息类型 "private" 或 "group"
        :param target_id: 目标ID（QQ号或群号）
        """
        data = {
            "message_type": message_type,
            f"{message_type}_id": target_id,
            "message": message,
            "auto_escape": auto_escape
        }
        return self._make_request("/send_msg", data)

    def delete_msg(self, message_id: int) -> Dict:
        """撤回消息"""
        return self._make_request("/delete_msg", {"message_id": message_id})

    def get_msg(self, message_id: int) -> Dict:
        """获取消息详情"""
        return self._make_request("/get_msg", {"message_id": message_id})

    # CQ码辅助方法，用于发送图片和@某人
    @staticmethod
    def create_image_cq(file_path: str) -> str:
        """创建图片CQ码"""
        return f"[CQ:image,file={file_path}]"

    @staticmethod
    def create_at_cq(user_id: int) -> str:
        """创建@某人的CQ码"""
        return f"[CQ:at,qq={user_id}]"

    # 用于发送表情
    @staticmethod
    def create_emoji_cq(emoji_id: int) -> str:
        """创建表情CQ码"""
        return f"[CQ:face,id={emoji_id}]"


class GroupManager(LLOneBotConfig):
    """群组管理类 - 负责群组相关操作"""


    def set_group_ban(self, group_id: int, user_id: int, duration: int = 300) -> Dict:
        """
        设置群成员禁言
        :param duration: 禁言时长（秒），0表示解除禁言
        """
        data = {
            "group_id": group_id,
            "user_id": user_id,
            "duration": duration
        }
        return self._make_request("/set_group_ban", data)

    def set_group_kick(self, group_id: int, user_id: int, reject_add_request: bool = False) -> Dict:
        """踢出群成员
        :param reject_add_request: 是否拒绝此人后续加群请求
        """
        data = {
            "group_id": group_id,
            "user_id": user_id,
            "reject_add_request": reject_add_request
        }
        return self._make_request("/set_group_kick", data)

    def set_group_admin(self, group_id: int, user_id: int, enable: bool = True) -> Dict:
        """设置群管理员
            True: 设置为管理员
            False: 取消管理员权限

        """

        data = {
            "group_id": group_id,
            "user_id": user_id,
            "enable": enable
        }
        return self._make_request("/set_group_admin", data)

    def set_group_card(self, group_id: int, user_id: int, card: str = "") -> Dict:
        """设置群备注
        :param card: 群名片内容，为空则取消设置
        """
        data = {
            "group_id": group_id,
            "user_id": user_id,
            "card": card
        }
        return self._make_request("/set_group_card", data)

    def set_group_whole_ban(self, group_id: int, enable: bool = True) -> Dict:
        """全员禁言
            True: 全员禁言
            False: 解除全员禁言
        """
        data = {
            "group_id": group_id,
            "enable": enable
        }
        return self._make_request("/set_group_whole_ban", data)

    def process_group_request(self, flag: str, sub_type: str, approve: bool = True, reason: str = "") -> Dict:
        """处理加群请求/邀请
        :param flag: 请求标志
        :param sub_type: 请求类型 "add" 或 "invite"
        :param approve: 是否同意请求
        :param reason: 拒绝理由（仅在approve=False时有效）
        """
        data = {
            "flag": flag,
            "sub_type": sub_type,
            "approve": approve,
            "reason": reason
        }
        return self._make_request("/set_group_add_request", data)

    def get_group_list(self) -> Dict:
        """获取群列表"""
        return self._make_request("/get_group_list")

    def get_group_member_list(self, group_id: int) -> Dict:
        """获取群成员列表"""
        return self._make_request("/get_group_member_list", {"group_id": group_id})

    def get_group_member_info(self, group_id: int, user_id: int, no_cache: bool = False) -> Dict:
        """获取群成员信息
        :param group_id: 群ID
        :param user_id: 用户ID
        :param no_cache: 是否不使用缓存
        """
        data = {
            "group_id": group_id,
            "user_id": user_id,
            "no_cache": no_cache
        }
        return self._make_request("/get_group_member_info", data)


class FriendManager(LLOneBotConfig):
    """好友管理类 - 负责好友关系管理"""

    def send_like(self, user_id: int, times: int = 1) -> Dict:
        """发送好友点赞
        :param user_id: 用户ID
        :param times: 点赞次数（默认1次）
        """
        data = {
            "user_id": user_id,
            "times": times
        }
        return self._make_request("/send_like", data)

    def delete_friend(self, user_id: int, block: bool = False) -> Dict:
        """删除好友（可拉黑）"""
        data = {
            "user_id": user_id,
            "block": block
        }
        # 注意：此API可能需要LLOneBot的特殊支持
        return self._make_request("/delete_friend", data)

    def process_friend_request(self, flag: str, approve: bool = True, remark: str = "") -> Dict:
        """处理好友请求"""
        data = {
            "flag": flag,
            "approve": approve,
            "remark": remark
        }
        return self._make_request("/set_friend_add_request", data)

    def get_friend_list(self) -> Dict:
        """获取好友列表"""
        return self._make_request("/get_friend_list")

    def get_stranger_info(self, user_id: int, no_cache: bool = False) -> Dict:
        """获取陌生人信息"""
        data = {
            "user_id": user_id,
            "no_cache": no_cache
        }
        return self._make_request("/get_stranger_info", data)


class FileOperator(LLOneBotConfig):
    """文件操作类 - 负责文件上传下载管理"""

    def upload_file(self, file_type: str, file_path: str) -> Dict:
        """
        上传文件
        :param file_type: 文件类型 "friend" 或 "group"
        """
        # 实际实现可能需要处理文件上传的multipart/form-data
        data = {
            "type": file_type,
            "file": file_path
        }
        return self._make_request("/upload_file", data)

    def get_file(self, file_id: str) -> Dict:
        """获取文件信息"""
        return self._make_request("/get_file", {"file_id": file_id})

    def download_file(self, url: str, headers: List[str] = None, thread_count: int = 1) -> Dict:
        """下载文件到缓存目录"""
        data = {
            "url": url,
            "headers": headers or [],
            "thread_count": thread_count
        }
        return self._make_request("/download_file", data)

    def get_image(self, file_id: str) -> Dict:
        """获取图片信息"""
        return self._make_request("/get_image", {"file_id": file_id})

    def can_send_image(self) -> Dict:
        """检查是否可以发送图片"""
        return self._make_request("/can_send_image")

    def can_send_record(self) -> Dict:
        """检查是否可以发送语音"""
        return self._make_request("/can_send_record")


class NetworkCommunicator(LLOneBotConfig):
    """网络通信类 - 负责不同连接方式的集成"""

    def __init__(self, base_url: str = "http://127.0.0.1:3000", access_token: str = None):
        super().__init__(base_url, access_token)
        self.ws_connections = {}

    def test_http_connection(self) -> bool:
        """测试HTTP连接"""
        try:
            result = self.get_status()
            return result.get("status") == "ok"
        except:
            return False

    def get_websocket_url(self, type: str = "reverse") -> str:
        """
        获取WebSocket连接URL
        :param type: 连接类型 "reverse"（反向WS）或 "forward"（正向WS）
        """
        base_ws_url = self.base_url.replace("http", "ws")
        if type == "reverse":
            return f"{base_ws_url}/ws"
        else:
            return f"{base_ws_url}/api"

    def setup_webhook(self, webhook_url: str, secret: str = "") -> Dict:
        """设置Webhook（需要LLOneBot支持）"""
        data = {
            "webhook_url": webhook_url,
            "secret": secret
        }
        return self._make_request("/set_webhook", data)



class read_message(LLOneBotConfig):
    def read_group_messages(self, group_id, line_count=10):
        """
        读取QQ群消息[1,5](@ref)
        :param group_id: 目标QQ群号
        :param line_count: 要读取的消息条数（默认10条）
        :return: 格式化后的消息列表
        """
        payload = {
            "group_id": int(group_id),
            "count": line_count
        }

        try:
            response = requests.post(
                f"{self.base_url}/get_group_msg_history",
                json=payload,
                headers=self.headers
            )

            if response.status_code == 200:
                result = response.json()
                if result.get('status') == 'ok':
                    messages = result.get('data', [])
                    # 统一消息格式处理
                    return self._format_messages(messages, line_count)
                else:
                    print(f"API返回错误: {result.get('message')}")
                    return []
            else:
                print(f"HTTP请求失败，状态码: {response.status_code}")
                return []

        except Exception as e:
            print(f"读取消息时出现错误: {e}")
            return []

    def _format_messages(self, messages, line_count):
        """
        内部方法：格式化消息列表[3](@ref)
        :param messages: 原始消息列表
        :param line_count: 需要格式化的消息数量
        :return: 格式化后的消息列表
        """
        formatted_messages = []

        # 处理不同的消息数据结构
        if isinstance(messages, dict) and 'messages' in messages:
            messages = messages['messages']

        for msg in messages[:line_count]:
            sender_info = msg.get('sender', {})
            speaker = sender_info.get('card') or sender_info.get('nickname', '未知用户')
            content = msg.get('message', msg.get('content', ''))

            formatted_messages.append({
                "人物": speaker,
                "说话内容": content,
                "时间": msg.get('time', ''),
                "消息ID": msg.get('message_id', '')
            })

        return formatted_messages