# Ask Your Data

**Natural-language retail analytics with Azure OpenAI and PostgreSQL row-level security.**

> “What were our gross sales in October 2026?”

**₹1,800 for the North manager. ₹2,600 for the national analyst.** Both answers come from the same SQL query. The extra ₹800 is a South-region sale that PostgreSQL includes only for the national login.

![North manager demo showing the gross-sales question, a result of ₹1,800.00, and the expanded executed SQL panel](docs/images/north-gross-sales.png)

[Try the demo](#try-the-demo) · [How it works](#how-it-works) · [Evaluation](#evaluation) · [Run locally](#run-locally)

## Try the demo

The dataset contains five retail transactions from October 2026. Each row records a sale date, region, category, quantity and unit price. The small fixture makes every number in the demo easy to verify by hand.

| Ask Azure | Calculation | North | National |
|---|---|---:|---:|
| How many units did we sell in October 2026? | Sum of quantities | 11 | 19 |
| How many sales transactions were there in October 2026? | Count of visible rows | 4 | 5 |
| What were our gross sales in October 2026? | Sum of quantity × unit price | ₹1,800 | ₹2,600 |

**For a presentation:** Start in North mode. Ask the gross-sales question and expand **View executed SQL**. Point out the October date filter. Then click **Run question** to see how Electronics (₹900), Clothing (₹600) and Home (₹300) add up to ₹1,800. Launch in National mode and repeat the original question. The SQL has the same date range; the database role changes which rows enter the sum.

The category ranking uses a predefined SQL query. The **Ask Azure** text box uses GPT-5-mini and supports paraphrases of the three October totals above.

## How it works

```mermaid
flowchart TD
    Q["Business question in Streamlit"] --> M["Azure OpenAI proposes SQL"]
    M --> V{"SQL matches an approved metric?"}
    V -->|No| W["Show a review message"]
    V -->|Yes| T["Select the matching SQL template"]
    T --> P["PostgreSQL applies the login's row policy"]
    P --> R["Display the result and executed SQL"]
```

**Question → metric.** The model receives the question, table schema and metric definitions. It must choose the calculation from the wording. “How many sales?” and “How many units?” have different answers because one transaction can contain multiple units.

**Metric → approved SQL.** SQLGlot parses the proposed PostgreSQL statement. The validator requires a single SELECT with one metric and compares its syntax tree against three approved templates. A column alias may vary. For example, calling a count `units_sold` still identifies the calculation as a transaction count. An unmatched query triggers a review message before a database connection opens.

**SQL → scoped answer.** The app executes the approved template inside a read-only transaction. The server-side demo setting selects `north_app` or `national_app`. PostgreSQL enforces the underlying role's row policy. The executed statement is available in the UI so a reviewer can inspect the calculation.

## Evaluation

## Evaluation

GPT-5-mini passed **30/30 cases** in a live evaluation against the local
PostgreSQL sales fixture. The benchmark used 15 distinct questions about
October 2026 sales. Each question ran once as a North manager and once as
a national analyst. The model received only the question. A case passed
when both the selected calculation and the returned value matched the
hand-checked expectation.

| Metric | Questions | North expected | National expected | Passed |
|---|---:|---:|---:|---:|
| Units sold | 5 | 11 | 19 | 10/10 |
| Transaction count | 5 | 4 | 5 | 10/10 |
| Gross sales | 5 | ₹1,800 | ₹2,600 | 10/10 |

For example, “How many items did we sell?” should sum quantities, while
“How many times did a sale occur?” should count transactions. A single
South-region sale adds eight items and ₹800, so the same question also
has different correct answers depending on the database login.

[Evaluation script](evaluate.py) · [Recorded run](october-evaluation.txt)

### What CI verifies on every push and pull request

- Restores the sales fixture and its policies into a fresh PostgreSQL service.
- Checks that a transaction count fails units validation and passes transaction validation.
- Connects under both app logins and checks their expected totals, including the ₹600 versus ₹1,400 Clothing result.
- Builds the Docker image and polls Streamlit's health endpoint. The CI suite runs without Azure credentials. The live model evaluation runs separately.

## Run locally

Use Python 3.12, PostgreSQL with the `psql` client, and a terminal opened in the repository root. The fixed category-ranking demo needs PostgreSQL. Free-text questions also require an Azure OpenAI deployment named `gpt-5-mini`.

### 1. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Prepare a local demo database

If you already have the seeded `ask_your_data` database and both app logins, continue to step 3. For a **fresh local PostgreSQL instance**, run the following as a database administrator. The setup file creates cluster-wide roles, so run it once per fresh instance.

```bash
createdb ask_your_data
```

In **zsh** on macOS, choose a local demo password when prompted:

```zsh
read -s "CI_DB_PASSWORD?Local demo database password: "; echo
export CI_DB_PASSWORD
psql -X -v ON_ERROR_STOP=1 -d ask_your_data -f db/ci_roles.sql
psql -X -v ON_ERROR_STOP=1 --single-transaction -d ask_your_data -f db/sales_fixture.sql
export PGPASSWORD="$CI_DB_PASSWORD"
unset CI_DB_PASSWORD
```

This bootstrap uses one password for the two local demo logins. The Azure database setup uses separate credentials for each login. Configure the matching account password when connecting to an existing server.

### 3. Launch Streamlit

For **Ask Azure**, set the following in the same zsh terminal:

```zsh
read "AZURE_OPENAI_ENDPOINT?Azure OpenAI endpoint: "
read -s "AZURE_OPENAI_API_KEY?Azure OpenAI key: "; echo
export AZURE_OPENAI_ENDPOINT AZURE_OPENAI_API_KEY
```

```bash
PGDATABASE=ask_your_data ASK_DATA_DB_USER=north_app python -m streamlit run app.py
```

Open the local URL printed by Streamlit. To compare roles, stop the server with Ctrl+C and relaunch with `ASK_DATA_DB_USER=national_app`. The account is selected at startup for this demo.

### 4. Reproduce the checks

With the local fixture loaded, these commands use the same database for both checks:

```bash
# Deterministic SQL and access tests
PGDATABASE=ask_your_data python -m unittest discover -v

# Five live model requests; requires the Azure settings above
PGDATABASE=ask_your_data ASK_DATA_DB_USER=north_app python evaluate.py
```

## Repository guide

| File | Responsibility |
|---|---|
| `app.py` | Streamlit page, category table, metric display and SQL viewer |
| `generate_sql.py` | Azure model call, validation and read-only execution |
| `validate_sql.py` | Approved metric templates and SQLGlot syntax-tree checks |
| `demo_config.py` | Database selection and North/National demo scope |
| `evaluate.py` | Five-question live benchmark and expected results |
| `db/sales_fixture.sql` | Reproducible sales data, grants and row policies |
| `db/ci_roles.sql` | Role setup for local testing and CI |
| `.github/workflows/tests.yml` | PostgreSQL tests, Docker build and Streamlit health check |

## Deployment status and next steps

The model runs on **Azure OpenAI**. The fixture and both regional access scopes have been verified on **Azure Database for PostgreSQL Flexible Server**.Streamlit is hosted on Azure Container Apps with IP-restricted browser access; GitHub Actions builds and smoke-tests the container.

Planned work includes hosting the Streamlit container on Azure and expanding the benchmark to 15–20 questions with additional reporting periods and edge cases.
