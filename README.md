# iOS 日历订阅

| 订阅 | 来源 | 自动更新（北京时间） |
| --- | --- | --- |
| [黄历宜忌](https://d06f6e67.github.io/calendar/almanac.ics) | [openApiData](https://github.com/zqzess/openApiData/tree/main/calendar_new) 年度 JSON | 每年 6 月 1 日 00:00 |
| [节假日、节气和纪念日](https://d06f6e67.github.io/calendar/calendar.ics) | [YangH9/ChinaCalendar](https://github.com/YangH9/ChinaCalendar) 普通完整版 | 每月 1 日 00:00 |

黄历按生成当年和次年两个完整自然年发布，每天一条「黄历」。备注分为「✅宜：」和「❌️忌：」两行，保留源数据中的英文句点。每年 1 到 5 月仍使用上一年 6 月生成的文件。

综合日历保留上游提供的日期范围。冬一九至冬九九只在各自第一天显示，三伏按日展开。同日标题用「 · 」连接，依次排列放假、补班及法定节日，二十四节气，其他事项。备注同序合并，补班保留原时段和提醒。

## 发布

在仓库 Settings → Pages → Build and deployment 中选择 **GitHub Actions**。工作流只向 Pages 发布两个 ICS 文件，不写回 main。

首次发布请在 Actions → Update calendars → Run workflow 中选择 main 和默认的 **all**，生成并发布两份日历。推送代码不会触发部署。

每年 6 月 1 日同时生成两份日历，其他月份仅生成综合日历。手动选择 almanac 或 calendar 也可单独更新。单独更新时会从 Pages 下载另一份已发布的文件，一起验证后再部署。若旧文件缺失，请运行 all。

## 本地运行

使用 Python 3.12，在仓库根目录执行以下命令。

```sh
python -m pip install -r requirements.txt
python my_calendar.py
python -m unittest
```

单独更新时执行 `python my_calendar.py almanac` 或 `python my_calendar.py calendar`。
