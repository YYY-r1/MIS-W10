# 数据清理和合并脚本

这是一个Python脚本，用于处理订单和客户数据，包括数据清理、货币转换、数据合并和数据库存储。

## 功能特性

- ✅ 读取CSV和Excel格式的数据文件
- ✅ 自动清理重复数据
- ✅ 货币转换（支持USD、EUR、CNY、JPY）
- ✅ 基于customer_id合并订单和客户数据
- ✅ 写入SQLite数据库
- ✅ 创建地区平均金额汇总表
- ✅ 详细的日志记录和错误处理

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 使用示例数据运行
```bash
python clean_and_merge.py
```

### 2. 使用自定义数据文件
```bash
# 使用CSV文件
python clean_and_merge.py --order-file orders.csv --customer-file customers.csv

# 使用Excel文件
python clean_and_merge.py --order-file orders.xlsx --customer-file customers.xlsx

# 指定数据库路径
python clean_and_merge.py --order-file orders.csv --customer-file customers.csv --db-path my_data.db

# 设置日志级别
python clean_and_merge.py --log-level DEBUG
```

### 3. 命令行参数

| 参数 | 缩写 | 说明 | 默认值 |
|------|------|------|--------|
| `--order-file` | `-o` | 订单数据文件路径 | 使用示例数据 |
| `--customer-file` | `-c` | 客户数据文件路径 | 使用示例数据 |
| `--db-path` | `-d` | 数据库文件路径 | `merged_data.db` |
| `--log-level` | `-l` | 日志级别 | `INFO` |

## 数据格式要求

### 订单数据文件
必须包含以下列：
- `customer_id`: 客户ID
- `amount`: 金额
- `currency`: 货币类型（USD、EUR、CNY、JPY）

可选列：
- `order_id`: 订单ID
- `order_date`: 订单日期

### 客户数据文件
必须包含以下列：
- `customer_id`: 客户ID

可选列：
- `customer_name`: 客户姓名
- `region`: 地区
- `email`: 邮箱

## 汇率设置

脚本使用以下汇率进行货币转换：
- USD → CNY: 6.9
- EUR → CNY: 7.5
- CNY → CNY: 1.0
- JPY → CNY: 0.05

## 输出结果

### 数据库表结构

1. **merged_orders** - 合并后的完整数据
   - 包含所有原始列和转换后的`amount_cny`列

2. **summary_by_region** - 地区汇总表
   - `region`: 地区
   - `avg_amount_cny`: 平均CNY金额
   - `order_count`: 订单数量

### 控制台输出
脚本运行后会显示：
- 数据处理进度日志
- 数据汇总报告
- 按地区统计信息

## 示例

### 输入数据示例

**orders.csv:**
```csv
order_id,customer_id,amount,currency,order_date
1,101,100.0,USD,2024-01-01
2,102,200.0,EUR,2024-01-02
3,101,150.0,CNY,2024-01-03
```

**customers.csv:**
```csv
customer_id,customer_name,region,email
101,张三,华东,zhang@example.com
102,李四,华北,li@example.com
```

### 输出示例

```
=== 数据汇总报告 ===
总记录数: 3
总CNY金额: 2340.00
平均CNY金额: 780.00

按地区统计:
     amount_cny           
        count   mean    sum
region                     
华东        2  690.00 1380.00
华北        1  1500.00 1500.00
```

## 错误处理

脚本包含完整的错误处理机制：
- 文件不存在或格式错误
- 缺少必要的数据列
- 未知的货币类型
- 数据库连接问题

所有错误都会记录到日志中，并提供详细的错误信息。