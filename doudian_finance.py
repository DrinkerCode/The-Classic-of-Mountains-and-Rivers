import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta
import io
import requests
import json

# ==========================================
# 1. 配置与模拟数据生成 (模拟抖店API返回数据)
# ==========================================

st.set_page_config(page_title="抖店财务智能分析系统", layout="wide", page_icon="💰")

# 模拟抖店API返回的订单数据结构
def generate_mock_data(rows=500):
    """生成模拟的抖店订单数据，实际项目中应替换为真实API调用"""
    dates = [datetime.now() - timedelta(days=np.random.randint(0, 30)) for _ in range(rows)]
    categories = ['女装', '男装', '零食', '家居', '美妆']
    statuses = ['已结算', '未结算', '已退款', '交易中']
    
    data = {
        'order_id': [f"DD{np.random.randint(100000, 999999)}" for _ in range(rows)],
        'create_time': dates,
        'category': np.random.choice(categories, rows),
        'product_name': [f"商品_{np.random.randint(1, 50)}" for _ in range(rows)],
        'gmv': np.random.uniform(20, 500, rows), # 交易总额
        'platform_fee_rate': np.where(np.random.random(rows) > 0.5, 0.05, 0.02), # 平台扣点 2%-5%
        'shipping_cost': np.random.uniform(5, 15, rows), # 运费成本
        'product_cost': np.random.uniform(10, 200, rows), # 货品成本
        'status': np.random.choice(statuses, rows, p=[0.6, 0.2, 0.1, 0.1]),
        'refund_amount': [0.0] * rows
    }
    
    df = pd.DataFrame(data)
    # 模拟退款逻辑
    refund_mask = df['status'] == '已退款'
    df.loc[refund_mask, 'refund_amount'] = df.loc[refund_mask, 'gmv']
    
    # 计算字段
    df['platform_fee'] = df['gmv'] * df['platform_fee_rate']
    df['gross_profit'] = df['gmv'] - df['product_cost'] - df['shipping_cost'] - df['platform_fee'] - df['refund_amount']
    
    return df

# ==========================================
# 2. 抖店 API 封装类 (实际对接用)
# ==========================================

class DouDianAPI:
    """
    抖店开放平台 API 封装示例
    注意：实际使用需要申请 app_key, app_secret 并处理 OAuth2 授权
    文档参考: https://op.jinritemai.com/docs/guide
    """
    def __init__(self, app_key, app_secret, access_token):
        self.app_key = app_key
        self.app_secret = app_secret
        self.access_token = access_token
        self.base_url = "https://openapi-dou.jinritemai.com"

    def fetch_orders(self, start_time, end_time):
        """
        调用 order/orderList 接口获取订单列表
        此处仅为伪代码框架，展示如何集成
        """
        # endpoint = "/order/orderList"
        # params = {
        #     "start_time": int(start_time.timestamp()),
        #     "end_time": int(end_time.timestamp()),
        #     "page": 1,
        #     "size": 20
        # }
        # headers = {"Access-Token": self.access_token}
        # response = requests.get(self.base_url + endpoint, params=params, headers=headers)
        # return response.json()
        print("正在调用抖店API获取数据... (模拟模式)")
        return generate_mock_data(200) # 返回模拟数据

    def fetch_bill(self, bill_type="settlement"):
        """
        调用 finance/bill 接口获取账单
        """
        pass

# ==========================================
# 3. 核心财务计算逻辑
# ==========================================

def calculate_financial_metrics(df):
    """计算关键财务指标"""
    total_gmv = df['gmv'].sum()
    total_refund = df['refund_amount'].sum()
    net_gmv = total_gmv - total_refund
    
    total_platform_fee = df['platform_fee'].sum()
    total_shipping = df['shipping_cost'].sum()
    total_product_cost = df['product_cost'].sum()
    
    total_profit = df['gross_profit'].sum()
    profit_margin = (total_profit / net_gmv * 100) if net_gmv > 0 else 0
    
    metrics = {
        "总GMV": f"¥{total_gmv:,.2f}",
        "退款金额": f"¥{total_refund:,.2f}",
        "净销售额": f"¥{net_gmv:,.2f}",
        "平台扣费": f"¥{total_platform_fee:,.2f}",
        "物流成本": f"¥{total_shipping:,.2f}",
        "货品成本": f"¥{total_product_cost:,.2f}",
        "预估净利润": f"¥{total_profit:,.2f}",
        "净利润率": f"{profit_margin:.2f}%"
    }
    return metrics

# ==========================================
# 4. Streamlit 前端界面构建
# ==========================================

