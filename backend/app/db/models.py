import uuid

import sqlalchemy as s

metadata = s.MetaData()
money = s.Numeric(28, 10)


def table(name: str, *columns: s.schema.SchemaItem) -> s.Table:
    return s.Table(
        name,
        metadata,
        s.Column("id", s.Uuid, primary_key=True, default=uuid.uuid4),
        *columns,
    )


def ref(name: str, target: str, nullable: bool = False) -> s.Column:
    return s.Column(
        name,
        s.Uuid,
        s.ForeignKey(target + ".id", ondelete="SET NULL" if nullable else "CASCADE"),
        nullable=nullable,
        index=True,
    )


def stamp(name: str, optional: bool = False) -> s.Column:
    return s.Column(
        name,
        s.DateTime(timezone=True),
        nullable=optional,
        server_default=None if optional else s.func.now(),
    )


def ticker() -> s.Column:
    return s.Column("ticker", s.String(32), nullable=False)


users = table(
    "users",
    s.Column("email", s.String(320), unique=True, nullable=False),
    s.Column("password_hash", s.Text, nullable=False),
    s.Column("display_name", s.String(80), nullable=False),
    s.Column("preferred_market", s.String(2), nullable=False, server_default="IN"),
    s.CheckConstraint("preferred_market IN ('IN','US')"),
    s.Column("beginner_mode", s.Boolean, nullable=False, server_default=s.true()),
    stamp("created_at"),
    stamp("updated_at"),
)
table(
    "watchlists",
    ref("user_id", "users"),
    s.Column("name", s.Text, nullable=False),
    s.UniqueConstraint("user_id", "name"),
)
table(
    "watchlist_items",
    ref("watchlist_id", "watchlists"),
    ticker(),
    stamp("added_at"),
    s.Column("notes", s.Text),
    s.UniqueConstraint("watchlist_id", "ticker"),
)
table(
    "paper_accounts",
    ref("user_id", "users"),
    s.Column("currency", s.String(3), nullable=False),
    s.CheckConstraint("currency IN ('INR','USD')"),
    s.Column("cash_balance", money, nullable=False),
    s.Column("initial_capital", money, nullable=False),
    stamp("created_at"),
)
table(
    "paper_positions",
    ref("account_id", "paper_accounts"),
    ticker(),
    s.Column("quantity", money, nullable=False),
    s.Column("avg_entry_price", money, nullable=False),
    stamp("updated_at"),
    s.UniqueConstraint("account_id", "ticker"),
)
table(
    "paper_trades",
    ref("account_id", "paper_accounts"),
    ticker(),
    s.Column("side", s.String(4), nullable=False),
    s.CheckConstraint("side IN ('BUY','SELL')"),
    *[
        s.Column(k, money, nullable=False)
        for k in ("quantity", "execution_price", "fee")
    ],
    s.Column("thesis_note", s.Text),
    stamp("executed_at"),
)
table(
    "forecast_logs",
    ticker(),
    s.Column("horizon_days", s.Integer, nullable=False),
    s.Column("model_version", s.Text, nullable=False),
    *[
        s.Column(k, money, nullable=False)
        for k in (
            "predicted_price",
            "lower_80",
            "upper_80",
            "lower_95",
            "upper_95",
            "baseline_price",
        )
    ],
    s.Column("actual_price", money),
    s.Column("abs_error", money),
    s.Column("direction_correct", s.Boolean),
    stamp("created_at"),
    s.Column("target_date", s.Date, nullable=False),
    stamp("evaluated_at", True),
)
table(
    "backtest_runs",
    ref("user_id", "users", True),
    ticker(),
    s.Column("strategy_name", s.Text, nullable=False),
    s.Column("params_json", s.JSON, nullable=False),
    s.Column("metrics_json", s.JSON, nullable=False),
    stamp("created_at"),
)
table(
    "alert_rules",
    ref("user_id", "users"),
    ticker(),
    s.Column("condition_type", s.Text, nullable=False),
    s.Column("threshold", money),
    s.Column("is_active", s.Boolean, nullable=False, server_default=s.true()),
    stamp("last_triggered_at", True),
)
table(
    "notifications",
    ref("rule_id", "alert_rules"),
    s.Column("message", s.Text, nullable=False),
    stamp("created_at"),
    stamp("read_at", True),
)
table(
    "academy_progress",
    ref("user_id", "users"),
    s.Column("module_id", s.Text, nullable=False),
    s.Column("completed", s.Boolean, nullable=False, server_default=s.false()),
    s.Column("quiz_score", s.Integer),
    stamp("completed_at", True),
    s.UniqueConstraint("user_id", "module_id"),
)

# Module-level aliases so the paper-trading tables can be imported directly.
paper_accounts = metadata.tables["paper_accounts"]
paper_positions = metadata.tables["paper_positions"]
paper_trades = metadata.tables["paper_trades"]
