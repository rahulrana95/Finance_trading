"""Every fixed name and message in one place."""

SERVICE_NAME = "steady"
API_PREFIX = "/api"
DOCS_PATH = f"{API_PREFIX}/docs"
OPENAPI_PATH = f"{API_PREFIX}/openapi.json"
HEALTH_PATH = "/health"

ENV_PREFIX = "STEADY_"
DEFAULT_VERSION = "dev"
INDEX_FILE = "index.html"
STATUS_OK = "ok"

GZIP_MINIMUM_BYTES = 1024
ALL_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE"]

MSG_NOT_FOUND = "Not found"
MSG_INTERFACE_NOT_BUILT = "Interface is not built"

# --- prices ---
PRICE_HISTORY_START = "2015-06-01"

MSG_UNKNOWN_STOCK = "Unknown stock"

# --- public price source (unofficial; replaced by a broker feed later) ---
YAHOO_NAME = "Yahoo Finance daily close (unofficial)"
YAHOO_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
YAHOO_STOCK_SUFFIX = ".NS"
INDEX_PREFIX = "^"
YAHOO_USER_AGENT = "Mozilla/5.0 (compatible; steady/0.1)"
YAHOO_TIMEOUT_SECONDS = 15.0
PRICE_FETCH_ATTEMPTS = 2
MARKET_UTC_OFFSET_MINUTES = 330

# --- schedule (India time; exchange holidays are not known yet) ---
MARKET_TIMEZONE = "Asia/Kolkata"
MARKET_CLOSE = (15, 30)
SCHEDULE_DAYS = "mon-fri"

# --- database ---
POSTGRES_PREFIXES = ("postgres://", "postgresql://")
POSTGRES_DRIVER_PREFIX = "postgresql+psycopg://"
SQLITE_PREFIX = "sqlite"
MEMORY_SQLITE = "sqlite://"

# --- Drawdown Reversion (research logged 2026-11-20 to 2026-12-05 in BACKTEST_RESULTS.md) ---
SCREENS_PATH = "/algos/drawdown-reversion"
PRICES_PATH = "/prices"
UNIVERSE_FILE = "nifty500.json"
MARKET_SYMBOL = "^NSEI"
SCREEN_WINDOW_DAYS = 252  # falls are measured from the 1-year high
SCREEN_MIN_HISTORY = 120
SCREEN_LEVELS_PCT = (20.0, 25.0, 30.0, 35.0, 40.0, 50.0)
SCREEN_REARM_PCT = 10.0  # a new fall counts only after the stock was back within 10% of its high
MARKET_DOWN_PCT = 10.0  # "the whole market fell": the index is this far below its 1-year high
MARKET_DEEP_PCT = 15.0  # a deep market fall: the case with the best record
MARKET_FINE, MARKET_DOWN, MARKET_DEEP = "fine", "down", "deep"
MARKET_STATES = (MARKET_DEEP, MARKET_DOWN, MARKET_FINE)
CONFIDENCE_HIGH, CONFIDENCE_MEDIUM, CONFIDENCE_LOW = "high", "medium", "low"
CONFIDENCE_ORDER = {CONFIDENCE_HIGH: 0, CONFIDENCE_MEDIUM: 1, CONFIDENCE_LOW: 2}
HIGH_MIN_LEVEL_PCT = 25.0
DEMERGER_DROP_PCT = 35.0  # a one-day drop this large is usually a demerger or split
YEAR_DAYS = 252
HORIZON_MONTHS = (1, 3, 6, 12)
HORIZON_DAYS = (21, 63, 126, 252)  # trading days in 1, 3, 6 and 12 months
TARGETS_PCT = (5.0, 10.0, 20.0, 30.0, 40.0)  # rises from the buy price
KEY_TARGET_PCT = 20.0  # the owner's main target
GOOD_CHANCE_PCT = 85.0  # evidence counts in favour when this share rose 20% within a year
SIGNAL_LEVEL_PCT = 25.0  # past signals listed for the charts: 25%+ falls in a deep market fall
MARKET_SAMPLE_DAYS = 5  # one point a week for the market chart
FURTHER_FALL_PCT = 20.0
RECOVERY_YEARS = (3, 5, 10)  # recovery tables cover falls in the last 3, 5 and 10 years
MONTH_DAYS = 21  # trading days in a month
YEAR_LENGTH_DAYS = 365.25
SCREEN_WORKERS = 8
SCREEN_MAX_AGE_HOURS = 20
SCREEN_HOUR, SCREEN_MINUTE = 18, 30
SCREENER_JOB_ID = "screener"
SCREENER_START_JOB_ID = "screener-at-start"

