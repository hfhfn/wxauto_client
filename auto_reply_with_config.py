"""
微信自动回复 - 支持配置文件版本
基于 wxauto 项目实现的智能自动回复功能
"""
import sys
import time
import yaml
from pathlib import Path

# 添加当前目录到 Python 路径，以便导入本地的 wxauto 模块
sys.path.insert(0, str(Path(__file__).parent))

from wxauto import WeChat


class AutoReplyWithConfig:
    """微信自动回复类（支持配置文件）"""

    def __init__(self, config_file='config.yaml'):
        """初始化微信客户端

        Args:
            config_file: 配置文件路径
        """
        print("正在初始化微信客户端...")

        # 加载配置文件
        self.config = self.load_config(config_file)

        # 初始化微信
        debug = self.config.get('settings', {}).get('debug', False)
        self.wx = WeChat(debug=debug)
        print(f"已连接到微信账号: {self.wx.nickname}")

        # 从配置文件加载回复规则
        self.reply_rules = self.config.get('reply_rules', {
            'exact': {},
            'keyword': {}
        })

        # 从配置文件加载白名单和黑名单
        self.whitelist = self.config.get('whitelist', [])
        self.blacklist = self.config.get('blacklist', [
            '文件传输助手',
            '微信团队',
        ])

        # 已回复的消息ID集合，避免重复回复
        self.replied_messages = set()

        print(f"\n已加载 {len(self.reply_rules.get('exact', {}))} 条完全匹配规则")
        print(f"已加载 {len(self.reply_rules.get('keyword', {}))} 条关键词匹配规则")

    def load_config(self, config_file):
        """加载配置文件

        Args:
            config_file: 配置文件路径

        Returns:
            dict: 配置字典
        """
        config_path = Path(config_file)

        if not config_path.exists():
            print(f"配置文件 {config_file} 不存在，使用默认配置")
            return {
                'reply_rules': {'exact': {}, 'keyword': {}},
                'listen_chats': [],
                'whitelist': [],
                'blacklist': ['文件传输助手', '微信团队'],
                'settings': {'debug': False, 'check_interval': 1.0}
            }

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f) or {}
                print(f"成功加载配置文件: {config_file}")
                return config
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return {
                'reply_rules': {'exact': {}, 'keyword': {}},
                'listen_chats': [],
                'whitelist': [],
                'blacklist': ['文件传输助手', '微信团队'],
                'settings': {'debug': False, 'check_interval': 1.0}
            }

    def should_reply(self, msg, chat):
        """判断是否应该回复该消息

        Args:
            msg: 消息对象
            chat: 聊天对象

        Returns:
            bool: 是否应该回复
        """
        # 过滤自己发送的消息
        if msg.attr == 'self':
            return False

        # 过滤已回复的消息
        if msg.id in self.replied_messages:
            return False

        # 检查黑名单
        if chat.who in self.blacklist:
            return False

        # 如果设置了白名单，只对白名单内的人回复
        if self.whitelist and chat.who not in self.whitelist:
            return False

        # 只回复文本消息
        if msg.type != 'text':
            return False

        return True

    def get_reply_content(self, message_text):
        """根据消息内容获取回复

        Args:
            message_text: 接收到的消息文本

        Returns:
            str: 回复内容，如果没有匹配的规则则返回None
        """
        # 完全匹配检查
        exact_rules = self.reply_rules.get('exact', {})
        if message_text in exact_rules:
            return exact_rules[message_text]

        # 关键词匹配检查
        keyword_rules = self.reply_rules.get('keyword', {})
        for keyword, reply in keyword_rules.items():
            if keyword in message_text:
                return reply

        return None

    def handle_message(self, msg, chat):
        """处理接收到的消息

        Args:
            msg: 消息对象
            chat: 聊天对象
        """
        try:
            print(f"\n收到消息 [{chat.who}]: {msg.content}")

            # 判断是否应该回复
            if not self.should_reply(msg, chat):
                print(f"  -> 跳过回复")
                return

            # 获取回复内容
            reply_content = self.get_reply_content(msg.content)

            if reply_content:
                # 发送回复
                chat.SendMsg(reply_content)
                print(f"  -> 已回复: {reply_content}")

                # 记录已回复的消息ID
                self.replied_messages.add(msg.id)
            else:
                print(f"  -> 无匹配的回复规则")

        except Exception as e:
            print(f"处理消息时出错: {e}")

    def add_listen_chat(self, nickname):
        """添加需要监听的聊天

        Args:
            nickname: 聊天对象的昵称
        """
        print(f"开始监听: {nickname}")
        result = self.wx.AddListenChat(nickname, self.handle_message)
        if hasattr(result, 'success') and not result.success:
            print(f"监听失败: {result.message}")
        else:
            print(f"监听成功: {nickname}")

    def start(self):
        """启动自动回复"""
        print("\n" + "="*50)
        print("微信自动回复已启动")
        print("="*50)

        # 从配置文件加载需要监听的聊天
        listen_chats = self.config.get('listen_chats', [])

        if listen_chats:
            print(f"\n从配置文件加载监听列表，共 {len(listen_chats)} 个聊天对象")
            for chat_name in listen_chats:
                self.add_listen_chat(chat_name)
        else:
            print("\n配置文件中未指定监听对象")
            print("请在 config.yaml 的 listen_chats 中添加需要监听的联系人")

        print("\n按 Ctrl+C 停止自动回复")
        print("-"*50)

        # 保持运行
        try:
            self.wx.KeepRunning()
        except KeyboardInterrupt:
            print("\n正在停止自动回复...")
            self.wx.StopListening()
            print("自动回复已停止")


def main():
    """主函数"""
    # 创建自动回复实例
    auto_reply = AutoReplyWithConfig('config.yaml')

    # 启动自动回复
    auto_reply.start()


if __name__ == '__main__':
    main()
