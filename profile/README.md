<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/investminder/.github/main/assets/investminder-banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/investminder/.github/main/assets/investminder-banner-light.svg" />
    <img alt="Investminder — Plan. Pick. Ride the market." src="https://raw.githubusercontent.com/investminder/.github/main/assets/investminder-banner-light.svg" width="900" />
  </picture>
</p>

<div align="center">

# Investminder

### Systematic investing and portfolio management, with no black box

[![MCP: Claude & ChatGPT](https://img.shields.io/badge/MCP-Claude%20%26%20ChatGPT-blueviolet.svg)](#use-investminder-from-your-ai-assistant)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-npx%20skills%20add-6E56CF.svg)](https://github.com/investminder/mcp#agent-skills)
[![Bank sync: read-only](https://img.shields.io/badge/Bank%20sync-Read--only-blue.svg)](#security-and-privacy)
[![Platform: Web, responsive](https://img.shields.io/badge/Platform-Web%20%C2%B7%20responsive-orange.svg)](https://investminder.com/?utm_source=github&utm_medium=org_profile&utm_campaign=readme)

**Invest on evidence, not on gut feeling.**

**[Start for free →](https://investminder.com/?utm_source=github&utm_medium=org_profile&utm_campaign=readme)**
· [MCP server & Agent Skills](https://github.com/investminder/mcp)
· [Help center](https://help.investminder.com/?utm_source=github&utm_medium=org_profile&utm_campaign=readme)
· [Investminder on Claude](https://claude.ai/directory/investminder)

</div>

---

## Use Investminder from your AI assistant

Investminder has a native, hosted [MCP](https://modelcontextprotocol.io) server. Ask Claude, ChatGPT,
Cursor or Cline to search stocks and ETFs, screen the market, audit a portfolio, compute
correlations, build and backtest rules-based strategies and track your portfolios, in plain language.

```text
https://api.investminder.com/mcp
```

One URL, no install, no API key: you sign in with your Investminder account (OAuth).

| Client | How to connect |
| :--- | :--- |
| **Claude** (web, desktop, mobile) | Add [Investminder from the Claude directory](https://claude.ai/directory/investminder) |
| **Claude Code** | `claude mcp add --transport http investminder https://api.investminder.com/mcp` |
| **ChatGPT** | Add a custom MCP server with the URL above and OAuth authentication |
| **Cursor / Cline** | Add the URL above as a remote Streamable HTTP server with OAuth |

Then ask: *"What can Investminder do for me?"*

### What you can ask

| You ask | Behind the scenes |
| :--- | :--- |
| "Find the MSCI World UCITS ETFs and give me their fees" | `searchSecurities` |
| "S&P 500 stocks with ROE above 20% and a P/E under 15" | `screenSecurities`, `createScreener` |
| "How correlated are SPY, QQQ, GLD and TLT since 2015?" | `getCorrelationMatrix` |
| "Show me Apple's revenue, margins and dividends over 10 years" | `analyzeSecurities` |
| "Create a 60/40 ETF portfolio rebalanced every quarter and backtest it from 2008" | `createStrategy`, `startBacktest` |
| "Record my 50 shares of ULVR.L at £45, or connect my broker" | `createPortfolio`, `addPortfolioPosition`, `connectPortfolio` |

### Guided prompts and Agent Skills

- **5 MCP prompts** launch a full workflow in one click: `onboarding`, `audit-portfolio`,
  `backtest-strategy`, `analyze-stock` and `screen-market`.
- **9 official [Agent Skills](https://agentskills.io)** give your assistant disciplined quantitative
  workflows, from an Excel/CSV portfolio audit to a retirement withdrawal stress test:

  ```bash
  npx skills add investminder/mcp
  ```

Setup guides, the full tool reference and example prompts are in the
**[investminder/mcp](https://github.com/investminder/mcp)** repository.

---

## What is Investminder?

Investminder is a SaaS platform for individual investors who want a method rather than a hunch.
Unlike trading apps built for compulsive clicking, or robo-advisors that hide their logic,
Investminder gives you a transparent framework you can inspect and adjust at every step:

1. **Design** your own allocation strategy, or start from a documented model.
2. **Test** it with backtests on 10 to 25+ years of real market data, back to the year 2000.
3. **Manage** your real accounts in one place and correct allocation drift with your monthly savings.
4. **Connect** your portfolio to AI assistants such as Claude and ChatGPT through MCP.

Available in English, French, Spanish and German.

---

## What's new

- **Investminder on ChatGPT**, alongside Claude, with a public [MCP repository](https://github.com/investminder/mcp),
  guided prompts and Agent Skills.
- **Portfolio analysis:** performance and risk on your real 12-month history, ETF fee audit,
  look-through overlap between your ETFs and the stocks you hold directly, currency breakdown.
- **A new screener:** 18 ready-made presets, volatility and drawdown criteria, multi-value and
  min/max filters, searches you can share by URL, and a strategy built straight from the results.
- **A redesigned backtest page:** results readable by a beginner, simulation assumptions in full
  view (fees, contributions, benchmark), one history of all your backtests, and a mobile layout.
- **A curated strategy library:** every model compared with the S&P 500, reference backtests with
  transaction fees, rebuilt classic portfolios and new multi-asset models.
- **More markets:** Nasdaq-100, IBEX 35, AEX and SMI join the covered indices.
- **14-day free trial** of the paid plans.

---

## Key features

### 1. Strategy design

A guided **"4 questions, 1 strategy"** questionnaire, a library of ready-made models and a
no-code builder to create your own rules.

<details>
<summary>See the details</summary>

- **Guided questionnaire:** your investor profile (*Explorer*, *Builder* or *Optimizer*), horizon,
  capital and risk tolerance turn into strategies you can use right away.
- **Curated strategy library:** documented multi-asset models (world equity ETFs, bonds, gold, cash,
  active management, trend following, mean reversion) whose rules you can inspect. Classic
  reference portfolios (60/40, Permanent, Golden Butterfly, Swensen…), all compared with the
  same benchmark, the S&P 500, with transaction fees included in their reference backtests.
- **UCITS and PEA variants:** European investors get versions built on eligible ETFs.
- **No-code custom builder:** define your allocation rules step by step: asset selection,
  indicator thresholds, target weights and rebalancing rules, for rebalanced, progressive
  or ranked strategies.

</details>

### 2. Market tools and quantitative screener

Find the right stocks and ETFs, compare them and check that your ETFs don't overlap.

<details>
<summary>See the details</summary>

- **Stock and ETF screener:** stocks, ETFs and forex on US and European exchanges, with the
  constituents of the S&P 500, Nasdaq-100, Russell 2000, MSCI World, STOXX Europe 600,
  Euro Stoxx 50, CAC 40, DAX, FTSE 100, IBEX 35, AEX, SMI and Nikkei 225, plus UCITS and
  PEA eligibility filters.
- **Multi-criteria filters:** fundamental, sector and geographic criteria, plus historical
  volatility, maximum drawdown, RSI, MACD, moving averages and ATR. Pick several values for a
  criterion or set a min/max range; market cap and assets under management are shown in USD.
- **18 ready-made presets and your own:** save your filters, choose and reorder your columns,
  and share a search by its URL.
- **From screen to strategy:** turn the displayed results, stocks or ETFs, into a strategy in one click.
- **Asset comparison:** side-by-side view to evaluate candidates before adding them to a strategy.
- **ETF overlap calculator:** measures the real share of holdings two or more ETFs have in common,
  with a look-through analysis of their top 15 holdings, for both physical and synthetic ETFs
  (based on the replicated index).

</details>

### 3. Backtest engine

See how a strategy would have held up through the 2000 dot-com bubble, the 2008 financial crisis
and the 2020 Covid crash, before you put money on it.

<details>
<summary>See the details</summary>

- **No black box:** every parameter, entry and exit rule and indicator is visible and editable,
  and the simulation assumptions (fees, contributions, benchmark) are shown with the result.
- **Risk first:** maximum drawdown is shown before performance.
- **Performance metrics:** CAGR and total return against a benchmark, volatility and Sharpe ratio,
  explained in plain words.
- **Contributions and withdrawals:** simulate monthly savings, or stress-test a retirement
  drawdown from harsh start dates such as 2000, 2008 or 2022.
- **One history of all your backtests:** follow a run after launch and come back to it later,
  on desktop or mobile.
- **Data depth by plan:** from 10 years of history on the free plan up to the full history since
  2000 on Elite.

</details>

### 4. Account aggregation and dashboard

All your bank and brokerage accounts in one dashboard, synced in read-only mode, or entered by hand.

<details>
<summary>See the details</summary>

- **Secure Open Banking / PSD2 sync:** read-only connection to about 40 banks and brokers
  (BoursoBank, Fortuneo, Trade Republic, DEGIRO, Interactive Brokers, Revolut and more) through
  **Powens** (licensed by the French ACPR) for European banks and savings plans, and
  **SnapTrade** (SOC 2 Type II) for international brokers and exchanges. Yours is not on the list?
  [Contact us](mailto:support@investminder.com).
- **Complete history:** positions sold before you connected your broker are rebuilt, and your
  net worth history is recalculated after each sync.
- **Manual mode:** track every position, including commissions and account or custody fees,
  without ever connecting your bank accounts.
- **Unified dashboard:** a consolidated or per-account view, broken down by asset class,
  region, sector and currency, with your own positions highlighted in the markets section.
- **Multiple portfolios:** keep separate pockets apart, for example *Dividends*, *Momentum*
  or *Emergency fund*.

</details>

### 5. Portfolio analysis

Understand what you really hold, what it costs and how it behaves.

<details>
<summary>See the details</summary>

- **Real performance and risk:** returns, volatility and drawdown measured on your actual
  12-month history, not on a simulation.
- **What-if on your current positions:** the 12-month performance and drawdown your current
  holdings would have had.
- **ETF fee audit:** weighted TER and annual cost of your ETFs.
- **Hidden overlap:** look-through exposure between your ETFs and the stocks you hold directly.
- **Diversification:** correlations between your positions, and a breakdown by currency.
- **Readable positions table:** sortable, with the detail of every calculation on demand.

</details>

### 6. Rebalancing with your savings

Stop selling your winners to rebalance. Investminder works out what to buy with your next
deposit to get back to your target allocation.

<details>
<summary>See the details</summary>

- **Allocation gap tracking:** instantly see how far your real weights have drifted from your targets.
- **Cash-flow rebalancing:** the algorithm splits 100% of your new monthly deposit to fill the
  underweight positions, so you don't have to sell, and avoid the taxes and fees that selling brings.
- **Position sizing:** the exact number of shares or units to buy with the cash you have.
- **Ready-to-use action plan:** a step-by-step order list you can place at your broker in under
  five minutes.
- **Dividend tracking:** a history of the income you received and a calendar of upcoming payments.

</details>

### 7. Smart alerts and reports

No more watching prices all day. You only get an alert when there is something to do: drift
beyond your tolerance, a technical signal triggered, or a rebalancing due. A follow-up email lists
all your pending orders, and a monthly report sums up your portfolio.

---

## Security and privacy

| Component | Technical guarantee |
| :--- | :--- |
| **Account access** | **Strictly read-only.** Investminder cannot initiate a transfer or a trade. |
| **Bank aggregation** | Certified Open Banking partners: **Powens** (ACPR, PSD2) and **SnapTrade** (SOC 2 Type II). Investminder never stores your bank credentials. |
| **AI assistants** | OAuth sign-in on Investminder's own page: your assistant never sees your password, and every tool is scoped to your own account. |
| **Encryption** | **AES-256** at rest and **TLS 1.2+** in transit. |
| **Hosting** | **Google Cloud Platform**, certified ISO 27001, SOC 1/2/3 and PCI DSS. Development follows the OWASP Top 10. |
| **Sign-in and payment** | Authentication by **Auth0**, billing by **Stripe**. |
| **Data protection** | GDPR (EU), CCPA (California) and PIPEDA (Canada) compliant. We never sell personal data. Full deletion on request. |

Found a vulnerability? Please read our
[security policy](https://github.com/investminder/.github/blob/main/SECURITY.md).

---

## Plans

| | Basic | Essential | Pro | Elite |
| :--- | :---: | :---: | :---: | :---: |
| **Price (billed annually)** | Free | $10 / month | $25 / month | $70 / month |
| **Active portfolios** | 1 (up to 10 positions) | 1 | 5 | Unlimited* |
| **Saved strategies** | 1 | 2 | 10 | Unlimited* |
| **Backtests per day** | 10 | 25 | 100 | Unlimited* |
| **Historical depth** | 10 years | 15 years | 20 years | Full (since 2000) |
| **Bank sync** | Manual only | ✅ | ✅ | ✅ |
| **Saved screener presets** | ❌ | ✅ | ✅ | ✅ |
| **Smart alerts** | ❌ | ✅ | ✅ | ✅ |
| **Support** | Standard | Standard | Priority | Dedicated |

<sub>* Subject to fair use.</sub>

Every paid plan comes with a **14-day free trial**.

**[Start with the free plan →](https://investminder.com/?utm_source=github&utm_medium=org_profile&utm_campaign=readme_pricing)**

---

## Founders

Investminder was founded by two engineers who are individual investors themselves.

- **Thierry Marrec, CEO and product strategy.** EFREI Paris graduate and former consultant in
  banking and insurance systems. He designed the Strategy Builder and calibrated every model
  strategy on the platform.
- **Nordine El Housni, CTO and systems architecture.** École des Mines de Douai graduate, expert
  in distributed platforms, low-latency computing and cloud infrastructure. He built the backtest
  engine and data isolation, and leads R&D on AI agents and the MCP server.

### Independent by design

- **No brokerage commissions:** Investminder sells no financial products.
- **No conflicts of interest:** a pure software subscription model, so the analysis has no
  reason to push you towards any product.

---

## Get in touch

- 🌐 [investminder.com](https://investminder.com/?utm_source=github&utm_medium=org_profile&utm_campaign=readme) · [Help center](https://help.investminder.com/?utm_source=github&utm_medium=org_profile&utm_campaign=readme)
- ✉️ [support@investminder.com](mailto:support@investminder.com)
- 💼 [LinkedIn](https://www.linkedin.com/company/investminder) · [X](https://x.com/investminder) · [Instagram](https://www.instagram.com/investminder_com)
- 💬 Talk investing strategies with the community on [r/Investminder](https://www.reddit.com/r/Investminder/)

---

<sub>**Disclaimer.** Investminder is a quantitative analysis and decision-support tool. It does not
provide personalized investment advice. Past performance and backtest results are not indicative of
future results. All investing involves a risk of capital loss. You remain solely responsible for
the orders you place with your broker.</sub>