# --- fundamentals (quality check for the screener) ---
YAHOO_FUNDAMENTALS_URL = (
    "https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{ticker}"
)
REVENUE_KEY, PROFIT_KEY, CASH_FLOW_KEY = (
    "annualTotalRevenue",
    "annualNetIncome",
    "annualOperatingCashFlow",
)
DEBT_KEY, EQUITY_KEY = "annualTotalDebt", "annualStockholdersEquity"
QUARTER_REVENUE_KEY, QUARTER_PROFIT_KEY = "quarterlyTotalRevenue", "quarterlyNetIncome"
SHARES_KEY = "annualOrdinarySharesNumber"
FUNDAMENTAL_KEYS = (
    REVENUE_KEY,
    PROFIT_KEY,
    CASH_FLOW_KEY,
    DEBT_KEY,
    EQUITY_KEY,
    QUARTER_REVENUE_KEY,
    QUARTER_PROFIT_KEY,
    SHARES_KEY,
)
FUNDAMENTALS_START = "2010-01-01"
QUALITY_YEARS = 4  # the source gives about four years of annual results
QUALITY_MIN_YEARS = 3
QUALITY_MIN_GROWTH_PCT = 8.0
QUALITY_REVENUE_DROP_PCT = 5.0
QUALITY_PROFIT_DROP_PCT = 10.0
FINANCIAL_INDUSTRY = "Financial Services"  # lenders carry debt by design, so it is not checked
WHY_MISSING = "Fewer than three years of results available"
WHY_LOSS = "A loss in at least one year"
WHY_SLOW_REVENUE = "Revenue grew less than 8% a year"
WHY_SLOW_PROFIT = "Profit grew less than 8% a year"
WHY_REVENUE_DROP = "Revenue fell 5% or more in a year"
WHY_PROFIT_DROP = "Profit fell 10% or more in a year"
WHY_CASH = "Cash from operations was negative in more than one year"
WHY_DEBT = "Debt is larger than shareholders' equity"
WHY_NO_DATA = "No financial results available"
FUNDAMENTALS_MAX_AGE_DAYS = 7
PRICE_REFETCH_OVERLAP_DAYS = 10  # refetch the last days too, in case the source corrected them

# --- why a stock fell (rules on public numbers, no AI) ---
LIQUIDITY_DAYS = 20  # average traded value and volume over the last month
NORMAL_VOLUME_DAYS = 50  # "normal" volume before a big one-day drop
BIG_DROPS = 3  # the largest one-day drops since the high
LARGE_CAP_RANK, MID_CAP_RANK = 100, 250  # SEBI-style ranks by market cap, within this list
SIZE_LARGE, SIZE_MID, SIZE_SMALL = "large", "mid", "small"
SECTOR_SHARE = 0.6  # the sector explains the fall when it fell at least 60% as much
PROFIT_HIT_PCT = 25.0  # profit down this much on a year ago counts as an earnings hit
REVENUE_HIT_PCT = 10.0
QUARTERS_A_YEAR = 4
STORED_CLOSE_FIELDS = 3  # day, close, volume
SHOCK_DROP_PCT = 10.0  # a one-day drop this large points to news (results, an order, a rule)
CAUSE_SECTOR, CAUSE_EARNINGS, CAUSE_SHOCK, CAUSE_VALUATION = (
    "sector",
    "earnings",
    "shock",
    "valuation",
)

