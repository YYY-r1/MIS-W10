# GitHub Actions 工作流说明

## 📋 概述

本项目包含一个自动化的数据处理流水线，使用 GitHub Actions 实现持续集成和持续部署。

## 🔄 工作流文件

- **位置**: `.github/workflows/data-processing.yml`
- **功能**: 自动化数据处理和数据库更新

## ⚡ 触发条件

### 自动触发
- 当 `data/` 文件夹中的任何文件被推送到仓库时自动触发
- 支持的文件类型：`.txt`, `.csv`, `.xlsx`, `.xls`

### 手动触发
- 在 GitHub Actions 页面可以手动触发工作流

## 🛠️ 工作流步骤

1. **检出代码** - 获取最新代码
2. **设置 Python 3.10** - 配置 Python 环境
3. **安装依赖** - 安装 requirements.txt 中的包
4. **创建数据目录** - 确保 data 目录存在
5. **运行数据处理脚本** - 执行 clean_and_merge.py
6. **提交数据库变更** - 自动提交更新的数据库文件

## 📊 数据处理流程

工作流会执行以下操作：
- 读取 `data/order.txt` 和 `data/customer.txt`
- 清理重复数据
- 货币转换（USD/EUR/JPY → CNY）
- 合并订单和客户数据
- 生成汇总统计表
- 更新 `data/merged_data.db` 数据库

## 🔧 技术栈

- **Python**: 3.10
- **依赖包**: pandas, Flask, openpyxl
- **数据库**: SQLite
- **运行环境**: Ubuntu Linux

## 📁 文件结构要求

```
项目根目录/
├── .github/workflows/data-processing.yml
├── clean_and_merge.py
├── requirements.txt
└── data/
    ├── order.txt          # 订单数据文件
    ├── customer.txt       # 客户数据文件
    └── merged_data.db     # 生成的数据库文件
```

## 🎯 使用场景

### 场景 1: 数据文件更新
1. 更新 `data/order.txt` 或 `data/customer.txt`
2. 推送到 GitHub 仓库
3. GitHub Actions 自动触发
4. 数据库自动更新并提交

### 场景 2: 手动触发
1. 访问 GitHub Actions 页面
2. 选择 "Data Processing Pipeline"
3. 点击 "Run workflow"
4. 工作流执行并更新数据库

## 🔍 监控和调试

### 查看运行状态
- 访问 GitHub Actions 页面查看运行历史
- 查看每个步骤的详细日志

### 错误处理
- 工作流失败时会发送通知
- 详细错误信息可在日志中查看
- 支持重试失败的运行

## ⚠️ 注意事项

1. **文件路径**: 确保数据文件位于 `data/` 目录下
2. **文件格式**: 支持文本文件格式
3. **数据库提交**: 工作流会自动提交数据库变更
4. **权限要求**: 需要写入权限来提交数据库文件

## 🚀 快速开始

1. 将项目推送到 GitHub 仓库
2. 确保 `data/` 目录包含所需数据文件
3. 工作流会自动配置并运行
4. 查看 Actions 页面确认运行状态

## 📞 支持

如有问题，请检查：
- GitHub Actions 运行日志
- 数据文件格式是否正确
- Python 依赖是否安装成功