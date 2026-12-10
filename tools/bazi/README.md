# bazi — 八字排盘 CLI

四柱、日主、十神（天干+地支藏干）、纳音、旬空、五行统计、命宫/身宫/胎元、大运起运信息 + 前 8 步大运、流年。

依赖：`pip install lunar-python`

## 命令行

```bash
python bazi_chart.py --date 1990-05-15 --time 14:30 --gender male --format markdown
```

参数：
- `--date` YYYY-MM-DD（必填）
- `--time` HH:MM（必填）
- `--gender` male/female 或 男/女（必填）
- `--sect` 流派 1/2，默认 2
- `--from-year` 流年起始年，默认当前年
- `--years` 流年数量，默认 10
- `--format` markdown/json，默认 markdown

## Windows 交互启动

双击 `bazi_analysis_tool.bat`，按提示输入日期、时间、性别、输出格式即可。已改为相对路径，无需修改即可运行。