# NSE index member lists (official files on the NSE archive, refreshed weekly)
NSE_INDEX_URL = "https://nsearchives.nseindia.com/content/indices/ind_{}list.csv"
INDEX_MAX_AGE_DAYS = 7
# Stocks with futures and options on NSE, with lot sizes. Treated as one more list.
NSE_FNO_URL = "https://nsearchives.nseindia.com/content/fo/fo_mktlots.csv"
FNO_KEY = "fo_mktlots"
FNO_NAME = "F&O stocks"
FNO_STOCKS_MARKER = "Derivatives on Individual Securities"
FNO_LOT_COLUMN = 2  # this month's lot; columns are underlying, symbol, then one per month
INDEXES_PATH = "/indices"
INDEX_FILES: tuple[tuple[str, str, str], ...] = (  # name, file key, group
    ("Nifty 50", "nifty50", "Broad"),
    ("Nifty Next 50", "niftynext50", "Broad"),
    ("Nifty 100", "nifty100", "Broad"),
    ("Nifty 200", "nifty200", "Broad"),
    ("Nifty 500", "nifty500", "Broad"),
    ("Nifty Midcap 100", "niftymidcap100", "Size"),
    ("Nifty Midcap 150", "niftymidcap150", "Size"),
    ("Nifty Smallcap 100", "niftysmallcap100", "Size"),
    ("Nifty Smallcap 250", "niftysmallcap250", "Size"),
    ("Nifty Bank", "niftybank", "Sector"),
    ("Nifty Financial Services", "niftyfinance", "Sector"),
    ("Nifty IT", "niftyit", "Sector"),
    ("Nifty Pharma", "niftypharma", "Sector"),
    ("Nifty Healthcare", "niftyhealthcare", "Sector"),
    ("Nifty Auto", "niftyauto", "Sector"),
    ("Nifty FMCG", "niftyfmcg", "Sector"),
    ("Nifty Metal", "niftymetal", "Sector"),
    ("Nifty Realty", "niftyrealty", "Sector"),
    ("Nifty Energy", "niftyenergy", "Sector"),
    ("Nifty Oil & Gas", "niftyoilgas", "Sector"),
    ("Nifty Media", "niftymedia", "Sector"),
    ("Nifty Consumer Durables", "niftyconsumerdurables", "Sector"),
    ("Nifty PSU Bank", "niftypsubank", "Theme"),
    ("Nifty PSE", "niftypse", "Theme"),
    ("Nifty CPSE", "niftycpse", "Theme"),
    ("Nifty Infrastructure", "niftyinfra", "Theme"),
    ("Nifty Commodities", "niftycommodities", "Theme"),
    ("Nifty MNC", "niftymnc", "Theme"),
    (FNO_NAME, FNO_KEY, "Derivatives"),
)

# Company logos: website from Yahoo's company profile, icon from Google's favicon service,
# both fetched by the server and kept in the database.
YAHOO_COOKIE_URL = "https://fc.yahoo.com"
YAHOO_CRUMB_URL = "https://query2.finance.yahoo.com/v1/test/getcrumb"
YAHOO_PROFILE_URL = "https://query2.finance.yahoo.com/v10/finance/quoteSummary/{}"
ICON_URL = "https://www.google.com/s2/favicons"
ICON_SIZE = 64
LOGO_MAX_AGE_DAYS = 30
LOGO_RETRY_DAYS = 7  # after a miss (no website or no icon), try again a week later
LOGOS_PATH = "/logos"
LOGO_CACHE_SECONDS = 7 * 24 * 3600

