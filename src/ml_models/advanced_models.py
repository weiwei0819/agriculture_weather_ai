# src/ml_models/advanced_models.py
import pandas as pd
import numpy as np
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import shap
import joblib


class AdvancedYieldPredictor:
    """增强的产量预测模型"""

    def __init__(self, data):
        self.data = data
        self.models = {}
        self.best_model = None

    def feature_engineering(self):
        """特征工程"""
        df = self.data.copy()

        # 创建交互特征
        df['温度降雨比'] = df['年平均温度'] / (df['年总降雨量'] + 1)
        df['积温降雨乘积'] = df['小麦生长季有效积温'] * df['小麦生长季降雨量']

        # 滞后特征
        for lag in [1, 2, 3]:
            df[f'产量滞后{lag}年'] = df['小麦产量(万吨)'].shift(lag)

        # 滚动统计特征
        df['3年温度均值'] = df['年平均温度'].rolling(window=3).mean()
        df['5年降雨量标准差'] = df['年总降雨量'].rolling(window=5).std()

        return df.dropna()

    def train_advanced_models(self):
        """训练高级模型"""
        df = self.feature_engineering()

        # 划分特征和目标
        X = df.drop(['年份', '小麦产量(万吨)', '玉米产量(万吨)', '大豆产量(万吨)'], axis=1, errors='ignore')
        y = df['小麦产量(万吨)']

        # 使用时间序列交叉验证
        tscv = TimeSeriesSplit(n_splits=5)

        models = {
            'RandomForest': RandomForestRegressor(random_state=42),
            'GradientBoosting': GradientBoostingRegressor(random_state=42),
            'SVR': SVR(),
            'MLP': MLPRegressor(max_iter=1000, random_state=42)
        }

        param_grids = {
            'RandomForest': {
                'n_estimators': [100, 200],
                'max_depth': [10, 20, None]
            },
            'GradientBoosting': {
                'n_estimators': [100, 200],
                'learning_rate': [0.01, 0.1]
            }
        }

        results = {}

        for name, model in models.items():
            print(f"训练 {name}...")

            if name in param_grids:
                # 网格搜索调参
                grid_search = GridSearchCV(
                    model, param_grids[name],
                    cv=tscv, scoring='r2', n_jobs=-1
                )
                grid_search.fit(X, y)
                best_model = grid_search.best_estimator_
            else:
                # 普通训练
                best_model = model
                best_model.fit(X, y)

            # 预测和评估
            y_pred = best_model.predict(X)

            results[name] = {
                'model': best_model,
                'r2': r2_score(y, y_pred),
                'mae': mean_absolute_error(y, y_pred),
                'rmse': np.sqrt(mean_squared_error(y, y_pred)),
                'feature_importance': self.get_feature_importance(best_model, X.columns)
            }

        self.models = results
        self.best_model = max(results.items(), key=lambda x: x[1]['r2'])[1]['model']

        return results

    def get_feature_importance(self, model, feature_names):
        """获取特征重要性"""
        if hasattr(model, 'feature_importances_'):
            importance = model.feature_importances_
        elif hasattr(model, 'coef_'):
            importance = abs(model.coef_)
        else:
            return None

        return pd.DataFrame({
            'feature': feature_names,
            'importance': importance
        }).sort_values('importance', ascending=False)

    def explain_with_shap(self):
        """使用SHAP解释模型"""
        df = self.feature_engineering()
        X = df.drop(['年份', '小麦产量(万吨)', '玉米产量(万吨)', '大豆产量(万吨)'], axis=1, errors='ignore')

        # 创建SHAP解释器
        explainer = shap.TreeExplainer(self.best_model)
        shap_values = explainer.shap_values(X)

        # 创建SHAP摘要图
        shap.summary_plot(shap_values, X, plot_type="bar")

        return shap_values