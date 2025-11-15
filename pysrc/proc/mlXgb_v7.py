import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import mplcursors
import pandas as pd
import numpy as np
import os
# import xgboost as xgb
from xgboost import XGBRegressor,callback
import mlAnalysis_v7 as mlAns
import stkNoManager
from prettytable import PrettyTable
from sklearn.preprocessing import StandardScaler
import datetime as dt
import yfinance as yf
from stkNoManager import getStkList
pd.set_option('display.max_rows', 1000)
pd.set_option('display.max_columns', 1000)
pd.set_option('display.expand_frame_repr', False)
pd.set_option('future.no_silent_downcasting', True)
np.set_printoptions(threshold=np.inf)


np.set_printoptions(formatter={'float': '{: .2f}'.format})
dataPath = 'XGB/MIN'
targetLabels = ['nClose','nRange', 'nRangeSum', 'rCountSum']
pridictPeriod = 3

def preProcessData(ticker=2317,interval='60m',dataGetNumber=200):
    tikerList = getStkList()
    sticker = tikerList[tikerList['no'] == int(ticker)]
    start = dt.date.today() - pd.Timedelta(days=dataGetNumber)
    sData = yf.download(sticker['sno'].values[0],start=start, interval=interval)
    sData = sData.reset_index()
    if interval not in ['1d', '5d', '1wk', '1mo', '3mo']:
      sData = sData.rename(columns={'Datetime': 'Date'})
    # sData.to_csv(f'{dataPath}/{ticker}.csv')
    df = mlAns.Analysis(sData)

    train_period = pd.to_datetime(dt.date.today() - dt.timedelta(days=8))

    isTrain = df['Date'] <= train_period

    dropColumns = targetLabels + ['Date','Industry','Type','ticker']
    x = df.drop(dropColumns, axis=1, errors='ignore')
    y = df[targetLabels]

    xTrain = x[isTrain].to_numpy()
    yTrain = y[isTrain].to_numpy()
    xTest = x[~isTrain].to_numpy()
    yTest = y[~isTrain].to_numpy()

    scaler = StandardScaler()
    xTrain = scaler.fit_transform(xTrain)
    xTest = scaler.transform(xTest)

    scale = scaler.scale_
    mean = scaler.mean_

    np.savez(os.path.join(dataPath, f'{ticker}_{interval}_XgbModelData.npz'),
             x_train=xTrain, x_test=xTest, y_train=yTrain, y_test=yTest,scale=scale,mean=mean)

    print(f'{ticker} 資料預處理完成')

def trainModel(ticker, dataPath):
    # 設置參數
    params = {
        'objective': 'reg:squarederror',  # 回歸任務
        'eval_metric': 'rmse',  # 評估指標
        'learning_rate': 0.01,  # 學習率，控制模型訓練的速度
        'max_depth': 10,  # 樹的最大深度
        'subsample': 1,  # 隨機選擇的樣本比例
        'colsample_bytree': 1,  # 隨機選擇的特徵比例
        'n_estimators': 10000,  # 基樹的數量
        'seed': 80  # 隨機種子，便於重現結果
    }
    early_stopping_rounds = 50  # 如果50輪內沒有改善，則提前停止
    eval_callback = [
        callback.EarlyStopping(
            rounds=early_stopping_rounds,
            metric_name='rmse',
            save_best=True,
        ),
        callback.EvaluationMonitor(period=100)  # 每10輪打印一次訓練信息
    ]

    now = pd.Timestamp.now()
    print(f'開始訓練模型：{now}')
    # 定義訓練模型的參數
    # 讀取數據
    modelData = np.load(os.path.join(dataPath, f'{ticker}_{interval}_XgbModelData.npz'), allow_pickle=True)
    x_train = modelData['x_train']
    y_train = modelData['y_train']

    xgb_model = XGBRegressor(**params)

    # xgb_model = XGBRegressor(params)
    # 對每個目標訓練一個模型
    models = {}
    for i, target in enumerate(targetLabels):
        if target == 'nClose':
            params['scale_pos_weight'] = 50 * len(y_train[:, i]) / np.sum(y_train[:, i] == 0)
        elif target == 'nRange':
            params['scale_pos_weight'] = 2 * len(y_train[:, i]) / np.sum(y_train[:, i] == 0)
        elif target == 'nRangeSum':
            params['scale_pos_weight'] = 1 * len(y_train[:, i]) / np.sum(y_train[:, i] == 0)
        elif target == 'rCountSum':
            params['scale_pos_weight'] = 10 * len(y_train[:, i]) / np.sum(y_train[:, i] == 0)
        xgb_model.set_params(**params)
        xgb_model.fit(x_train, y_train[:, i], eval_set=[(x_train, y_train[:, i])],verbose=200 )  # 針對每個目標進行訓練
        models[target] = xgb_model
        # 儲存模型 #


        # xgb_model = xgb_model.best_iteration
        xgb_model.save_model(f'{dataPath}/{ticker}_{target}_{interval}_xgb_model.json')
    print(f'\n {ticker} 模型訓練完成')
    print(f'總共執行時間：{pd.Timestamp.now() - now}')
    print(f'模型儲存位置：{os.path.join(dataPath, f"{ticker}_{interval}_xgb_model.json")}')