# Options paper agent. AGENTS.md section 1 applies in full; the v1 engine (fintrade) enforces it.
AGENT_PATH = "/agent"
AGENT_START_DAY = "2026-12-07"  # first trading day the paper agent trades (ISO date)
AGENT_CAPITAL_RUPEES = 100_000  # paper capital chosen by the owner; every limit is a % of it
AGENT_HORIZON_DAYS = 45  # expiries kept per day: next week's is all the agent may trade
AGENT_RUN_HOURS = "19,21,23"  # IST, weekdays: NSE posts the day's F&O file in the evening
AGENT_RUN_MINUTE = 15
AGENT_START_JOB_ID = "agent-start"
AGENT_JOB_ID = "agent-daily"
FILE_READY_HOUR = 18  # IST: before this, today's F&O file is not expected yet
FILE_READY_MINUTE = 30
AGENT_TARGET_DELTAS = ("0.08", "0.10", "0.12")
AGENT_WIDTHS = ("50", "100")  # hedge distance in points
AGENT_MIN_CONTRACTS = 1_000  # per leg, that day: thinner legs are not traded
MIN_CONVICTION = 50  # placeholder until 8+ weeks of paper results calibrate it
EXPOSURE_MARGIN_PCT = 2  # margin estimate: % of short legs' notional, plus the max loss
RUN_EVENT = "run"
KILL_SWITCH_EVENT = "kill_switch"
KILL_SWITCH_PATH = "/kill-switch"
OWNER_HEADER = "X-Steady-Admin"
MSG_ADMIN_ONLY = "Only the owner can turn the kill switch off"
DAILY_TIME_EXIT = "time exit: last daily run before the day before expiry"

# Live charts and recorded periods
CANDLES_PATH = "/candles"
SYMBOLS_PATH = "/symbols"
SNAPSHOTS_PATH = "/snapshots"
# interval -> (Yahoo interval, Yahoo range): the most history Yahoo gives for each
CHART_INTERVALS = {
    "1m": ("1m", "5d"),
    "5m": ("5m", "60d"),
    "15m": ("15m", "60d"),
    "1h": ("60m", "730d"),
    "1d": ("1d", "max"),
    "1wk": ("1wk", "max"),
}
INTRADAY_CACHE_SECONDS = 20  # charts poll; one fetch serves every viewer for this long
DAILY_CACHE_SECONDS = 300
CHART_INDICES = (
    ("^NSEI", "Nifty 50"),
    ("^NSEBANK", "Nifty Bank"),
    ("^BSESN", "Sensex"),
    ("^CNXIT", "Nifty IT"),
)
SNAPSHOT_MAX_ROWS = 5_000
SNAPSHOT_MAX_COLUMNS = 80
SNAPSHOT_NAME_MAX = 80
SNAPSHOT_NOTE_MAX = 1_000
YAHOO_DELAYED_NAME = "Yahoo Finance (delayed, unofficial)"
CHART_HISTORY_START = 946_684_800  # 2000-01-01 UTC, in seconds: the start of long charts

# --- live signals: buy / exit recommendations on three horizons, paper trades (T4.28) ---
# AGENTS.md section 10: Nifty 500 shares only, delivery (no intraday: a trade is held to at
# least the next trading day), long only (a "sell" is an exit), Rs 20 L paper capital, at
# most 5% per stock and 2 stocks per industry.
SIGNALS_PATH = "/signals"
SIGNALS_JOB_ID = "signals"
SIGNALS_EVERY_MINUTES = 5
SIGNALS_CRON_HOURS = "9-15"
MARKET_OPEN = (9, 15)
SIGNALS_CAPITAL_RUPEES = 2_000_000
SIGNALS_MAX_STOCK_PCT = 5.0
SIGNALS_MAX_PER_INDUSTRY = 2
SIGNALS_RISK_PER_TRADE_PCT = 0.5  # rupees lost at the stop, as % of capital
SIGNALS_MAX_QUOTE_AGE_SECONDS = 300  # older prices: no new trades (exits still allowed)
SIGNALS_BAR_HISTORY = 260  # daily bars the rules need (one year)
SIGNALS_DAILY_INTERVAL = "1d"
SIGNALS_MARKET_SYMBOL = "^NSEI"
SIGNALS_RECENT_CLOSED = 100
SIGNAL_BUY_EVENT = "signal_buy"
SIGNAL_EXIT_EVENT = "signal_exit"
SIGNAL_CHECK_EVENT = "signal_check"

