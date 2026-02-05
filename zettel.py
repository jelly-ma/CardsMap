#!/usr/bin/env python3
"""
CardsMap - 卢曼卡片盒管理工具
主程序入口
"""
import sys
from storage.json_store import JSONStore
from commands.create import CreateCommand
from commands.show import ShowCommand
from commands.bib import BibCommand
from commands.search import SearchCommand
from commands.index import IndexCommand
from display.tree import TreeDisplay
from display.formatter import Formatter


def print_help():
    """打印帮助信息"""
    help_text = """
CardsMap - 卢曼卡片盒管理工具

用法: python zettel.py <命令> [参数]

命令:
  create              创建新主题卡片
  create -b <ID>      创建普通分支卡片
  create -b <ID> -s   创建结构化分支卡片
  create -a <ID>      创建延续卡片

  show <ID>           显示卡片详情
  show <ID> --meta    显示卡片详情（含时间）

  edit <ID>           编辑卡片
  delete <ID>         删除卡片

  tree [ID]           显示树形结构
  list                列出所有卡片
  list --sort time    按时间排序列出

  search <关键词>     搜索卡片内容

  bib add <ID>        添加文献
  bib show <ID>       显示文献
  bib list            列出所有文献
  bib cards <ID>      显示引用该文献的卡片
  bib edit <ID>       编辑文献

  index add <关键词> <ID1> [ID2] [ID3]  添加关键词索引（1-3个入口）
  index show <关键词>                    显示关键词索引
  index list                             列出所有关键词

  backlinks <ID>      显示反向链接

  help                显示此帮助信息

引用语法:
  [[卡片ID]]          引用其他卡片
  [@文献ID]           引用文献
  [@文献ID:p123]      引用文献特定页码
"""
    print(help_text)


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print_help()
        return

    command = sys.argv[1]
    args = sys.argv[2:]

    # 初始化存储
    store = JSONStore()

    # 执行命令
    if command == "help":
        print_help()

    elif command == "create":
        cmd = CreateCommand(store)
        cmd.execute(args)

    elif command == "show":
        cmd = ShowCommand(store)
        cmd.execute(args)

    elif command == "edit":
        edit_card(store, args)

    elif command == "delete":
        delete_card(store, args)

    elif command == "tree":
        tree = TreeDisplay(store)
        root_id = args[0] if args else None
        output = tree.display_tree(root_id)
        print(output)

    elif command == "list":
        list_cards(store, args)

    elif command == "search":
        cmd = SearchCommand(store)
        cmd.execute(args)

    elif command == "bib":
        cmd = BibCommand(store)
        cmd.execute(args)

    elif command == "index":
        cmd = IndexCommand(store)
        cmd.execute(args)

    elif command == "backlinks":
        show_backlinks(store, args)

    else:
        print(f"未知命令: {command}")
        print("使用 'python zettel.py help' 查看帮助")


def edit_card(store: JSONStore, args: list):
    """编辑卡片"""
    if not args:
        print("用法: edit <卡片ID>")
        return

    card_id = args[0]
    card = store.get_card(card_id)

    if not card:
        print(f"卡片 {card_id} 不存在")
        return

    print(f"编辑卡片: {card_id}")
    print("当前内容:")
    print(card.content)
    print()
    print("请输入新内容（输入空行结束）:")

    content_lines = []
    while True:
        try:
            line = input()
            if line == "":
                break
            content_lines.append(line)
        except EOFError:
            break

    new_content = "\n".join(content_lines)

    if not new_content.strip():
        print("内容不能为空")
        return

    # 更新内容
    card.update_content(new_content)
    store.save_card(card)

    print()
    print(f"✓ 卡片 {card_id} 更新成功")


def delete_card(store: JSONStore, args: list):
    """删除卡片"""
    if not args:
        print("用法: delete <卡片ID>")
        return

    card_id = args[0]

    if not store.card_exists(card_id):
        print(f"卡片 {card_id} 不存在")
        return

    # 确认删除
    confirm = input(f"确认删除卡片 {card_id}? (y/n): ")
    if confirm.lower() != 'y':
        print("取消删除")
        return

    # 删除卡片
    store.delete_card(card_id)

    print(f"✓ 卡片 {card_id} 已删除")


def list_cards(store: JSONStore, args: list):
    """列出所有卡片"""
    cards = store.get_all_cards()

    if not cards:
        print("没有卡片")
        return

    # 排序
    if "--sort" in args and "time" in args:
        cards.sort(key=lambda c: c.created)
    else:
        cards.sort(key=lambda c: c.id)

    # 格式化显示
    output = Formatter.format_card_list(cards)
    print(output)


def show_backlinks(store: JSONStore, args: list):
    """显示反向链接"""
    if not args:
        print("用法: backlinks <卡片ID>")
        return

    target_id = args[0]
    backlinks = store.get_backlinks(target_id)

    if not backlinks:
        print(f"没有卡片引用 {target_id}")
        return

    print(f"引用 {target_id} 的卡片:")
    for link in backlinks:
        print(f"  ← {link}")


if __name__ == "__main__":
    main()