def backTest(ticker):
    # 使用 MultiOutputRegressor 確保可以處理多個目標
    # 初始化結果存儲
    predictions = {}
    # 讀取測試數據
    modelData = np.load(os.path.join(dataPath, f'{ticker}_{interval}_XgbModelData.npz'), allow_pickle=True)
    x_test = modelData['x_test']
    # x_test = x_test[x_test[:, 0] == 2317]
    y_test = modelData['y_test']
    
    # dates = modelData['dates']  # 讀取日期資訊
    reColumns = []
    # 遍歷每個目標變數，加載相應的模型
    i = 1
    predictions = pd.DataFrame()
    for target in targetLabels:
        xgb_model = XGBRegressor()
        xgb_model.load_model(f'{dataPath}/{ticker}_{target}_{interval}_xgb_model.json')
    
        # 預測
        y_prediction = xgb_model.predict(x_test)
    
        # 保存每個目標的回測結果
        predictions[f'{target}_pdc'] = y_prediction
        predictions[f'{target}'] = y_test[:,i-1:i]
        i += 1


    df_result = predictions.dropna()

    print(df_result)
    
    # 計算標準差、變異數和平均絕對偏差
    evaluation_results = []
    for target in targetLabels:
        target_name = {'nClose': '收盤價', 'nRange': '漲跌幅', 'nRangeSum': f'未來漲跌值-{pridictPeriod}期',
                       'rCountSum': f'未來漲跌次數-{pridictPeriod}期'}.get(target)
    
        actual_values = df_result[target].values
        predicted_values = df_result[f'{target}_pdc'].values
    
        range_value = np.where(actual_values != 0, (predicted_values - actual_values) / actual_values * 100,
                               predicted_values * 100)
    
        # 計算評估指標
        std_dev = np.std(range_value)
        variance = np.var(range_value)
        mad = np.mean(np.abs(range_value - np.mean(range_value)))
    
        # 將每個評估指標存儲到字典
        evaluation_results.append({
            '目標值': target_name,
            '標準差': std_dev,
            '變異數': variance,
            '平均絕對偏差': mad,
            '平均誤差(%)': range_value.mean()
        })



        # 將結果轉換成 DataFrame
        evaluation_df = pd.DataFrame(evaluation_results)

        table = PrettyTable()
        table.field_names = ['目標值', '標準差', '變異數', '平均絕對偏差', '平均誤差(%)']

        # 打印結果
        for row in evaluation_df.itertuples():
            table.add_row(row[1:])
    print(f"\n {ticker} 週期為{interval}模型回測結果")
    print(table)
    plot_result(df_result)