# horizon: (label, max trading days held)
HORIZON_SHORT = "short"
HORIZON_MEDIUM = "medium"
HORIZON_LONG = "long"
HORIZON_MAX_DAYS = {HORIZON_SHORT: 7, HORIZON_MEDIUM: 63, HORIZON_LONG: 168}
HORIZON_LABELS = {
    HORIZON_SHORT: "Short term (1 to 7 trading days)",
    HORIZON_MEDIUM: "Medium term (1 day to 3 months)",
    HORIZON_LONG: "Long term (3 to 8 months)",
}

# short: breakout in an uptrend
SHORT_BREAKOUT_DAYS = 10
SHORT_RSI_BAND = (55.0, 75.0)
SHORT_STOP_ATR = 1.5
SHORT_TARGET_R = 2.0
# medium: pullback to the 20-day average inside a strong 3-month trend
MEDIUM_MIN_RISE_PCT = 10.0
MEDIUM_RISE_DAYS = 63
MEDIUM_PULLBACK_PCT = 3.0
MEDIUM_RSI_BAND = (40.0, 60.0)
MEDIUM_STOP_ATR = 2.5
MEDIUM_TARGET_R = 3.0
# long: 6-month momentum near the 1-year high, market in an uptrend
LONG_MOMENTUM_DAYS = 126
LONG_SKIP_DAYS = 21
LONG_MIN_MOMENTUM_PCT = 20.0
LONG_NEAR_HIGH_PCT = 15.0
LONG_STOP_PCT = 15.0
LONG_TARGET_PCT = 40.0
# indicator lengths
EMA_FAST, EMA_MID, EMA_SLOW = 20, 50, 200
RSI_DAYS = 14
ATR_DAYS = 14
YEAR_DAYS = 252

EXIT_STOP = "stop"
EXIT_TARGET = "target"
EXIT_TIME = "time"
EXIT_SIGNAL = "signal"

# delivery charges (conservative; rates as of 2026)
EQ_BROKERAGE_RUPEES = 20.0
EQ_STT_PCT = 0.1  # buy and sell
EQ_EXCHANGE_PCT = 0.00297
EQ_SEBI_PCT = 0.0001
EQ_STAMP_BUY_PCT = 0.015
EQ_GST_PCT = 18.0
EQ_DP_SELL_RUPEES = 15.34  # depository charge per sell, before GST

# Dhan market feed (keys only from STEADY_DHAN_* environment variables, never logged)
DHAN_NAME = "Dhan live price"
DHAN_LTP_URL = "https://api.dhan.co/v2/marketfeed/ltp"
DHAN_SCRIP_MASTER_URL = "https://images.dhan.co/api-data/api-scrip-master.csv"
DHAN_SEGMENT = "NSE_EQ"
DHAN_BATCH = 1000  # instruments per request
DHAN_SECONDS_BETWEEN_CALLS = 1.0
DHAN_TIMEOUT_SECONDS = 20.0
DHAN_COL_EXCHANGE = "SEM_EXM_EXCH_ID"
DHAN_COL_SEGMENT = "SEM_SEGMENT"
DHAN_COL_ID = "SEM_SMST_SECURITY_ID"
DHAN_COL_SYMBOL = "SEM_TRADING_SYMBOL"
DHAN_COL_SERIES = "SEM_SERIES"
DHAN_EXCHANGE = "NSE"
DHAN_EQUITY_SEGMENT = "E"
DHAN_EQUITY_SERIES = "EQ"

MSG_FEED_OFF = "No live price feed: set STEADY_DHAN_CLIENT_ID and STEADY_DHAN_ACCESS_TOKEN"
MSG_MARKET_CLOSED = "Market closed"
MSG_KILL_SWITCH = "Kill switch on: no new trades"
MSG_STALE = "Prices older than 5 minutes: no new trades"
MSG_NOT_IN_UNIVERSE = "Not in the Nifty 500"
MSG_ALREADY_HELD = "Already held on this horizon"
MSG_STOCK_LIMIT = "Would exceed 5% of capital in one stock"
MSG_INDUSTRY_LIMIT = "Already 2 stocks in this industry"
MSG_CAPITAL_LIMIT = "Not enough paper capital left"
MSG_TOO_SMALL = "Position would be under one share"
MSG_BAD_LEVELS = "Stop is not below the price"
