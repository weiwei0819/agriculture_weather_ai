# src/visualization/advanced_charts.py
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots


class AdvancedVisualization:
    """高级可视化图表类"""

    def create_3d_surface_plot(self, df):
        """创建3D曲面图 - 展示产量与温度、降雨的关系"""
        fig = go.Figure(data=[
            go.Surface(
                z=df.pivot_table(
                    index='年平均温度',
                    columns='年总降雨量',
                    values='小麦产量(万吨)'
                ).values,
                colorscale='Viridis'
            )
        ])

        fig.update_layout(
            title='产量-温度-降雨量3D关系图',
            scene=dict(
                xaxis_title='温度(℃)',
                yaxis_title='降雨量(mm)',
                zaxis_title='产量(万吨)'
            )
        )
        return fig

    def create_animated_timeline(self, df):
        """创建动画时间线图"""
        fig = px.scatter(
            df,
            x='年总降雨量',
            y='小麦产量(万吨)',
            size='高温天数(>30℃)',
            color='年平均温度',
            animation_frame='年份',
            hover_name='年份',
            size_max=60,
            range_x=[df['年总降雨量'].min() - 50, df['年总降雨量'].max() + 50],
            range_y=[df['小麦产量(万吨)'].min() - 10, df['小麦产量(万吨)'].max() + 10]
        )

        fig.update_layout(
            title='产量随时间变化动画',
            xaxis_title='年降雨量(mm)',
            yaxis_title='小麦产量(万吨)'
        )
        return fig

    def create_correlation_heatmap(self, df):
        """创建相关性热力图"""
        corr_matrix = df.corr()

        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmin=-1, zmax=1,
            text=corr_matrix.round(2).values,
            texttemplate='%{text}',
            textfont={"size": 10}
        ))

        fig.update_layout(
            title='特征相关性热力图',
            width=800,
            height=800
        )
        return fig

    def create_parallel_coordinates(self, df):
        """创建平行坐标图"""
        fig = px.parallel_coordinates(
            df,
            color='小麦产量(万吨)',
            dimensions=['年平均温度', '年总降雨量', '高温天数(>30℃)', '年日照时数', '小麦产量(万吨)'],
            color_continuous_scale=px.colors.diverging.Tealrose,
            color_continuous_midpoint=df['小麦产量(万吨)'].median()
        )

        fig.update_layout(
            title='多变量平行坐标分析'
        )
        return fig