def predictTrack(ticker,interval,dataGetNumber=200):
    now_date =pd.Timestamp.now().strftime('%Y-%m-%d')
    tikerList = getStkList()
    sticker = tikerList[tikerList['no'] == int(ticker)]

    start = dt.date.today() - pd.Timedelta(days=dataGetNumber)
    xgbModel = []

    for target in targetLabels:
        xgb_model = XGBRegressor()  # 每次迭代創建新實例
        xgb_model.load_model(f'{dataPath}/{ticker}_{target}_{interval}_xgb_model.json')
        xgbModel.append(xgb_model)  # 使用 .append() 將模型加入列表

    dropColumns = targetLabels +  ['Date','Industry','Type','twOpen',
       'twHigh', 'twLow', 'twClose', 'twAdjClose', 'twVolume']

    df = yf.download(sticker['sno'].values[0], start, interval=interval)
    df = df.reset_index()
    if pd.Timestamp.now().hour < 15:
        df = df.iloc[:-1]
    if interval not in ['1d', '5d', '1wk', '1mo', '3mo']:
        time_period = 5
    else:
        time_period = 30
    df = df.rename(columns={'Datetime': 'Date'})
    df = mlAns.Analysis(df,type='track')# [predictDate].to_numpy()  # 預測基礎特征數據
    # df = df.drop(df.index[-1])
    trace_period = pd.to_datetime(dt.date.today() - dt.timedelta(days=time_period))
    df = df[df['Date'] >= trace_period]

    # 初始化結果存儲
    predictions = {}
    modelData = np.load(os.path.join(dataPath, f'{ticker}_{interval}_XgbModelData.npz'), allow_pickle=True)
    scaler = StandardScaler()
    scaler.scale_ = modelData['scale']
    scaler.mean_ = modelData['mean']

    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.fillna(0)
    ndf = pd.DataFrame(columns=['Date', 'Close','nRange'] )

    j = 0
    for i in df.iterrows():

        try:
           x_predict = df.loc[df['Date'] == i[1]['Date']]
           x_predict = x_predict.drop(dropColumns + ['Date'], axis=1, errors='ignore').to_numpy()
           x_predict = scaler.transform(x_predict) # 資料正規化
           ndf.at[i[0], 'Date'] = pd.to_datetime(i[1]['Date'])
           ndf.at[i[0], 'Close'] = df['Close'].loc[i[0]]
           ndf.at[i[0], 'nClose'] = df['Close'].loc[i[0]+1]
           ndf.at[i[0], 'nRange'] = df['nRange'].loc[i[0]]
           m = 0
           for target in targetLabels:
               xgb_model = xgbModel[m]
               y_prediction = xgb_model.predict(x_predict)

               ndf.at[i[0], f'{target}_pdc'] =  y_prediction
               m += 1
           ndf['nClose_pdc'] = ndf['Close'] * (1 + ndf['nRange_pdc'] )
           ndf['rDiffClose'] =((ndf['nRange_pdc'] - ndf['nRange']) / ndf['nRange'] )
           ndf = pd.concat([ndf])
        except Exception as e:
            print(e.args[0])
            pass
    ndf.dropna(inplace=True )
    drowDf = ndf
    ndf.to_csv(f'Data/Min/{ticker}_pdc.csv', index=False)

    print(f'\n {ticker} 預測追蹤結果，測試週期為{interval}')
    ndf = ndf.rename(columns={'Date':'預測日期','Close':'當期收盤','nClose':'下期收盤','nClose_pdc': '預測收盤', 'rDiffClose':'誤差率%','nRange_pdc': '預測漲跌幅%',  'nRange': '下期漲跌幅%',
                              'nRangeSum_pdc': f'未來{pridictPeriod}期漲跌值%',
                     'rCountSum_pdc': f'未來{pridictPeriod}期漲跌次數'})
    ndf['當期收盤'] = ndf['當期收盤'].map('{:.2f}'.format)
    ndf['下期收盤'] = ndf['下期收盤'].map('{:.2f}'.format)
    ndf['預測收盤'] = ndf['預測收盤'].map('{:.2f}'.format)
    ndf['誤差率%'] = ndf['誤差率%'].map(lambda x: '{:.2%}'.format(x))
    ndf['預測漲跌幅%'] = ndf['預測漲跌幅%'].map(lambda x: '{:.2%}'.format(x))
    ndf['下期漲跌幅%'] = ndf['下期漲跌幅%'].map(lambda x: '{:.2%}'.format(x))
    ndf[f'未來{pridictPeriod}期漲跌值%'] = ndf[f'未來{pridictPeriod}期漲跌值%'].map(lambda x: '{:.2%}'.format(x))
    ndf[f'未來{pridictPeriod}期漲跌次數'] = ndf[f'未來{pridictPeriod}期漲跌次數'].map('{:.1f}'.format)

    show_columns = ['預測日期','當期收盤','預測收盤','下期收盤','誤差率%','預測漲跌幅%','下期漲跌幅%', f'未來{pridictPeriod}期漲跌值%', f'未來{pridictPeriod}期漲跌次數']
    ndf = ndf[show_columns]

    table = PrettyTable()
    table.field_names = show_columns
    # 打印結果
    for row in ndf.itertuples():
        table.add_row(row[1:])
    print(table)
    plot_result(drowDf,type='track')

