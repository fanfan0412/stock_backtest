# Commented out IPython magic to ensure Python compatibility.
from datetime import date, datetime
from backtesting import Backtest, Strategy #引入回測和交易策略功能
from backtesting.lib import crossover #引入判斷均線交會功能
from backtesting.test import SMA #引入繪製均線功能
import pandas as pd
import yfinance as yf
from datetime import date, datetime

import talib
import numpy as np
#visual
import matplotlib.pyplot as plt
import mplfinance as mpf
# %matplotlib inline
import seaborn as sns

pd.set_option('display.max_rows', 1000)
pd.set_option('display.max_columns', 1000)
pd.set_option('display.width', 1000)

class DK_value(Strategy): #交易策略命名為SDK_value，以DK線作為判斷交易
    d_value = 1
    k_value = 1

    def init(self):
        self.d_line = self.I(SMA, self.data.d, self.d_value, plot = False) #定義第一條線為d_line，使用backtesting.py的SMA功能算繪
        self.k_line = self.I(SMA, self.data.k, self.k_value, plot = False) #定義第二條線為k_line，使用backtesting.py的SMA功能算繪

    def next(self):
        if crossover(self.d_line, self.k_line) : #如果d線衝上k線，表示近期是上漲的，則買入
            self.buy()
        elif crossover(self.k_line, self.d_line) : #如果k線再與d線交叉，表示開始下跌了，則賣出
            self.sell()

class MACD_value(Strategy):    #交易策略命名為MACD_value，以DK線作為判斷交易
    short_win = 12  # 計算MACD的三個參數
    long_win = 26
    macd_win = 20

    def init(self):
        self.dif, self.dea, self.MACD = talib.MACD(self.data.Close, fastperiod = self.short_win, slowperiod = self.long_win, signalperiod = self.macd_win) # 計算 dif dea macd值
        self.dif_line = self.I(SMA, self.dif, 1, plot = False)  # 第一條線為dif_line，使用backtesting.py的SMA功能算繪
        self.dea_line = self.I(SMA, self.dea, 1, plot = False)  # 第一條線為dea_line，使用backtesting.py的SMA功能算繪
           
    def next(self):
        if crossover(self.dif_line, self.dea_line):  # 買入條件：DIFF上穿DEA金叉買入
            self.buy()
        elif crossover(self.dea_line, self.dif_line):  # 賣出條件：DIFF 下穿DEA死叉賣出 
            self.sell()

class SMA_value(Strategy): #交易策略命名為SMA_value，以SMA線作為判斷交易
    n1 = 5 # 定義短均線的週期
    n2 = 20 # 定義長均線的週期
    
    def init(self):
        self.sma1 = self.I(SMA, self.data.Close, self.n1, overlay = True) # 第一條均線為sma1，使用backtesting.py的SMA功能算繪
        self.sma2 = self.I(SMA, self.data.Close, self.n2, overlay = True) # 第一條均線為sma2，使用backtesting.py的SMA功能算繪

    def next(self):
        if  crossover(self.sma1, self.sma2): #如果短均線線衝上常均線，表示近期是上漲的，則買入
            self.buy()
        elif  crossover(self.sma2, self.sma1): #如果短均線再與長均線交叉，表示開始下跌了，則賣出
            self.sell()

class RSI_value(Strategy):    #交易策略命名為RSI_value，以RSI線作為判斷交易
    upper = 80
    lower = 20
    timeperiod = 14   # RSI線的三個參數
    count = 0    
    
    def init(self):
        self.rsi = talib.RSI(self.data.Close , self.timeperiod) #計算RSI的值
           
    def next(self):             
        if self.rsi[self.count] > self.upper : #如果RSI值大於最高界線，表示近期是上漲的，則買入
            self.buy()
        elif self.rsi[self.count] < self.lower : #如果RSI值小於最低界線，表示開始下跌了，則賣出
            self.sell()
        self.count += 1

