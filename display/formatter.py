"""
Formatter for displaying cards and bibliography
"""
from models.card import Card
from models.bibliography import Bibliography
from storage.parser import ReferenceParser
from typing import List, Optional


class Formatter:
    """格式化输出"""

    SEPARATOR = "━" * 50

    @staticmethod
    def format_card(card: Card, show_meta: bool = False, backlinks: Optional[List[str]] = None) -> str:
        """
        格式化卡片显示

        Args:
            card: 卡片对象
            show_meta: 是否显示元数据（时间）
            backlinks: 反向链接列表

        Returns:
            格式化后的字符串
        """
        lines = []
        lines.append(Formatter.SEPARATOR)
        lines.append(f"卡片 {card.id}")
        lines.append(Formatter.SEPARATOR)

        # 渲染内容中的链接
        content = ReferenceParser.render_links(card.content)
        lines.append(content)
        lines.append("")

        lines.append(Formatter.SEPARATOR)

        # 层级关系
        lines.append("层级关系:")
        if card.parent:
            lines.append(f"  ↑ 父: {card.parent}")
        if card.next:
            lines.append(f"  → 延续: {card.next}")
        lines.append("")

        # 分支
        if card.children:
            children_str = ", ".join(card.children)
            lines.append(f"分支: {children_str}")
            lines.append("")

        # 引用
        if card.parsed.get("links"):
            links_str = ", ".join(card.parsed["links"])
            lines.append(f"引用: {links_str}")

        # 参考文献
        if card.parsed.get("refs"):
            refs_list = []
            for ref in card.parsed["refs"]:
                if ref.get("pages"):
                    refs_list.append(f"{ref['id']}:{ref['pages']}")
                else:
                    refs_list.append(ref['id'])
            refs_str = ", ".join(refs_list)
            lines.append(f"参考文献: {refs_str}")

        # 反向链接
        if backlinks:
            backlinks_str = ", ".join(backlinks)
            lines.append(f"\n反向链接: {backlinks_str}")

        lines.append(Formatter.SEPARATOR)

        # 元数据
        if show_meta:
            lines.append("")
            lines.append("元数据:")
            lines.append(f"  创建时间: {card.created}")
            lines.append(f"  修改时间: {card.modified}")
            lines.append(Formatter.SEPARATOR)

        return "\n".join(lines)

    @staticmethod
    def format_bibliography(bib: Bibliography, backlinks: Optional[List[str]] = None) -> str:
        """
        格式化文献显示

        Args:
            bib: 文献对象
            backlinks: 反向链接列表

        Returns:
            格式化后的字符串
        """
        lines = []
        lines.append(Formatter.SEPARATOR)
        lines.append(f"文献 {bib.id}")
        lines.append(Formatter.SEPARATOR)
        lines.append(f"作者: {bib.author}")
        lines.append(f"标题: {bib.title}")
        lines.append(f"年份: {bib.year}")
        lines.append("")

        if bib.content:
            lines.append("阅读笔记:")
            content = ReferenceParser.render_links(bib.content)
            lines.append(content)
            lines.append("")

        if backlinks:
            lines.append("被引用:")
            for link in backlinks:
                lines.append(f"  ← {link}")

        lines.append(Formatter.SEPARATOR)
        return "\n".join(lines)

    @staticmethod
    def format_card_list(cards: List[Card]) -> str:
        """
        格式化卡片列表

        Args:
            cards: 卡片列表

        Returns:
            格式化后的字符串
        """
        if not cards:
            return "没有找到卡片"

        lines = []
        lines.append(f"{'ID':<15} {'内容预览':<40} {'分支':<5} {'引用':<5} {'反向':<5}")
        lines.append("-" * 75)

        for card in cards:
            # 内容预览（前40字）
            preview = card.content.replace("\n", " ")[:40]
            if len(card.content) > 40:
                preview += "..."

            # 统计
            num_children = len(card.children)
            num_links = len(card.parsed.get("links", [])) + len(card.parsed.get("refs", []))

            lines.append(f"{card.id:<15} {preview:<40} {num_children:<5} {num_links:<5} {'?':<5}")

        return "\n".join(lines)

    @staticmethod
    def format_tree_node(card: Card, prefix: str = "", is_last: bool = True) -> str:
        """
        格式化树形节点

        Args:
            card: 卡片对象
            prefix: 前缀
            is_last: 是否是最后一个节点

        Returns:
            格式化后的字符串
        """
        # 内容预览
        preview = card.content.replace("\n", " ")[:30]
        if len(card.content) > 30:
            preview += "..."

        # 节点符号
        connector = "└─ " if is_last else "├─ "
        line = f"{prefix}{connector}{card.id} [{preview}]"

        return line

    @staticmethod
    def format_keyword_index(keyword: str, entry_ids: List[str]) -> str:
        """
        格式化关键词索引

        Args:
            keyword: 关键词
            entry_ids: 入口卡片ID列表

        Returns:
            格式化后的字符串
        """
        lines = []
        lines.append(f"关键词: {keyword}")
        lines.append("入口卡片:")
        for entry_id in entry_ids:
            lines.append(f"  • {entry_id}")
        return "\n".join(lines)
