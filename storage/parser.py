"""
Reference parser for extracting links from card content
"""
import re
from typing import List, Dict, Tuple


class ReferenceParser:
    """解析卡片内容中的引用"""

    # 匹配 [[card_id]]
    CARD_LINK_PATTERN = re.compile(r'\[\[([^\]]+)\]\]')

    # 匹配 [@ref_id] 或 [@ref_id:p123] 或 [@ref_id:p123-456]
    BIB_REF_PATTERN = re.compile(r'\[@([^:\]]+)(?::([^\]]+))?\]')

    @staticmethod
    def parse_card_links(content: str) -> List[str]:
        """
        解析卡片链接 [[card_id]]

        Args:
            content: 卡片内容

        Returns:
            卡片ID列表
        """
        matches = ReferenceParser.CARD_LINK_PATTERN.findall(content)
        return list(set(matches))  # 去重

    @staticmethod
    def parse_bib_refs(content: str) -> List[Dict[str, str]]:
        """
        解析文献引用 [@ref_id:p123]

        Args:
            content: 卡片内容

        Returns:
            文献引用列表，格式: [{"id": "Miller1956", "pages": "p81"}, ...]
        """
        matches = ReferenceParser.BIB_REF_PATTERN.findall(content)
        refs = []
        seen = set()

        for ref_id, pages in matches:
            ref_id = ref_id.strip()
            pages = pages.strip() if pages else ""

            # 去重（同一个文献ID只记录一次）
            if ref_id not in seen:
                refs.append({
                    "id": ref_id,
                    "pages": pages
                })
                seen.add(ref_id)

        return refs

    @staticmethod
    def parse_all(content: str) -> Dict:
        """
        解析所有引用

        Args:
            content: 卡片内容

        Returns:
            {"links": [...], "refs": [...]}
        """
        return {
            "links": ReferenceParser.parse_card_links(content),
            "refs": ReferenceParser.parse_bib_refs(content)
        }

    @staticmethod
    def render_links(content: str) -> str:
        """
        渲染链接为可读格式（用于显示）
        将 [[1/1a]] 渲染为 [1/1a]
        将 [@Miller1956:p81] 渲染为 [Miller1956:p81]

        Args:
            content: 原始内容

        Returns:
            渲染后的内容
        """
        # 渲染卡片链接
        content = ReferenceParser.CARD_LINK_PATTERN.sub(r'[\1]', content)

        # 渲染文献引用
        def render_bib(match):
            ref_id = match.group(1)
            pages = match.group(2)
            if pages:
                return f'[{ref_id}:{pages}]'
            return f'[{ref_id}]'

        content = ReferenceParser.BIB_REF_PATTERN.sub(render_bib, content)

        return content