def main():
    st.title("🛍️ 抖店财务智能计算与分析系统")
    st.markdown("""
    本系统支持：
    1. **数据导入**: 上传 Excel/CSV 订单数据
    2. **API 对接**: 预留抖店官方API接口
    3. **自动计算**: 利润、扣点、退款分析
    4. **可视化**: 多维度图表分析
    5. **导出报告**: 导出计算后的财务明细
    """)

    # --- 侧边栏：数据源选择 ---
    st.sidebar.header("📂 数据源管理")
    data_source = st.sidebar.radio("选择数据来源", ["模拟数据演示", "上传本地文件 (Excel/CSV)", "对接抖店API (需配置)"])
    
    df = None
    
    if data_source == "模拟数据演示":
        if st.sidebar.button("生成模拟数据"):
            df = generate_mock_data(500)
            st.sidebar.success("模拟数据生成成功！")
            
    elif data_source == "上传本地文件 (Excel/CSV)":
        uploaded_file = st.sidebar.file_uploader("上传文件", type=['csv', 'xlsx'])
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                
                # 简单的列校验与标准化 (假设用户文件包含基本列)
                required_cols = ['gmv', 'product_cost', 'shipping_cost']
                if not all(col in df.columns for col in required_cols):
                    st.warning("文件缺少必要列(gmv, product_cost等)，系统将尝试自动补充或计算失败。")
                    # 这里可以添加数据清洗逻辑
                
                # 如果缺少计算列，尝试计算
                if 'gross_profit' not in df.columns:
                     df['platform_fee'] = df.get('gmv', 0) * 0.05 # 默认5%
                     df['refund_amount'] = df.get('refund_amount', 0)
                     df['gross_profit'] = df['gmv'] - df['product_cost'] - df['shipping_cost'] - df['platform_fee'] - df['refund_amount']
                     
                st.sidebar.success("文件上传并解析成功！")
            except Exception as e:
                st.sidebar.error(f"文件解析失败: {e}")

    elif data_source == "对接抖店API (需配置)":
        st.sidebar.info("在此处填入 app_key 和 token 即可调用真实数据（代码中已预留位置）")
        # app_key = st.sidebar.text_input("App Key")
        # token = st.sidebar.text_input("Access Token")
        if st.sidebar.button("拉取最近30天数据"):
            # api = DouDianAPI(app_key, "...", token)
            # df = api.fetch_orders(...)
            df = generate_mock_data(300) # 演示用
            st.sidebar.success("API 数据拉取成功（模拟）")

    # --- 主界面：如果有了数据 ---
    if df is not None:
        # 1. 核心指标卡片
        metrics = calculate_financial_metrics(df)
        cols = st.columns(4)
        metric_keys = list(metrics.keys())
        
        for i, col in enumerate(cols):
            key = metric_keys[i]
            col.metric(label=key, value=metrics[key])
        
        st.divider()

        # 2. 可视化分析区域
        tab1, tab2, tab3 = st.tabs(["📊 营收趋势", "🏷️ 品类/商品分析", "💸 成本结构"])
        
        with tab1:
            st.subheader("每日营收与利润趋势")
            # 确保时间列是 datetime 类型
            if 'create_time' in df.columns:
                df['date'] = pd.to_datetime(df['create_time']).dt.date
                daily_stats = df.groupby('date').agg({
                    'gmv': 'sum',
                    'gross_profit': 'sum',
                    'refund_amount': 'sum'
                }).reset_index()
                
                fig_trend = go.Figure()
                fig_trend.add_trace(go.Scatter(x=daily_stats['date'], y=daily_stats['gmv'], mode='lines+markers', name='GMV', line=dict(color='#FE2C55'))) # 抖音红
                fig_trend.add_trace(go.Scatter(x=daily_stats['date'], y=daily_stats['gross_profit'], mode='lines+markers', name='净利润', line=dict(color='#25F4EE'))) # 抖音青
                fig_trend.update_layout(height=400, xaxis_title="日期", yaxis_title="金额 (¥)", hovermode="x unified")
                st.plotly_chart(fig_trend, use_container_width=True)
            else:
                st.warning("数据中缺少时间列，无法生成趋势图。")

        with tab2:
            col_a, col_b = st.columns(2)
            with col_a:
                st.subheader("各品类 GMV 占比")
                if 'category' in df.columns:
                    cat_stats = df.groupby('category')['gmv'].sum().reset_index()
                    fig_pie = px.pie(cat_stats, values='gmv', names='category', hole=0.4, color_discrete_sequence=px.colors.sequential.RdBu)
                    st.plotly_chart(fig_pie, use_container_width=True)
                else:
                    st.write("无品类数据")
            
            with col_b:
                st.subheader("Top 10 盈利商品")
                if 'product_name' in df.columns:
                    prod_stats = df.groupby('product_name')['gross_profit'].sum().reset_index().sort_values(by='gross_profit', ascending=False).head(10)
                    fig_bar = px.bar(prod_stats, x='gross_profit', y='product_name', orientation='h', color='gross_profit', color_continuous_scale='Viridis')
                    st.plotly_chart(fig_bar, use_container_width=True)

        with tab3:
            st.subheader("成本与费用构成")
            # 聚合总成本
            total_cost_data = {
                "货品成本": df['product_cost'].sum(),
                "物流运费": df['shipping_cost'].sum(),
                "平台扣点": df['platform_fee'].sum(),
                "退款损失": df['refund_amount'].sum(),
                "净利润": df['gross_profit'].sum()
            }
            fig_cost = px.sunburst(
                names=list(total_cost_data.keys()),
                values=list(total_cost_data.values()),
                color=list(total_cost_data.keys()),
                color_discrete_map={"净利润": "#00C853", "退款损失": "#D50000"},
                title="资金流向全景图"
            )
            st.plotly_chart(fig_cost, use_container_width=True)

        # 3. 数据明细与导出
        st.divider()
        st.subheader("📑 财务明细数据")
        
        # 展示前几行
        st.dataframe(df.head(10), use_container_width=True)
        
        # 导出功能
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='财务明细')
            
        st.download_button(
            label="📥 导出完整财务报表 (Excel)",
            data=buffer.getvalue(),
            file_name=f"doudian_finance_report_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.ms-excel"
        )

    else:
        st.info("👈 请在左侧侧边栏选择数据源或上传文件以开始分析。")
        
        # 提供一个模板下载
        sample_data = generate_mock_data(10)
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            sample_data.to_excel(writer, index=False, sheet_name='Template')
        st.download_button(
            label="📥 下载数据导入模板 (Excel)",
            data=buffer.getvalue(),
            file_name="import_template.xlsx",
            mime="application/vnd.ms-excel"
        )

if __name__ == "__main__":
    main()
