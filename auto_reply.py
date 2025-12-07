"""
微信自动回复示例
基于 wxauto 项目实现的智能自动回复功能
"""
import sys
import time
from pathlib import Path

# 添加当前目录到 Python 路径，以便导入本地的 wxauto 模块
sys.path.insert(0, str(Path(__file__).parent))

from wxauto import WeChat

class AutoReply:
    """微信自动回复类"""

    def __init__(self):
        """初始化微信客户端"""
        print("正在初始化微信客户端...")
        self.wx = WeChat()
        print(f"已连接到微信账号: {self.wx.nickname}")

        # 自动回复规则字典
        self.reply_rules = {
            # 完全匹配规则
            'exact': {
                '你好': '你好！很高兴收到你的消息😊',
                'hello': 'Hello! How can I help you?',
                '在吗': '在的，有什么可以帮您的吗？',
                '在不在': '在的，请问有什么事吗？',
            },
            # 关键词匹配规则
            'keyword': {
                '价格': '关于价格的问题，请稍后我会详细回复您。',
                '产品': '关于产品的详细信息，我稍后发给您。',
                '咨询': '感谢您的咨询，我会尽快为您解答！',
                '帮助': '我很乐意帮助您，请告诉我具体需要什么帮助。',
                '谢谢': '不客气，很高兴能帮到您！',
                '感谢': '不客气，很高兴能帮到您！',
            }
        }

        # 自动回复白名单（只对这些联系人自动回复，留空则对所有人回复）
        self.whitelist = []

        # 自动回复黑名单（不对这些联系人自动回复）
        self.blacklist = [
            '文件传输助手',
            '微信团队',
        ]

        # 已回复的消息ID集合，避免重复回复
        self.replied_messages = set()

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
        if message_text in self.reply_rules['exact']:
            return self.reply_rules['exact'][message_text]

        # 关键词匹配检查
        for keyword, reply in self.reply_rules['keyword'].items():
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

    def start(self, chat_list=None):
        """启动自动回复

        Args:
            chat_list: 需要监听的聊天列表，如果为None则不添加监听
        """
        print("\n" + "="*50)
        print("微信自动回复已启动")
        print("="*50)

        # 添加监听的聊天
        if chat_list:
            for chat_name in chat_list:
                self.add_listen_chat(chat_name)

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
    auto_reply = AutoReply()

    # 方法1: 监听特定的聊天窗口（推荐用于特定联系人）
    # 取消下面的注释并填入你想监听的联系人或群聊名称
    # chat_list = ['张三', '工作群', '客户A']
    # auto_reply.start(chat_list)

    # 方法2: 不指定监听对象，手动添加（更灵活的方式）
    # 你可以根据需要添加或移除监听
    print("\n请选择使用方式:")
    print("1. 监听特定联系人（需要修改代码中的 chat_list）")
    print("2. 手动模式（手动添加监听对象）")

    choice = input("\n请输入选择 (1/2): ").strip()

    if choice == '1':
        # 在这里填入你想监听的联系人
        chat_list = []  # 例如: ['张三', '李四', '工作群']

        if not chat_list:
            print("请先在代码中配置 chat_list!")
            return

        auto_reply.start(chat_list)

    elif choice == '2':
        print("\n手动模式说明:")
        print("- 你可以在运行过程中手动添加需要监听的聊天")
        print("- 修改 reply_rules 可以自定义回复规则")
        print("\n使用示例:")
        print("  auto_reply.add_listen_chat('张三')")
        print("  auto_reply.add_listen_chat('工作群')")
        print("\n启动后请在代码中手动调用 add_listen_chat() 方法")
        auto_reply.start()

    else:
        print("无效的选择!")


if __name__ == '__main__':
    main()
