# iOS 日历订阅

| 订阅 | 来源 | 自动更新（北京时间） |
| --- | --- | --- |
| [黄历宜忌](https://d06f6e67.github.io/calendar/almanac.ics) | [openApiData](https://github.com/zqzess/openApiData/tree/main/calendar_new) 年度 JSON | 每年 6 月 1 日 00:00 |
| [节假日、节气和纪念日](https://d06f6e67.github.io/calendar/calendar.ics) | [YangH9/ChinaCalendar](https://github.com/YangH9/ChinaCalendar) 普通完整版 | 每月 1 日 00:00 |

黄历按生成当年和次年两个完整自然年发布，每天一条「黄历」。备注分为「✅宜：」和「❌️忌：」两行，保留源数据中的英文句点。每年 1 到 5 月仍使用上一年 6 月生成的文件。

综合日历保留上游提供的日期范围。冬一九至冬九九只在各自第一天显示，三伏按日展开。同日标题用「 · 」连接，依次排列放假、补班及法定节日，二十四节气，其他事项。备注同序合并，补班保留原时段和提醒。

## 发布

在仓库 Settings → Pages → Build and deployment 中选择 **GitHub Actions**。仓库需允许工作流使用内置 GITHUB_TOKEN 写入 main。测试通过后，工作流将有变化的 ICS 文件提交到 main，再将两份日历部署到 Pages。内容未变时跳过提交，仍可重新部署。

推送工作流文件的变更到 main 会触发一次更新。仓库中任一日历缺失或为空时，自动生成两份日历。仅提交 ICS 文件不会重复触发工作流。

每年 6 月 1 日同时生成两份日历，其他月份仅生成综合日历。修改工作流也会更新综合日历。可在 Actions → Update calendars → Run workflow 选择 main 和 all、almanac 或 calendar 手动运行。单独更新时沿用 main 中的另一份文件。

## 本地运行

使用 Python 3.12，在仓库根目录执行以下命令。

```sh
python -m pip install -r requirements.txt
python my_calendar.py
python -m unittest
```

单独更新时执行 `python my_calendar.py almanac` 或 `python my_calendar.py calendar`。
