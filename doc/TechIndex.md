# 技術指標分類與說明

## 1. 移動平均線 (Moving Averages)
- **指標**：
  - `ma1_norm`, `ma2_norm`, `ma3_norm`, `ma4_norm`, `ma5_norm`：不同時間週期的移動平均線。
  - `ma1_slope_norm`, `ma2_slope_norm`, `ma3_slope_norm`, `ma4_slope_norm`, `ma5_slope_norm`：移動平均線的斜率。

## 2. 成交量相關指標 (Volume-related Indicators)
- **指標**：
  - `volume`：原始成交量。
  - `obv_norm`：平衡成交量 (On-Balance Volume)。
  - `mv1_norm`, `mv2_norm`, `mv3_norm`：不同時間週期的移動成交量。
  - `mv1_slope_norm`, `mv2_slope_norm`, `mv3_slope_norm`：移動成交量的斜率。
  - `volume_concentration_norm`, `volume_force_norm`, `volume_force_ma_norm`：成交量集中度、成交量力量及其移動平均。

## 3. 波動率和價格範圍指標 (Volatility and Price Range Indicators)
- **指標**：
  - `atr_norm`, `atr_change_norm`：平均真實範圍 (Average True Range) 及其變化。
  - `bb_upper_norm`, `bb_middle_norm`, `bb_lower_norm`, `bb_width_norm`：布林帶的上軌、中軌、下軌和寬度。

## 4. 動量指標 (Momentum Indicators)
- **指標**：
  - `williams_r_norm`：威廉指標 (Williams %R)。
  - `cci_norm`：商品通道指數 (Commodity Channel Index)。
  - `roc_norm`：變動率 (Rate of Change)。
  - `ppo_norm`：百分比價格振盪器 (Percentage Price Oscillator)。
  - `momentum_norm`：動量指標。

## 5. 價格關係指標 (Price Relationship Indicators)
- **指標**：
  - `hl_ratio_norm`：高低價比率。
  - `gap_norm`, `gap_percent_norm`：價格跳空及其百分比。

## 6. 趨勢指標 (Trend Indicators)
- **指標**：
  - `adx_norm`：平均方向指數 (Average Directional Index)。
  - `trend_strength_norm`：趨勢強度。
  - `ma_divergence_norm`：移動平均線背離。

## 7. 相對強弱指標 (Relative Strength Index)
- **指標**：
  - `rsi_5_norm`, `rsi_14_norm`：5日和14日的相對強弱指數。
  - `rsi_divergence_norm`：相對強弱指數背離。

## 8. K線形態指標 (Candlestick Pattern Indicators)
- **指標**：
  - `cdl_engulfing_norm`, `cdl_hammer_norm`, `cdl_shooting_star_norm`：吞噬形態、錘子線、射擊之星。

## 9. 其他指標 (Other Indicators)
- **指標**：
  - `rsi_norm`, `k_norm`, `d_norm`, `j_norm`：相對強弱指數、隨機指標的K值、D值、J值。
  - `macd_norm`, `macd_signal_norm`, `macd_hist_norm`, `macd_slope_norm`：MACD、信號線、柱狀圖及其斜率。
  - `di_plus_norm`, `di_minus_norm`：正向指標和負向指標。
  - `obv_norm_norm`：平衡成交量的標準化值。
  - `k_length_norm`, `k_upper_norm`, `k_lower_norm`：K線長度、上影線、下影線。
  - `d3_pattern_norm`, `td_pattern_norm`, `vp_pattern_norm`：三日形態、TD序列、VP形態。
  - `last_high1_norm`, `last_high2_norm`, `last_low1_norm`, `last_low2_norm`：最近的高點和低點。
  - `bar_qty_norm`：K線數量。

---

## 總結
這些技術指標涵蓋了廣泛的市場分析工具，從移動平均線到K線形態，為交易策略提供了豐富的數據支持。  
**混合方法**（如結合機器學習預測與強化學習執行）能同時利用靜態預測能力和動態適應性，適合非平穩的金融市場。