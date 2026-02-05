"""
Bibliography commands
"""
from models.bibliography import Bibliography
from storage.json_store import JSONStore
from display.formatter import Formatter


class BibCommand:
    """文献命令"""

    def __init__(self, store: JSONStore):
        self.store = store

    def execute(self, args: list):
        """
        执行文献命令

        Args:
            args: 命令参数
        """
        if not args:
            print("用法: bib <add|show|list|cards|edit> [参数]")
            return

        subcommand = args[0]

        if subcommand == "add":
            self._add_bibliography(args[1:])
        elif subcommand == "show":
            self._show_bibliography(args[1:])
        elif subcommand == "list":
            self._list_bibliographies()
        elif subcommand == "cards":
            self._show_cards_using_bib(args[1:])
        elif subcommand == "edit":
            self._edit_bibliography(args[1:])
        else:
            print(f"未知子命令: {subcommand}")

    def _add_bibliography(self, args: list):
        """添加文献"""
        if not args:
            print("用法: bib add <文献ID>")
            return

        bib_id = args[0]

        # 检查是否已存在
        if self.store.bib_exists(bib_id):
            print(f"文献 {bib_id} 已存在")
            return

        print(f"添加文献: {bib_id}")
        print()

        # 输入信息
        author = input("作者: ").strip()
        title = input("标题: ").strip()
        year_str = input("年份: ").strip()

        try:
            year = int(year_str)
        except ValueError:
            print("年份必须是数字")
            return

        print("笔记内容（输入空行结束）:")
        content_lines = []
        while True:
            try:
                line = input()
                if line == "":
                    break
                content_lines.append(line)
            except EOFError:
                break

        content = "\n".join(content_lines)

        # 创建文献
        bib = Bibliography(
            bib_id=bib_id,
            author=author,
            title=title,
            year=year,
            content=content
        )

        # 保存
        self.store.save_bibliography(bib)

        print()
        print(f"✓ 文献 {bib_id} 添加成功")

    def _show_bibliography(self, args: list):
        """显示文献"""
        if not args:
            print("用法: bib show <文献ID>")
            return

        bib_id = args[0]
        bib = self.store.get_bibliography(bib_id)

        if not bib:
            print(f"文献 {bib_id} 不存在")
            return

        # 获取反向链接
        backlinks = self.store.get_backlinks(bib_id)

        # 格式化显示
        output = Formatter.format_bibliography(bib, backlinks=backlinks)
        print(output)

    def _list_bibliographies(self):
        """列出所有文献"""
        bibs = self.store.get_all_bibliographies()

        if not bibs:
            print("没有文献")
            return

        # 按ID排序
        bibs.sort(key=lambda b: b.id)

        print(f"{'ID':<20} {'作者':<30} {'标题':<40} {'年份':<6}")
        print("-" * 100)

        for bib in bibs:
            author = bib.author[:28] + ".." if len(bib.author) > 30 else bib.author
            title = bib.title[:38] + ".." if len(bib.title) > 40 else bib.title
            print(f"{bib.id:<20} {author:<30} {title:<40} {bib.year:<6}")

    def _show_cards_using_bib(self, args: list):
        """显示引用该文献的卡片"""
        if not args:
            print("用法: bib cards <文献ID>")
            return

        bib_id = args[0]

        if not self.store.bib_exists(bib_id):
            print(f"文献 {bib_id} 不存在")
            return

        backlinks = self.store.get_backlinks(bib_id)

        if not backlinks:
            print(f"没有卡片引用文献 {bib_id}")
            return

        print(f"引用文献 {bib_id} 的卡片:")
        for card_id in backlinks:
            print(f"  • {card_id}")

    def _edit_bibliography(self, args: list):
        """编辑文献"""
        if not args:
            print("用法: bib edit <文献ID>")
            return

        bib_id = args[0]
        bib = self.store.get_bibliography(bib_id)

        if not bib:
            print(f"文献 {bib_id} 不存在")
            return

        print(f"编辑文献: {bib_id}")
        print(f"当前作者: {bib.author}")
        print(f"当前标题: {bib.title}")
        print(f"当前年份: {bib.year}")
        print()

        # 输入新信息（留空保持原值）
        author = input(f"作者 [{bib.author}]: ").strip() or bib.author
        title = input(f"标题 [{bib.title}]: ").strip() or bib.title
        year_str = input(f"年份 [{bib.year}]: ").strip()

        if year_str:
            try:
                year = int(year_str)
            except ValueError:
                print("年份必须是数字")
                return
        else:
            year = bib.year

        print("笔记内容（输入空行结束，留空保持原内容）:")
        content_lines = []
        while True:
            try:
                line = input()
                if line == "":
                    break
                content_lines.append(line)
            except EOFError:
                break

        content = "\n".join(content_lines) if content_lines else bib.content

        # 更新文献
        bib.author = author
        bib.title = title
        bib.year = year
        bib.update_content(content)

        # 保存
        self.store.save_bibliography(bib)

        print()
        print(f"✓ 文献 {bib_id} 更新成功")