class SMA_DK(Strategy): #同時考慮 SMA線 和 DK線 兩個指標
    n1 = 5
    n2 = 20

    def init(self):
        self.sma1 = self.I(SMA, self.data.Close, self.n1, overlay = True)
        self.sma2 = self.I(SMA, self.data.Close, self.n2, overlay = True)       
        self.d_line = self.I(SMA, self.data.d, 1, plot = False) 
        self.k_line = self.I(SMA, self.data.k, 1, plot = False) 

    def next(self):
        if crossover(self.d_line, self.k_line)  or crossover(self.sma1, self.sma2): 
            self.buy()
        elif crossover(self.k_line, self.d_line) or crossover(self.sma2, self.sma1): 
            self.sell()

class SMA_MACD(Strategy): #同時考慮 SMA線 和 MACD線 兩個指標
    n1 = 5
    n2 = 20
    short_win = 12
    long_win = 26
    macd_win = 20

    def init(self):
        self.sma1 = self.I(SMA, self.data.Close, self.n1, overlay = True)
        self.sma2 = self.I(SMA, self.data.Close, self.n2, overlay = True)
        self.dif, self.dea, self.MACD = talib.MACD(self.data.Close, fastperiod = self.short_win, slowperiod = self.long_win, signalperiod = self.macd_win)
        self.dif_line = self.I(SMA, self.dif, 1, plot = False)
        self.dea_line = self.I(SMA, self.dea, 1, plot = False)       

    def next(self):
        if crossover(self.dif_line, self.dea_line)  or crossover(self.sma1, self.sma2): 
            self.buy()
        elif crossover(self.dea_line, self.dif_line) or crossover(self.sma2, self.sma1): 
            self.sell()

class SMA_RSI(Strategy): #同時考慮 SMA線 和 RSI線 兩個指標
    n1 = 5
    n2 = 20
    upper = 80
    lower = 20
    timeperiod = 14   
    count = 0    


    def init(self):
        self.sma1 = self.I(SMA, self.data.Close, self.n1, overlay = True)
        self.sma2 = self.I(SMA, self.data.Close, self.n2, overlay = True)       
        self.rsi = talib.RSI(self.data.Close , self.timeperiod)

    def next(self):
        if self.rsi[self.count] > self.upper   or crossover(self.sma1, self.sma2): #如果周線衝上月線，表示近期是上漲的，則買入
            self.buy()
        elif self.rsi[self.count] < self.lower  or crossover(self.sma2, self.sma1): #如果周線再與月線交叉，表示開始下跌了，則賣
            self.sell()
        self.count += 1

"""# 抓取股票資料，並進行回測
得到股票資料後，再依照backtesting模組進行回測
帶入先前定義的策略，並進行最佳 畫，每一個結果會包含


*   Start       起始時間
*  End          結束時間
* Duration                     經過天數
* List Exposure [%]                           投資比率
* Equity Final                      最終資產
* Equity Peak                        最高資產
* Return [%]                             報酬率
* Buy & Hold Return [%]                 買入持有報酬率
* Max. Drawdown [%]                     最大交易回落
* Avg. Drawdown [%]                      平均交易回落
* Max. Drawdown Duration       最長交易回落期間
* Avg. Drawdown Duration        平均交易回落期間
* Trades                                   交易次數
* Win Rate [%]                             勝率
* Best Trade [%]                          最好交易報酬率
* Worst Trade [%]                        最差交易報酬率
* Avg. Trade [%]                          平均交易報酬率
* Max. Trade Duration           最長交易間隔
* Avg. Trade Duration            平均交易間隔
* Expectancy [%]                         期望值
* SQN                                   系統品質指標
* Sharpe Ratio                          夏普比率
* Sortino Ratio                         索丁諾比率
* Calmar Ratio                         卡瑪比率
* _strategy                             使用策略名稱

"""

