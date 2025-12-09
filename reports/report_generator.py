# src/reports/report_generator.py
import pandas as pd
import numpy as np
from datetime import datetime
import os


class SimpleReportGenerator:
    """简单报告生成器"""

    def __init__(self):
        self.report_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def load_data(self):
        """加载数据"""
        data_paths = {
            '融合数据': 'reports/融合数据分析结果.csv',
            '产量数据': 'data/yield/亳州历年农作物产量.csv',
            '天气数据': 'data/weather/亳州历史天气数据_2010-2024.csv'
        }

        data_dict = {}
        for name, path in data_paths.items():
            if os.path.exists(path):
                data_dict[name] = pd.read_csv(path)
                print(f"✅ 加载 {name}: {len(data_dict[name])} 行")
            else:
                print(f"⚠️ 文件不存在: {path}")

        return data_dict

    def generate_summary_report(self):
        """生成摘要报告"""
        print("\n📝 生成分析报告...")

        data = self.load_data()

        if '融合数据' not in data:
            print("❌ 缺少融合数据，无法生成报告")
            return None

        fused_df = data['融合数据']

        # 基本统计
        report = f"""
{'=' * 80}
亳州农业气象智能分析报告
{'=' * 80}
生成时间: {self.report_date}
数据范围: {fused_df['年份'].min()}年 - {fused_df['年份'].max()}年
{'=' * 80}

一、基本统计信息

1.1 产量统计
"""

        # 产量相关统计
        if '小麦产量(万吨)' in fused_df.columns:
            wheat_stats = fused_df['小麦产量(万吨)']
            report += f"""
    小麦产量:
      - 平均值: {wheat_stats.mean():.1f} 万吨
      - 最大值: {wheat_stats.max():.1f} 万吨 ({fused_df.loc[wheat_stats.idxmax(), '年份']}年)
      - 最小值: {wheat_stats.min():.1f} 万吨 ({fused_df.loc[wheat_stats.idxmin(), '年份']}年)
      - 标准差: {wheat_stats.std():.1f} 万吨
      - 变异系数: {(wheat_stats.std() / wheat_stats.mean() * 100):.1f}%
"""

        if '玉米产量(万吨)' in fused_df.columns:
            corn_stats = fused_df['玉米产量(万吨)']
            report += f"""
    玉米产量:
      - 平均值: {corn_stats.mean():.1f} 万吨
      - 最大值: {corn_stats.max():.1f} 万吨
      - 最小值: {corn_stats.min():.1f} 万吨
"""

        if '粮食总产量(万吨)' in fused_df.columns:
            total_stats = fused_df['粮食总产量(万吨)']
            growth_rate = ((total_stats.iloc[-1] - total_stats.iloc[0]) / total_stats.iloc[0] * 100) if len(
                total_stats) > 1 else 0
            report += f"""
    粮食总产量:
      - 平均值: {total_stats.mean():.1f} 万吨
      - 总增长率: {growth_rate:.1f}%
"""

        # 气象统计
        report += f"""
1.2 气象统计
"""

        if '年平均温度' in fused_df.columns:
            temp_stats = fused_df['年平均温度']
            report += f"""
    温度:
      - 年平均温度: {temp_stats.mean():.1f}℃
      - 年际变化: {temp_stats.max() - temp_stats.min():.1f}℃
      - 升温趋势: {(temp_stats.iloc[-1] - temp_stats.iloc[0]) / len(temp_stats) * 10:.2f}℃/10年
"""

        if '年总降雨量' in fused_df.columns:
            rain_stats = fused_df['年总降雨量']
            report += f"""
    降雨:
      - 年平均降雨: {rain_stats.mean():.1f}mm
      - 最多降雨年: {rain_stats.max():.0f}mm
      - 最少降雨年: {rain_stats.min():.0f}mm
"""

        # 相关性分析
        report += f"""
二、相关性分析

2.1 产量与气象因素相关性
"""

        # 简单相关性计算
        if all(col in fused_df.columns for col in ['小麦产量(万吨)', '年平均温度', '年总降雨量']):
            corr_temp = fused_df['小麦产量(万吨)'].corr(fused_df['年平均温度'])
            corr_rain = fused_df['小麦产量(万吨)'].corr(fused_df['年总降雨量'])

            report += f"""
    小麦产量与年平均温度的相关性: {corr_temp:.3f}
    小麦产量与年总降雨量的相关性: {corr_rain:.3f}
"""

        # 极端事件分析
        report += f"""
三、极端气候事件分析

3.1 高温事件
"""

        if '高温天数(>30℃)' in fused_df.columns:
            high_temp_days = fused_df['高温天数(>30℃)']
            threshold = high_temp_days.mean() + high_temp_days.std()
            high_temp_years = fused_df[high_temp_days > threshold]['年份'].tolist()

            if high_temp_years:
                report += f"""
    高温年份: {', '.join(map(str, high_temp_years))}
    平均高温天数: {high_temp_days.mean():.1f} 天
    最多高温天数: {high_temp_days.max():.0f} 天
"""

        report += f"""
四、建议与措施

4.1 农业生产建议

1. 种植建议:
   - 根据气候趋势调整播种期
   - 选择适应当地气候的品种
   - 合理安排作物轮作

2. 田间管理:
   - 加强水分管理，提高灌溉效率
   - 合理施肥，提高肥料利用率
   - 加强病虫害监测与防治

3. 风险防范:
   - 建立气象灾害预警系统
   - 购买农业保险，降低风险
   - 制定极端天气应急预案

4.2 技术推广

1. 推广节水灌溉技术
2. 应用精准农业技术
3. 发展设施农业
4. 加强农业气象服务

{'=' * 80}
报告结束
{'=' * 80}
"""

        return report

    def save_report(self, report_text, filename='reports/分析报告.txt'):
        """保存报告"""
        if report_text is None:
            print("❌ 报告内容为空")
            return False

        os.makedirs('reports', exist_ok=True)

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(report_text)
            print(f"✅ 报告已保存到: {filename}")
            return True
        except Exception as e:
            print(f"❌ 保存报告失败: {e}")
            return False

    def generate_excel_report(self):
        """生成Excel报告"""
        try:
            data = self.load_data()

            if '融合数据' not in data:
                print("❌ 缺少融合数据")
                return False

            fused_df = data['融合数据']

            # 创建Excel写入器
            excel_path = 'reports/详细分析报告.xlsx'
            with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
                # 写入融合数据
                fused_df.to_excel(writer, sheet_name='融合数据', index=False)

                # 写入统计信息
                stats_df = pd.DataFrame({
                    '统计项': ['数据年份范围', '样本数量', '小麦平均产量', '玉米平均产量', '平均温度', '平均降雨量'],
                    '数值': [
                        f"{fused_df['年份'].min()}-{fused_df['年份'].max()}",
                        len(fused_df),
                        f"{fused_df['小麦产量(万吨)'].mean():.1f}万吨" if '小麦产量(万吨)' in fused_df.columns else 'N/A',
                        f"{fused_df['玉米产量(万吨)'].mean():.1f}万吨" if '玉米产量(万吨)' in fused_df.columns else 'N/A',
                        f"{fused_df['年平均温度'].mean():.1f}℃" if '年平均温度' in fused_df.columns else 'N/A',
                        f"{fused_df['年总降雨量'].mean():.1f}mm" if '年总降雨量' in fused_df.columns else 'N/A'
                    ]
                })
                stats_df.to_excel(writer, sheet_name='统计摘要', index=False)

                # 写入相关性矩阵
                numeric_cols = fused_df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    corr_matrix = fused_df[numeric_cols].corr()
                    corr_matrix.to_excel(writer, sheet_name='相关性矩阵')

            print(f"✅ Excel报告已保存到: {excel_path}")
            return True

        except Exception as e:
            print(f"❌ 生成Excel报告失败: {e}")
            return False


# 主程序
if __name__ == "__main__":
    print("=" * 60)
    print("📊 亳州农业气象分析报告生成器")
    print("=" * 60)

    # 创建报告生成器
    generator = SimpleReportGenerator()

    # 生成文本报告
    print("\n1. 生成文本报告...")
    report = generator.generate_summary_report()

    if report:
        # 保存文本报告
        txt_success = generator.save_report(report)

        # 显示部分报告内容
        print("\n📄 报告预览（前500字符）:")
        print(report[:500] + "...")

    # 生成Excel报告
    print("\n2. 生成Excel报告...")
    excel_success = generator.generate_excel_report()

    print("\n🎉 报告生成完成！")
    print("📁 报告文件保存在 reports/ 目录中")