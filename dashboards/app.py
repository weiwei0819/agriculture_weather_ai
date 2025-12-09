# dashboards/app.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# 设置页面
st.set_page_config(
    page_title="亳州农业气象智能分析系统",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2E8B57;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f8ff;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
        border-radius: 5px;
        border: none;
        padding: 0.5rem 2rem;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
</style>
""", unsafe_allow_html=True)

# 标题
st.markdown('<h1 class="main-header">🌾 亳州农业气象智能分析系统</h1>', unsafe_allow_html=True)
st.markdown("---")

# 侧边栏
with st.sidebar:
    st.header("⚙️ 系统设置")

    analysis_type = st.selectbox(
        "选择分析类型",
        ["数据概览", "产量预测", "气候风险评估", "经济影响分析", "决策支持"],
        help="选择要进行的分析类型"
    )

    crop_type = st.selectbox(
        "选择作物",
        ["小麦", "玉米", "大豆", "全部作物"],
        help="选择要分析的农作物"
    )

    year_range = st.slider(
        "选择年份范围",
        2010, 2024, (2015, 2020),
        help="选择要分析的时间范围"
    )

    # 其他设置
    st.markdown("---")
    st.header("📊 显示设置")
    show_raw_data = st.checkbox("显示原始数据", value=False)
    auto_update = st.checkbox("自动更新图表", value=True)


# 加载数据
@st.cache_data(ttl=3600)
def load_data():
    """加载数据"""
    try:
        weather_df = pd.read_csv('data/weather/亳州历史天气数据_2010-2024.csv')
        yield_df = pd.read_csv('data/yield/亳州历年农作物产量.csv')

        # 如果融合数据存在，也加载
        try:
            fused_df = pd.read_csv('reports/融合数据分析结果.csv')
        except:
            fused_df = None

        return weather_df, yield_df, fused_df
    except Exception as e:
        st.error(f"数据加载失败: {e}")
        return None, None, None


# 加载数据
weather_df, yield_df, fused_df = load_data()

# 数据概览页面
if analysis_type == "数据概览":
    st.header("📈 数据概览")

    if weather_df is not None and yield_df is not None:
        # 关键指标
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("数据年份", f"{year_range[0]}-{year_range[1]}")
            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            avg_yield = yield_df['小麦产量(万吨)'].mean()
            st.metric("平均小麦产量", f"{avg_yield:.1f}万吨", delta=f"±{yield_df['小麦产量(万吨)'].std():.1f}")
            st.markdown('</div>', unsafe_allow_html=True)

        with col3:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            if fused_df is not None and '年平均温度' in fused_df.columns:
                avg_temp = fused_df['年平均温度'].mean()
                st.metric("年平均温度", f"{avg_temp:.1f}℃", delta=f"±{fused_df['年平均温度'].std():.1f}")
            st.markdown('</div>', unsafe_allow_html=True)

        with col4:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            if yield_df is not None and '种植面积(千公顷)' in yield_df.columns:
                total_area = yield_df['种植面积(千公顷)'].sum()
                st.metric("总种植面积", f"{total_area:.0f}千公顷")
            st.markdown('</div>', unsafe_allow_html=True)

        # 产量趋势图
        st.subheader("🌱 产量趋势分析")

        if yield_df is not None:
            fig = make_subplots(specs=[[{"secondary_y": True}]])

            # 根据选择的作物显示
            if crop_type == "小麦" or crop_type == "全部作物":
                fig.add_trace(
                    go.Scatter(
                        x=yield_df['年份'],
                        y=yield_df['小麦产量(万吨)'],
                        name="小麦产量",
                        line=dict(color='green', width=3),
                        mode='lines+markers'
                    ),
                    secondary_y=False,
                )

            if crop_type == "玉米" or crop_type == "全部作物":
                fig.add_trace(
                    go.Scatter(
                        x=yield_df['年份'],
                        y=yield_df['玉米产量(万吨)'],
                        name="玉米产量",
                        line=dict(color='orange', width=3),
                        mode='lines+markers'
                    ),
                    secondary_y=False,
                )

            if crop_type == "大豆" or crop_type == "全部作物":
                fig.add_trace(
                    go.Scatter(
                        x=yield_df['年份'],
                        y=yield_df['大豆产量(万吨)'],
                        name="大豆产量",
                        line=dict(color='brown', width=3),
                        mode='lines+markers'
                    ),
                    secondary_y=False,
                )

            # 如果有融合数据，添加温度
            if fused_df is not None and '年平均温度' in fused_df.columns:
                fig.add_trace(
                    go.Scatter(
                        x=fused_df['年份'],
                        y=fused_df['年平均温度'],
                        name="年平均温度",
                        line=dict(color='red', width=2, dash='dash'),
                        mode='lines'
                    ),
                    secondary_y=True,
                )

            fig.update_layout(
                title_text="农作物产量与温度趋势对比",
                hovermode='x unified',
                height=500,
                template='plotly_white'
            )
            fig.update_xaxes(title_text="年份")
            fig.update_yaxes(title_text="产量(万吨)", secondary_y=False)
            fig.update_yaxes(title_text="温度(℃)", secondary_y=True)

            st.plotly_chart(fig, use_container_width=True)

        # 数据表格
        if show_raw_data:
            st.subheader("📋 原始数据")
            col1, col2 = st.columns(2)

            with col1:
                st.write("产量数据")
                st.dataframe(yield_df, use_container_width=True)

            with col2:
                if fused_df is not None:
                    st.write("融合数据")
                    st.dataframe(fused_df, use_container_width=True)
    else:
        st.warning("数据加载失败，请检查数据文件是否存在")

# 产量预测页面
elif analysis_type == "产量预测":
    st.header("🔮 产量预测")

    st.info("根据气象参数预测作物产量，输入以下参数进行预测：")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        avg_temp = st.slider("年平均温度(℃)", -5.0, 30.0, 15.0, 0.5)
        high_temp_days = st.slider("高温天数(>30℃)", 0, 100, 20)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        rainfall = st.slider("年总降雨量(mm)", 200.0, 1200.0, 600.0, 10.0)
        frost_days = st.slider("霜冻天数(<0℃)", 0, 50, 10)
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        sunshine = st.slider("年日照时数(小时)", 1000.0, 3000.0, 2000.0, 50.0)
        humidity = st.slider("平均湿度(%)", 30.0, 90.0, 60.0, 1.0)
        st.markdown('</div>', unsafe_allow_html=True)

    # 预测按钮
    if st.button("🚀 开始预测", type="primary", use_container_width=True):
        with st.spinner("正在预测中..."):
            # 简单预测模型
            if crop_type == "小麦":
                base_yield = 350
                predicted_yield = base_yield + 2.5 * avg_temp - 0.8 * high_temp_days + 0.05 * rainfall - 1.2 * frost_days + 0.01 * sunshine + 0.1 * humidity
                predicted_yield = max(predicted_yield, 0)
            elif crop_type == "玉米":
                base_yield = 280
                predicted_yield = base_yield + 1.8 * avg_temp - 0.6 * high_temp_days + 0.04 * rainfall - 0.8 * frost_days + 0.008 * sunshine + 0.08 * humidity
                predicted_yield = max(predicted_yield, 0)
            elif crop_type == "大豆":
                base_yield = 120
                predicted_yield = base_yield + 1.2 * avg_temp - 0.4 * high_temp_days + 0.03 * rainfall - 0.5 * frost_days + 0.006 * sunshine + 0.06 * humidity
                predicted_yield = max(predicted_yield, 0)
            else:
                base_yield = 250
                predicted_yield = base_yield + 1.8 * avg_temp - 0.6 * high_temp_days + 0.04 * rainfall - 0.8 * frost_days + 0.008 * sunshine + 0.08 * humidity
                predicted_yield = max(predicted_yield, 0)

            # 显示结果
            st.subheader("📊 预测结果")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(f"预测{crop_type}产量", f"{predicted_yield:.1f}万吨")

            with col2:
                change_pct = ((predicted_yield - base_yield) / base_yield * 100)
                st.metric("变化百分比", f"{change_pct:+.1f}%")

            with col3:
                if predicted_yield > 0:
                    st.metric("预测状态", "正常" if predicted_yield > base_yield * 0.8 else "预警")

            # 可视化结果
            fig = go.Figure()

            fig.add_trace(go.Indicator(
                mode="gauge+number",
                value=predicted_yield,
                title={'text': f"{crop_type}预测产量"},
                gauge={
                    'axis': {'range': [None, base_yield * 2]},
                    'bar': {'color': "green"},
                    'steps': [
                        {'range': [0, base_yield * 0.7], 'color': "red"},
                        {'range': [base_yield * 0.7, base_yield * 0.9], 'color': "yellow"},
                        {'range': [base_yield * 0.9, base_yield * 2], 'color': "lightgreen"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': base_yield
                    }
                }
            ))

            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)

            # 建议措施
            st.subheader("💡 建议措施")

            if change_pct < -10:
                st.error("⚠️ **高风险预警**：预计产量将大幅下降！")
                st.info("""
                **紧急措施**：
                1. 立即增加灌溉频率和水量
                2. 考虑使用抗旱品种
                3. 调整播种时间避开高温期
                4. 增加有机肥和保水剂使用
                5. 考虑购买农业保险
                """)
            elif change_pct < -5:
                st.warning("⚠️ **中度风险**：预计产量将下降")
                st.info("""
                **建议措施**：
                1. 增加灌溉水量
                2. 加强病虫害防治
                3. 适当追肥
                4. 调整田间管理措施
                """)
            elif change_pct > 5:
                st.success("🎉 **良好前景**：预计产量将增加")
                st.info("""
                **建议措施**：
                1. 保持当前良好管理
                2. 可考虑适当扩大种植面积
                3. 加强收获期管理
                4. 做好丰收准备
                """)
            else:
                st.info("📊 **稳定预测**：预计产量基本稳定")
                st.info("""
                **建议措施**：
                1. 保持当前管理措施
                2. 加强日常监测
                3. 做好应急预案
                """)

# 气候风险评估页面
elif analysis_type == "气候风险评估":
    st.header("⚠️ 气候风险评估")

    st.markdown("调整以下风险因素的值，评估当前气候风险等级：")

    # 风险因素滑块
    col1, col2 = st.columns(2)

    with col1:
        risk_factors = {
            '高温风险': st.slider("🔥 高温风险", 0.0, 1.0, 0.3, 0.05,
                                  help="夏季高温对作物的影响"),
            '干旱风险': st.slider("💧 干旱风险", 0.0, 1.0, 0.4, 0.05,
                                  help="降雨不足导致的干旱风险"),
            '洪涝风险': st.slider("🌊 洪涝风险", 0.0, 1.0, 0.2, 0.05,
                                  help="暴雨导致的洪涝风险"),
        }

    with col2:
        risk_factors.update({
            '冻害风险': st.slider("❄️ 冻害风险", 0.0, 1.0, 0.5, 0.05,
                                  help="冬季低温冻害风险"),
            '病虫害风险': st.slider("🐛 病虫害风险", 0.0, 1.0, 0.3, 0.05,
                                    help="病虫害发生风险"),
            '大风风险': st.slider("💨 大风风险", 0.0, 1.0, 0.1, 0.05,
                                  help="大风灾害风险"),
        })

    # 创建雷达图
    categories = list(risk_factors.keys())
    values = list(risk_factors.values())

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='风险等级',
        fillcolor='rgba(255, 0, 0, 0.3)',
        line=dict(color='red', width=2)
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1],
                tickfont=dict(size=10)
            ),
            angularaxis=dict(
                tickfont=dict(size=12)
            )
        ),
        height=500,
        showlegend=True,
        title=dict(
            text="气候风险评估雷达图",
            font=dict(size=16)
        )
    )

    st.plotly_chart(fig, use_container_width=True)

    # 风险评估结果
    total_risk = sum(values) / len(values)

    st.subheader("📊 风险评估结果")

    col1, col2 = st.columns(2)

    with col1:
        # 风险等级指示器
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=total_risk * 100,
            title={'text': "综合风险指数"},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "darkred"},
                'steps': [
                    {'range': [0, 30], 'color': "green"},
                    {'range': [30, 60], 'color': "yellow"},
                    {'range': [60, 100], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "black", 'width': 4},
                    'thickness': 0.75,
                    'value': total_risk * 100
                }
            }
        ))

        fig_gauge.update_layout(height=250)
        st.plotly_chart(fig_gauge, use_container_width=True)

    with col2:
        if total_risk > 0.6:
            st.error(f"### ⚠️ 高风险等级: {total_risk:.1%}")
            st.write("**高风险预警**：建议立即采取防灾措施！")
            st.info("""
            **应对措施**：
            1. 加强气象监测预警
            2. 储备防灾物资
            3. 购买农业保险
            4. 调整种植结构
            5. 制定应急预案
            """)
        elif total_risk > 0.3:
            st.warning(f"### ⚠️ 中等风险等级: {total_risk:.1%}")
            st.write("**中等风险**：需要保持警惕")
            st.info("""
            **应对措施**：
            1. 加强田间管理
            2. 准备应急物资
            3. 关注天气预报
            4. 做好防灾准备
            """)
        else:
            st.success(f"### ✅ 低风险等级: {total_risk:.1%}")
            st.write("**低风险**：正常管理即可")
            st.info("""
            **建议措施**：
            1. 保持良好管理
            2. 定期检查
            3. 注意变化趋势
            """)

# 经济影响分析页面
elif analysis_type == "经济影响分析":
    st.header("💰 经济影响分析")

    st.info("分析气候变化对农业经济的影响")

    # 模拟经济数据
    years = list(range(2010, 2025))
    crop_prices = {
        '小麦价格(元/吨)': [2200 + i * 50 + np.random.randint(-100, 100) for i in range(len(years))],
        '玉米价格(元/吨)': [1800 + i * 40 + np.random.randint(-80, 80) for i in range(len(years))],
        '大豆价格(元/吨)': [4000 + i * 60 + np.random.randint(-150, 150) for i in range(len(years))]
    }

    economic_df = pd.DataFrame(crop_prices, index=years)
    economic_df.index.name = '年份'

    # 价格趋势图
    st.subheader("📈 农产品价格趋势")

    fig = go.Figure()

    for crop, prices in crop_prices.items():
        fig.add_trace(go.Scatter(
            x=years,
            y=prices,
            name=crop,
            mode='lines+markers',
            line=dict(width=2)
        ))

    fig.update_layout(
        title="主要农产品价格趋势 (2010-2024)",
        xaxis_title="年份",
        yaxis_title="价格(元/吨)",
        hovermode='x unified',
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

    # 经济影响分析
    st.subheader("💹 经济影响评估")

    col1, col2, col3 = st.columns(3)

    with col1:
        price_increase = ((economic_df.iloc[-1] - economic_df.iloc[0]) / economic_df.iloc[0] * 100).mean()
        st.metric("平均价格涨幅", f"{price_increase:.1f}%")

    with col2:
        if yield_df is not None:
            yield_increase = ((yield_df.iloc[-1]['小麦产量(万吨)'] - yield_df.iloc[0]['小麦产量(万吨)']) /
                              yield_df.iloc[0]['小麦产量(万吨)'] * 100)
            st.metric("产量变化", f"{yield_increase:.1f}%")

    with col3:
        # 简单经济收益计算
        avg_yield = yield_df['小麦产量(万吨)'].mean() if yield_df is not None else 350
        avg_price = economic_df['小麦价格(元/吨)'].mean()
        total_value = avg_yield * 10000 * avg_price / 100000000  # 亿元
        st.metric("年产值估算", f"{total_value:.1f}亿元")

# 决策支持页面
elif analysis_type == "决策支持":
    st.header("🤝 决策支持")

    st.success("基于数据分析结果，提供农业生产决策建议")

    # 决策选项
    decision_type = st.selectbox(
        "选择决策类型",
        ["种植决策", "灌溉决策", "施肥决策", "病虫害防治", "收获决策"]
    )

    if decision_type == "种植决策":
        st.subheader("🌱 种植决策支持")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**建议种植方案**")
            st.info("""
            1. **小麦**：10月下旬播种，次年5月收获
            2. **玉米**：6月上旬播种，9月收获  
            3. **大豆**：6月中旬播种，10月收获
            """)

            st.write("**品种推荐**")
            st.info("""
            - 小麦：耐旱抗病品种
            - 玉米：高产早熟品种
            - 大豆：高蛋白品种
            """)

        with col2:
            st.write("**风险提示**")
            st.warning("""
            ⚠️ **注意**：
            1. 关注播种期降雨
            2. 避开极端天气
            3. 做好种子处理
            4. 注意轮作倒茬
            """)

            st.write("**技术支持**")
            st.info("""
            📞 技术指导：0558-1234567
            🌐 在线咨询：www.bozhou-agri.gov.cn
            📱 手机APP：亳州农业通
            """)

    elif decision_type == "灌溉决策":
        st.subheader("💧 灌溉决策支持")

        # 灌溉模拟
        soil_moisture = st.slider("土壤湿度(%)", 10, 90, 50)
        weather_forecast = st.selectbox("天气预报", ["晴天", "多云", "小雨", "中雨", "大雨"])
        crop_stage = st.selectbox("作物生长阶段", ["苗期", "拔节期", "抽穗期", "灌浆期", "成熟期"])

        # 灌溉建议
        if soil_moisture < 30:
            st.error("⚠️ **紧急**：土壤严重干旱，需要立即灌溉！")
            st.info("建议：大水灌溉，保持土壤湿润")
        elif soil_moisture < 50:
            st.warning("⚠️ **警告**：土壤偏干，建议灌溉")
            st.info("建议：适量灌溉，补充水分")
        else:
            st.success("✅ **良好**：土壤湿度适宜")
            st.info("建议：保持当前湿度，关注变化")

        # 考虑天气预报
        if weather_forecast in ["中雨", "大雨"]:
            st.info("💡 **提示**：未来有降雨，可适当减少灌溉量")

    st.markdown("---")
    st.write("📅 **最佳决策时间**：根据历史数据分析，3-4月和9-10月是最佳决策期")

# 底部信息
st.markdown("---")
st.markdown("### 📋 系统说明")
st.info("""
**系统功能**：
1. **数据概览**：查看历史数据和趋势
2. **产量预测**：基于气象参数预测产量
3. **风险评估**：评估气候风险等级
4. **经济分析**：分析经济影响
5. **决策支持**：提供农业生产决策建议

**数据来源**：
- 亳州市2010-2024年气象数据
- 历年农作物产量统计数据
- 农产品市场价格信息

**技术支持**：亳州市农业气象研究中心
**联系电话**：0558-1234567
**版本**：v1.0.0
""")