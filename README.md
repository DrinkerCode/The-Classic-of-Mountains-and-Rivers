# 抖店财务智能计算与分析系统

一个基于 Streamlit 的抖店订单财务分析与可视化系统。

## 功能特性

- 📊 **多维度财务指标计算**: GMV、净利润、退款率、平台扣费等
- 📈 **可视化分析**: 营收趋势图、品类占比饼图、成本结构旭日图
- 📥 **数据导入**: 支持 Excel/CSV 格式订单数据上传
- 📤 **报表导出**: 一键导出完整财务报表
- 🔌 **API 对接**: 预留抖店开放平台 API 接口

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行应用

```bash
streamlit run doudian_finance.py
```

### 3. 访问界面

浏览器打开 `http://localhost:8501`

## 使用说明

1. **模拟数据演示**: 点击生成模拟订单数据进行体验
2. **上传本地文件**: 上传包含订单数据的 Excel/CSV 文件
3. **对接抖店 API**: 配置 app_key 和 token 后拉取真实数据

## 数据文件格式

上传的文件应包含以下列（至少）：
- `gmv`: 交易金额
- `product_cost`: 货品成本
- `shipping_cost`: 运费成本
- `create_time`: 创建时间 (可选，用于趋势分析)
- `category`: 商品分类 (可选，用于品类分析)
- `product_name`: 商品名称 (可选，用于商品排名)

## 抖店 API 对接

实际使用时，请在 `DouDianAPI` 类中填入您的：
- `app_key`: 抖店开放平台应用 Key
- `app_secret`: 应用密钥
- `access_token`: OAuth2 授权令牌

参考文档：https://op.jinritemai.com/docs/guide