class Stock: # 股票資料
    def __init__(self, stock_no, start, end):
        self.stock_no = stock_no
        self.start = start
        self.end = end

    def get_stock_data(self):
        start_time = datetime.strptime(str(self.start), '%Y%m%d')
        end_time = datetime.strptime(str(self.end), '%Y%m%d')
        data = yf.download(self.stock_no, start_time, end_time)  # 依據時間 股票代碼抓取yahoo finance上的資料
        df = pd.DataFrame(data = data, columns = ["Open", "High", "Low", "Close", "Adj Close", "Volume"])
        df.index = pd.to_datetime(df.index)
        df = df.drop(["Adj Close"], axis = 1)
        df['k'], df['d'] = talib.STOCH(df['High'], df['Low'], df['Close'], fastk_period=9, slowk_period=3, slowk_matype=1, slowd_period=3, slowd_matype=1)  # 增加K D值
        df = df.interpolate()   #CSV檔案中若有缺漏，會使用內插法自動補值，不一定需要的功能
        df.index = pd.to_datetime(df.index) 
        self.df = df
        file_name = f"{self.stock_no} {start_time} to {end_time}.csv"
        df.to_csv(file_name)

    def backtest_data(self):  # 進行股票回測
        # 每個策略各自的最佳化參數
        kwargs = [None,       
          dict(n1 = range(5, 50, 5), n2 = range(10, 120 ,5), maximize ='SQN', constraint = lambda p: p.n1 < p.n2 ),
          dict(short_win = range(6, 30, 3), long_win = range(18, 44, 3), macd_win = range(6, 22, 3), maximize ='SQN', constraint = lambda p: p.short_win < p.long_win), 
          dict(upper = range(70, 91, 3), lower = range(10, 31, 3), timeperiod = range(12, 26, 3), maximize ='SQN', constraint = lambda p: p.lower < p.upper),
          dict(n1 = range(5, 50, 5), n2 = range(10, 120 ,5), maximize ='SQN', constraint = lambda p: p.n1 < p.n2 ),
          dict(n1 = range(5, 50, 5), n2 = range(10, 120 ,5), maximize ='SQN', constraint = lambda p: p.n1 < p.n2 ),
          dict(n1 = range(5, 50, 5), n2 = range(10, 120 ,5), maximize ='SQN', constraint = lambda p: p.n1 < p.n2 )

          ] #最佳化目標為SQN最大化 (判斷回測系統的好壞)
    
        all_methods = [DK_value,  SMA_value, MACD_value, RSI_value, SMA_DK, SMA_MACD, SMA_RSI] # 所有定義的策略
        method_names = ["DK線判斷", "SMA線判斷", "MACD線判斷", "RSI值判斷", "同時考慮DK和SMA", "同時考慮MACD和SMA", "同時考慮RSI和SMA"]

        test_df = pd.DataFrame()
        for idx, method in enumerate(all_methods):
            test = Backtest(self.df, method, cash= 10000, commission=.002)  # 輸入股票資料 策略方式 投資金額 手續費
            result = test.run() #    得到回測後原始結果
            if idx != 0:
                opt_result = test.optimize(**kwargs[idx]) # 調整參數，得到最佳化的結果
                test_df[method_names[idx]] = opt_result
            else:
                test_df[method_names[idx]] = result
        self.test_df = test_df

one = Stock("2330.Tw", "20210101", "20220601") #以台積電股票為例
one.get_stock_data()
one.backtest_data()

one.test_df # 各種策略的分析結果

stock_id = "2317.TW"
mc = mpf.make_marketcolors(up='r', down='g', inherit=True)     # 長短均線 KD線圖
s  = mpf.make_mpf_style(base_mpf_style='yahoo', marketcolors=mc)
add_plot =[mpf.make_addplot(one.df["k"],panel= 2,color = "orange"),
          mpf.make_addplot(one.df["d"],panel= 2,color = "blue")]
kwargs = dict(type='candle', mav=(5,10), volume = True, figsize=(20, 10), title = one.stock_no, style=s, addplot=add_plot)

mpf.plot(one.df, **kwargs)