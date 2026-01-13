import requests
import os
import re

# 日历数据过滤
# https://github.com/zqzess/holiday-and-chinese-almanac-calendar?tab=readme-ov-file

# 配置
ICS_URL = "https://raw.githubusercontent.com/zqzess/holiday-and-chinese-almanac-calendar/refs/heads/main/holidays_calendar_year.ics"
GIST_ID = os.getenv("GIST_ID")
GIST_TOKEN = os.getenv("GIST_TOKEN")

def main():
    print("正在获取数据...")
    resp = requests.get(ICS_URL)
    if resp.status_code != 200:
        return

    lines = resp.text.splitlines()

    filtered_content = []
    temp_event = []
    is_in_event = False

    # 遍历所有行
    for line in lines:
        if line.startswith("BEGIN:VEVENT"):
            is_in_event = True
            temp_event = [line]
        elif line.startswith("END:VEVENT"):
            temp_event.append(line)
            # --- 核心判断逻辑开始 ---
            # 在当前事件块中寻找 SUMMARY 行
            summary_line = next((l for l in temp_event if l.startswith("SUMMARY:")), "")

            # 使用正则检查：如果 SUMMARY 括号后没有内容，则跳过（删除）
            # 模式含义：SUMMARY:【内容】后面跟着 0 或多个空格直到行尾
            if re.search(r"SUMMARY:【[^】]+】\s*$", summary_line):
                print(f"删除条目: {summary_line.strip()}")
            else:
                filtered_content.extend(temp_event)
            # --- 核心判断逻辑结束 ---
            is_in_event = False
        elif is_in_event:
            temp_event.append(line)
        else:
            # 非事件内容（如 Header, VTIMEZONE 等）直接保留
            filtered_content.append(line)

    final_ics = "\n".join(filtered_content)

    # 上传到 Gist
    update_gist(final_ics)


def update_gist(content):
    headers = {"Authorization": f"token {GIST_TOKEN}"}
    payload = {"files": {"calendar.ics": {"content": content}}}
    r = requests.patch(f"https://api.github.com/gists/{GIST_ID}", headers=headers, json=payload)
    if r.status_code == 200:
        print("Gist 更新成功！")
    else:
        print(f"错误: {r.text}")


if __name__ == "__main__":
    main()