def plot_result(df_result,type='back'):
    plt.figure(figsize=(30, 10))
    target_list = targetLabels
    if type != 'back':
        target_list = ['Close', 'nRange', 'nRangeSum', 'rCountSum']
        df_result.set_index('Date', inplace=True)
    closeCol = target_list[0]
    # 左軸用於 'nClose' 目標變數
    ax1 = plt.gca()
    ax1.set_ylim(df_result[f'{closeCol}'].min() * 0.95, df_result[f'{closeCol}'].max() * 1.05)
    ax1.plot(df_result.index, df_result[f'{closeCol}'], label='Actual Target Close', marker='x', linestyle='-', color='blue')
    ax1.plot(df_result.index, df_result['nClose_pdc'], label='Predicted Close', marker='o', linestyle='--', color='blue')
    ax1.set_xlabel('Data Index')
    ax1.set_ylabel('Close Value', color='blue')
    ax1.tick_params(axis='y', labelcolor='blue')

    # 右軸用於其他目標變數
    ax2 = ax1.twinx()



    for target in target_list:
        if target not in [f'{closeCol}', 'rCountSum','nRangeSum']:
            ax2.plot(df_result.index, df_result[target], label=f'Actual {target[1:]}', marker='x', linestyle='-', alpha=0.3)
            ax2.plot(df_result.index, df_result[f'{target}_pdc'], label=f'Predicted {target[1:]}', marker='o', linestyle='--', alpha=0.5)

    ax2.set_ylabel('Other Values')
    ax2.tick_params(axis='y')
    ax2.set_ylim(-.5, 0.1)
    ax1.xaxis.set_major_locator(mdates.DayLocator(interval=8))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))

    # 統一圖例
    lines, labels = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax2.legend(lines + lines2, labels + labels2, loc='upper center', bbox_to_anchor=(0.5, -0.1), ncol=4)

    cursor = mplcursors.cursor(hover=True)

    # 用於存儲先前的線條
    previous_vline = None
    previous_hline = None

    @cursor.connect("add")
    def on_add(sel):
        nonlocal previous_vline, previous_hline  # 引用外部變量

        if previous_vline is not None:
            previous_vline.remove()  # 移除之前的垂直線
        if previous_hline is not None:
            previous_hline.remove()  # 移除之前的水平線

        # 取得滑鼠懸停的索引和相應的數據
        x_index = sel.target[0]  # 取得x軸數值（可能是日期或其他指標）

        # 獲取所有數據並格式化
        matched_row = df_result.loc[df_result.index == x_index]
        # print(df_result)
        if not matched_row.empty:
            all_data = matched_row.iloc[0]

            sel.annotation.set(text=f"Data:\n" + "\n".join([f"{col}: {all_data[col]:.2f}" for col in all_data.index]))

        sel.annotation.xy = sel.target
        sel.annotation.set_backgroundcolor((0.68, 0.85, 0.9, 0.8))  # RGBA格式
        sel.annotation.get_bbox_patch().set_alpha(0.8)

        # 添加新的垂直和水平線
        previous_vline = ax1.axvline(x=x_index, color='gray', linestyle='--', linewidth=0.5)
        previous_hline = ax1.axhline(y=sel.target[1], color='gray', linestyle='--', linewidth=0.5)

    plt.title('Comparison of Predicted and Actual Values')
    plt.show()
