"""
Index command for keyword indexing
"""
from storage.json_store import JSONStore
from display.formatter import Formatter


class IndexCommand:
    """关键词索引命令"""

    def __init__(self, store: JSONStore):
        self.store = store

    def execute(self, args: list):
        """
        执行索引命令

        Args:
            args: 命令参数
        """
        if not args:
            print("用法: index <add|show|list> [参数]")
            return

        subcommand = args[0]

        if subcommand == "add":
            self._add_index(args[1:])
        elif subcommand == "show":
            self._show_index(args[1:])
        elif subcommand == "list":
            self._list_indexes()
        else:
            print(f"未知子命令: {subcommand}")

    def _add_index(self, args: list):
        """添加关键词索引"""
        if len(args) < 2:
            print("用法: index add <关键词> <ID1> [ID2] [ID3]")
            print("注意: 每个关键词最多3个入口")
            return

        keyword = args[0]
        entry_ids = args[1:4]  # 最多3个

        if len(entry_ids) > 3:
            print("警告: 每个关键词最多3个入口，只使用前3个")
            entry_ids = entry_ids[:3]

        # 验证卡片是否存在
        for entry_id in entry_ids:
            if not self.store.card_exists(entry_id):
                print(f"错误: 卡片 {entry_id} 不存在")
                return

        # 添加索引
        self.store.add_keyword_index(keyword, entry_ids)

        print(f"✓ 关键词索引 '{keyword}' 添加成功")
        print(f"  入口: {', '.join(entry_ids)}")

    def _show_index(self, args: list):
        """显示关键词索引"""
        if not args:
            print("用法: index show <关键词>")
            return

        keyword = args[0]
        entry_ids = self.store.get_keyword_index(keyword)

        if not entry_ids:
            print(f"关键词 '{keyword}' 没有索引")
            return

        output = Formatter.format_keyword_index(keyword, entry_ids)
        print(output)

    def _list_indexes(self):
        """列出所有关键词"""
        keywords = self.store.get_all_keywords()

        if not keywords:
            print("没有关键词索引")
            return

        keywords.sort()

        print("关键词索引:")
        for keyword in keywords:
            entry_ids = self.store.get_keyword_index(keyword)
            entries_str = ", ".join(entry_ids)
            print(f"  {keyword}: {entries_str}")
