# iOS 日历订阅

| 订阅 | 来源 | 自动更新（北京时间） |
| --- | --- | --- |
| [节假日、节气和纪念日](https://d06f6e67.github.io/calendar/calendar.ics) | [YangH9/ChinaCalendar](https://github.com/YangH9/ChinaCalendar) 普通完整版 | 每月 1 日 00:00 |
| [黄历宜忌](https://d06f6e67.github.io/calendar/almanac.ics) | [openApiData](https://github.com/zqzess/openApiData/tree/main/calendar_new) 年度 JSON | 每年 6 月 1 日 00:00 |
| [iTab节气、传统节日与放假调休](https://d06f6e67.github.io/calendar/festivals.ics) | tyme4py + 综合日历的放假补班安排 | 每月 1 日 00:00 |
| [iTab黄历、干支与月相](https://d06f6e67.github.io/calendar/lunar.ics) | tyme4py | 每年 6 月 1 日 00:00 |

在 iPhone 的「日历」中选择「日历」→「添加日历」→「添加订阅日历」，粘贴上表中对应的链接。两套日历内容有重叠，建议按需选择一份节日日历和一份黄历。

## iPhone 显示示例

### 节假日、节气和纪念日

<p>
  <img src="images/memorial.png" width="320" alt="长津湖战役胜利76周年纪念日的日程详情">
  <img src="images/winter.png" width="320" alt="冬二九跨年日期和数九说明">
</p>

### 黄历宜忌

<img src="images/almanac.png" width="320" alt="黄历备注中的宜忌事项">

## 内容与范围

- **节假日、节气和纪念日** 保留上游日期范围。冬一九至冬九九仅在各自第一天显示，三伏按日展开。同日事项按放假补班及法定节日、节气、其他事项的顺序合并，补班保留原时段和提醒。
- **黄历宜忌** 每天一条「黄历」，备注分为「✅宜」和「❌️忌」两行，保留源数据中的英文句点。
- **iTab节气、传统节日与放假调休** 覆盖当年和次年。同一天的节气、传统节日和休班安排合并显示。放假与补班取自 calendar.ics，标为【休】和【班】，不带提醒。次年安排尚未收录时先发布节气和传统节日，待上游更新后补齐。
- **iTab黄历、干支与月相** 每日一条，标题如「黄历 · 正月初一 · 新月」。备注包含生肖、年月日干支、月相和宜忌。生肖和年柱以春节为界，月柱按节气切换。

两份黄历均覆盖生成当年和次年两个完整自然年。每年 1 至 5 月沿用上一年 6 月生成的文件。

## 更新与发布

仓库 Settings → Pages → Build and deployment 选择 **GitHub Actions**，允许内置 GITHUB_TOKEN 写入 main。测试通过后，工作流提交有变化的 ICS，再将四份文件一起部署到 Pages。推送代码不会触发此工作流。

在 Actions → Update calendars → Run workflow 选择 main 和更新范围。

| 选项 | 更新内容 | 自动触发 |
| --- | --- | --- |
| all | 全部四份 | 每年 6 月 1 日 |
| calendar | 节假日、节气和纪念日及 iTab节气、传统节日与放假调休 | 其他月份的 1 日 |
| almanac | 黄历宜忌及 iTab黄历、干支与月相 | 可单独手动运行 |

任一订阅文件缺失或为空时，工作流会重新生成全部四份。

## 本地运行

使用 Python 3.12，在仓库根目录执行以下命令。

```sh
python -m pip install -r requirements-lunar.txt
python my_calendar.py
python generate_lunar.py
python -m unittest
```

已有 calendar.ics 时，可运行 `python generate_lunar.py` 离线生成两份 iTab 日历。两个脚本均支持参数 `calendar` 和 `almanac`，分别只写入节日日历和黄历。更新休班安排时先运行 `python my_calendar.py calendar`，再运行 `python generate_lunar.py calendar`。