# 預測
def realPredict(ticker,interval,dataGetNumber=200):
    now_date = pd.Timestamp.now()
    tikerList = getStkList()
    sticker = tikerList[tikerList['no'] == int(ticker)]
    start = dt.date.today() - pd.Timedelta(days=dataGetNumber)
    if interval == '1d' and pd.Timestamp.now().hour < 15:
        end = now_date - pd.Timedelta(days=1)
    else :
        end = now_date

    xgbModel = []
    for target in targetLabels:
        xgb_model = XGBRegressor()  # 每次迭代創建新實例
        xgb_model.load_model(f'{dataPath}/{ticker}_{target}_{interval}_xgb_model.json')
        xgbModel.append(xgb_model)  # 使用 .append() 將模型加入列表

    dropColumns = targetLabels + ['Date', 'Industry', 'Type', 'twOpen',
                                  'twHigh', 'twLow', 'twClose', 'twAdjClose', 'twVolume']

    df = yf.download(sticker['sno'].values[0], start=start,interval=interval)
    df = df.reset_index()
    if pd.Timestamp.now().hour < 15 and pd.Timestamp.now().hour >= 9:
        df = df.iloc[:-1]

    if interval not in ['1d', '5d', '1wk', '1mo', '3mo']:
        time_period = 5
    else:
        time_period = 30
    df = df.rename(columns={'Datetime': 'Date'})
    df = mlAns.Analysis(df, type='track')  # [predictDate].to_numpy()  # 預測基礎特征數據
    # df0 = df.tail(2).head(1)
    df = df.tail(1)
    print(f'\n 最後一期資料: {pd.to_datetime(df['Date'].values[0])}，收盤價為: {df["Close"].values[0]:.2f},週期為{interval}')

    # 初始化結果存儲
    predictions = {}
    modelData = np.load(os.path.join(dataPath, f'{ticker}_{interval}_XgbModelData.npz'), allow_pickle=True)
    scaler = StandardScaler()
    scaler.scale_ = modelData['scale']
    scaler.mean_ = modelData['mean']
    x_predict = df.drop(dropColumns + ['Date'], axis=1, errors='ignore').to_numpy()
    x_predict = scaler.transform(x_predict)

    for target in targetLabels:
        xgb_model = XGBRegressor()
        xgb_model.load_model(f'{dataPath}/{ticker}_{target}_{interval}_xgb_model.json')

        # 預測
        y_prediction = xgb_model.predict(x_predict)

        # 保存每個目標的預測結果
        predictions[f'{target}_pdc'] = y_prediction

        # 將預測結果整合到 DataFrame 中

    df_result = pd.DataFrame(predictions)

    df_result['nClose_pdc'] = df['Close'].values[0] * (1 + df_result['nRange_pdc'])
    df_result = df_result.rename(columns={'nClose_pdc': '收盤價', 'nRange_pdc':'漲跌幅','nRangeSum_pdc':f'未來漲跌值-{pridictPeriod}期','rCountSum_pdc':f'未來漲跌次數-{pridictPeriod}期'})
    df_result['收盤價'] = df_result['收盤價'].map('{:.2f}'.format)
    df_result['漲跌幅'] = df_result['漲跌幅'].map('{:.4f}'.format)
    df_result[f'未來漲跌值-{pridictPeriod}期'] = df_result[f'未來漲跌值-{pridictPeriod}期'].map('{:.2f}'.format)
    df_result[f'未來漲跌次數-{pridictPeriod}期'] = df_result[f'未來漲跌次數-{pridictPeriod}期'].map('{:.1f}'.format)
    # print(df_result)
    table = PrettyTable()
    df_result = df_result[['收盤價', '漲跌幅', f'未來漲跌值-{pridictPeriod}期', f'未來漲跌次數-{pridictPeriod}期']]
    table.field_names = ['收盤價', '漲跌幅', f'未來漲跌值-{pridictPeriod}天', f'未來漲跌次數-{pridictPeriod}天']

    # 打印結果
    for row in df_result.itertuples():
        table.add_row(row[1:])
    print(f'\n {ticker} 週期為{interval}預測結果:')
    print(table)

def getRealData(ticker):
    try:
       sData = pd.read_csv(f'Data/{ticker}.csv', parse_dates=['Date'])
       # sData = sData.set_index('Date')

       sData = mlAns.Analysis(sData, type='predict',pridictPeriod=5)
       realData = sData.loc[sData['Date'] == date]
       # realData.loc[:, 'ticker'] = int(ticker)
       return realData
    except Exception as e:
        print(f"發生錯誤，暫時查不到資料，請確認是否有下載過資料: {e}")


def Data9999():
    stklist = stkNoManager.getStkList()
    # list = ['電機機械','電腦及週邊設備業','半導體業','電器電纜','電器電纜','電器電纜','光電業','其他電子業','其他電子業','油電燃氣業','通信網路業']
    #
    list = [2317]
    stklist = stklist[stklist['no'].isin(list)]

    ndf = pd.DataFrame()
    for i in stklist.itertuples():
        df = pd.read_csv(f'Data/{i.no}.csv', parse_dates=['Date'])
        df['ticker'] = int(i.no)
        df = mlAns.Analysis(df, type='model',pridictPeriod=5)
        ndf = pd.concat([ndf,df])

    ndf.to_csv(f'Data/{ticker}.csv')

def main(ticker, interval='60m',dataGetNumber=200 ,pridictPeriod=5):
    while True:
        menu = input('\n請選擇功能:\n1. 資料預處理\n2. 訓練模型\n3. 資料回測\n4. 資料預測（預設）\n5. 追蹤預測\n0. 退出\n =>') or '4'
        if menu == '0':  # 跳出回圈
            break

        elif menu == '1':
            preProcessData(ticker, interval=interval,dataGetNumber=dataGetNumber)

        elif menu == '2':
            confirm = input('是否繼續訓練模型?\n  (y/n) =>') or 'n'
            if confirm not in ('y', 'Y'):
                continue
            else:
                trainModel(ticker, dataPath)

        elif menu == '3':
            backTest(ticker)

        elif menu == '4':
            now = pd.Timestamp.now()
            realPredict(ticker,interval,dataGetNumber=dataGetNumber)
        elif menu == '5':
            now = pd.Timestamp.now()
            predictTrack(ticker, interval=interval,dataGetNumber=dataGetNumber)
        elif menu == 0:
            break


if __name__ == '__main__':
    ticker = '2317'
    name = '鴻海'
    interval = '1d'
    pridictPeriod = 5
    while True:
       ticker = input(f'請輸入股票代號:\n(預設為 {ticker}-{name}) =>') or ticker
       status, code, name = stkNoManager.checkStkNO(ticker) # 確認股票代號是否存在
       if status == False:
           print(f"股票代號:{ticker}不存在")
           continue
       else:
           print(f"股票代號:{ticker} 股票名稱:{name}")

       interval = input(f'請輸入資料頻率:\n 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo\n(預設為 {interval}) =>') or '1d'
       if interval == '1m':
            dataGetNumber = 7
       elif interval in ['5m', '15m', '30m']:
            dataGetNumber = 55
       elif interval in ['60m', '90m']:
            dataGetNumber = 600
       elif interval in ['1d']:
            dataGetNumber = 2000
       else:
           print(f"資料頻率:{interval} 錯誤,請重新輸入")
           continue

       main(ticker,interval=interval,dataGetNumber=dataGetNumber) # 進入主程式

       confirm = input('\n是否繼續查詢?\n  (y/n) =>') or 'n'
       if confirm not in ('y', 'Y'):
           break



