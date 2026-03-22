# Medicare Dark Matter Detector

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Mac-orange.svg)

Quantify the "invisible" Medicare revenue lost by hospitals due to under-calculation, missed calculation, and rejection.

## Project Overview

Medicare Dark Matter Detector is a data analysis tool for hospital Medicare management departments. After inputting Medicare settlement data, the system automatically calculates the "dark matter" (difference between theoretical and actual revenue) for each department and DRG group, generates intuitive distribution charts and recovery recommendations, helping hospitals discover and recover hidden revenue losses.

**Core Value**: Help hospitals discover Medicare revenue that "should have been received but wasn't" — these losses are like dark matter in the universe, invisible but definitely existing, and substantial in total.

## Core Features

| Feature | Description |
|---------|-------------|
| Dark Matter Quantification | Calculate the difference between theoretical and actual revenue, measuring loss with "dark matter rate" (= (theoretical - actual) / theoretical) |
| Department Analysis | Rank departments, identify departments with significantly high dark matter rates, support monthly trend tracking |
| DRG Group Analysis | Analyze by DRG group, discover high-risk groups, support comparison with similar DRGs |
| Deduction Reason Classification | Classify deduction reasons (coding errors, under-calculation, over-treatment, material cost overruns, etc.), quantify each cause's contribution |
| Monthly Trend Tracking | Display monthly dark matter change trends, support month-over-month analysis |
| Chart Visualization | Generate dark matter overview charts, department comparison charts, DRG distribution charts, monthly trend charts, deduction reason charts |
| Multi-format Reports | Support terminal text reports, Markdown, HTML, Excel multi-format output |
| CLI Command Line | Complete full analysis with one command, support batch processing |
| REST API | Provide FastAPI interface for integration with other systems |
| Remediation Recommendations | Automatically generate priority-ranked remediation recommendations based on analysis results |

## Installation

### Environment Requirements

- Python 3.10 or higher
- Windows / Linux / macOS

### Installation Steps

```bash
# Clone the project
git clone <repo-url>
cd medicare-dark-matter-detector

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### Verify Installation

```bash
python main.py --version
```

## Quick Start

### 1. Generate Sample Data

The project includes simulated Medicare settlement data for direct use:

```bash
python data/generate_sample_data.py
```

Sample data includes:
- 30 departments, 71 DRG groups
- 12 months (January - December 2025) of settlement records
- Approximately 5,000 settlement records total
- Dark matter rate approximately 15.8% (intentionally set abnormal departments)

### 2. Run Analysis

```bash
# Analyze sample data (full analysis)
python main.py analyze data/sample_settlements.csv --format csv --output-dir output/ --report-type full

# Batch analysis (process all CSV files in directory)
python main.py batch data/ --pattern *.csv --output-dir output/

# Generate visualization charts
python main.py chart data/sample_settlements.csv --output output/charts/ --format png

# Generate HTML interactive report
python main.py report output/results.json --type html --output report.html

# Generate Markdown report
python main.py report output/results.json --type markdown --output report.md

# Generate remediation recommendations
python main.py recommend data/sample_settlements.csv
```

### 3. API Service

```bash
# Start API service (default port 8000)
python -m src.api_server

# Or use uvicorn
uvicorn src.api_server:app --host 0.0.0.0 --port 8000 --reload
```

API Endpoints:

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/analyze` | Upload settlement data file, return analysis results |
| GET | `/api/v1/report/{report_id}` | Get detailed content of specified report |
| GET | `/api/v1/departments` | Get department ranking list |
| GET | `/api/v1/drgs` | Get DRG analysis list |
| GET | `/api/v1/trends` | Get monthly trend data |
| POST | `/api/v1/recommendations` | Get remediation recommendations for specific department/DRG |

Upload data example:

```bash
curl -X POST -F "file=@data/sample_settlements.csv" http://localhost:8000/api/v1/analyze
```

## CLI Command Reference

For complete CLI usage guide, refer to [docs/cli_guide.md](docs/cli_guide.md).

### analyze - Analyze Settlement Data

```bash
python main.py analyze FILE [OPTIONS]

# Arguments
FILE          Input file path (required, supports CSV/Excel/JSON)

# Options
--format      File format: csv (default), excel, json
--output-dir  Output directory, default output/
--report-type Report type: summary, dept, drg, full
--verbose     Show detailed logs
```

### batch - Batch Analysis

```bash
python main.py batch DIR [OPTIONS]

# Arguments
DIR           Directory path (required)

# Options
--pattern     File matching pattern, default *.csv
--output-dir  Output directory, default output/
```

### report - Generate Report

```bash
python main.py report RESULTS_FILE [OPTIONS]

# Arguments
RESULTS_FILE  Analysis results JSON file path (required)

# Options
--type        Report format: console, html, markdown, excel
--output      Output file path
```

### chart - Generate Charts

```bash
python main.py chart DATA_FILE [OPTIONS]

# Arguments
DATA_FILE     Settlement data file path (required)

# Options
--output      Chart output directory, default dark_matter_charts/
--format      Image format: png (default), svg, pdf
```

### recommend - Generate Remediation Recommendations

```bash
python main.py recommend DATA_FILE

# Arguments
DATA_FILE     Settlement data file path (required)
```

## Data Format Requirements

Input files (CSV/Excel/JSON) must contain the following fields:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| dept_id | string | Department ID | D001 |
| dept_name | string | Department Name | Cardiology |
| drg_code | string | DRG Group Code | CB39 |
| drg_name | string | DRG Group Name | Coronary Artery Bypass Graft |
| month | string | Settlement Month (YYYY-MM) | 2025-01 |
| patient_count | int | Patient Count | 50 |
| theoretical_income | float | Theoretical Income (CNY) | 175000.00 |
| actual_income | float | Actual Income (CNY) | 147000.00 |
| deduction_amount | float | Deduction Amount (CNY) | 28000.00 |
| deduction_reasons | string | Deduction Reasons (semicolon-separated) | Under-calculation; Coding Error |

**Supported Deduction Reason Types** (can be mixed, separated by semicolons):

- Coding Error
- Under-calculation
- Over-treatment
- Material Cost Overrun
- Other

## Analysis Examples

The project provides detailed examples for 3 typical analysis scenarios, see [docs/examples/](docs/examples/) directory:

| Scenario | File | Description |
|----------|------|-------------|
| Full Hospital Annual Dark Matter Analysis | [full_hospital_analysis.md](docs/examples/full_hospital_analysis.md) | Comprehensive quarterly/annual analysis for hospital management |
| Department Analysis | [department_analysis.md](docs/examples/department_analysis.md) | In-depth analysis for departments with high dark matter rates |
| DRG Group Analysis | [drg_analysis.md](docs/examples/drg_analysis.md) | Special analysis for high-risk DRG groups |

### Typical Analysis Flow Example

```python
# data/sample_analysis.py - Demonstrates how to call modules for custom analysis
from src.data_loader import SettlementDataLoader
from src.dark_matter_engine import DarkMatterEngine
from src.dept_analyzer import DepartmentAnalyzer
from src.drg_analyzer import DRGAnalyzer
from src.deduction_analyzer import DeductionAnalyzer
from src.recommendations import generate_overall_recommendations

# 1. Load data
loader = SettlementDataLoader()
loader.load_csv("data/sample_settlements.csv")
df = loader.get_data()

# 2. Calculate dark matter
engine = DarkMatterEngine(df)
results = engine.get_all_results()

# 3. Department analysis
dept_analyzer = DepartmentAnalyzer(df)
dept_anomalies = dept_analyzer.detect_dept_anomalies()

# 4. DRG analysis
drg_analyzer = DRGAnalyzer(df)
drg_anomalies = drg_analyzer.detect_drg_anomalies()

# 5. Deduction reason analysis
ded_analyzer = DeductionAnalyzer(df)
reason_dist = ded_analyzer.get_reason_distribution()

# 6. Generate remediation recommendations
recommendations = generate_overall_recommendations(results)
```

## Output Description

### Terminal Report (console)

```
==================================================
        Medicare Dark Matter Report - Executive Summary
==================================================
Total Settlement Patients: 12,345
Total Theoretical Revenue: ¥12,345,678
Total Actual Revenue: ¥10,234,567
Total Dark Matter: ¥2,111,111 (Dark Matter Rate: 17.1%)

Top 3 Problem Departments:
  1. Cardiology - Dark Matter Rate 28.5% (¥345,678)
  2. Orthopedics - Dark Matter Rate 25.2% (¥298,234)
  3. Neurology - Dark Matter Rate 22.1% (¥256,789)

Top 3 Problem DRG Groups:
  1. FJ29 (Knee Joint Replacement) - Dark Matter Rate 32.5%
  2. CB39 (Coronary Artery Bypass Graft) - Dark Matter Rate 29.8%
  3. IJ23 (Spinal Surgery) - Dark Matter Rate 26.1%
==================================================
```

### HTML Report

Generated HTML reports include:
- Executive Summary Cards (key numbers at a glance)
- Department Ranking Table (interactive sorting)
- DRG Group Analysis Charts
- Monthly Trend Line Charts
- Deduction Reason Distribution Charts
- Remediation Recommendations List

### Markdown Report

Generated Markdown format reports with the following structure:
- Executive Summary
- Department Analysis
- DRG Group Analysis
- Deduction Reason Analysis
- Monthly Trends
- Remediation Recommendations
- Data Description and Analysis Methods

### Excel Report

Export Excel workbook containing multiple sheets:
- Summary
- Department
- DRG
- Deduction
- Monthly
- Recommendations

### JSON Results File

Complete analysis results saved in JSON format, containing complete structures of overall, departments, drgs, monthly, etc., for secondary processing by other systems.

## Configuration

Copy `config.example.yaml` to `config.yaml` and modify:

```yaml
analysis:
  threshold_dark_matter_rate: 0.15  # Dark matter rate threshold (mark as high risk if exceeded)
  threshold_high_risk_deduction: 50000  # High risk deduction threshold (CNY)

output:
  formats:
    - console
    - markdown
    - html
    - excel
  chart_style: seaborn

api:
  host: 0.0.0.0
  port: 8000
```

## Project Structure

```
medicare-dark-matter-detector/
├── src/
│   ├── __init__.py
│   ├── api_server.py       # FastAPI server (REST API)
│   ├── cli.py              # CLI command line interface
│   ├── config.py           # Configuration management module
│   ├── data_loader.py      # Data loading module (CSV/Excel/JSON)
│   ├── dark_matter_engine.py # Dark matter calculation engine
│   ├── dept_analyzer.py    # Department analysis module
│   ├── drg_analyzer.py     # DRG group analysis module
│   ├── deduction_analyzer.py # Deduction reason analysis module
│   ├── exporter.py         # Data export module (Excel/JSON/CSV)
│   ├── html_report.py      # HTML report generator
│   ├── markdown_report.py  # Markdown report generator
│   ├── recommendations.py  # Remediation recommendation generator
│   ├── report_generator.py # Terminal text report generator (rich library)
│   └── visualizer.py       # Visualization module (matplotlib/seaborn)
├── data/
│   ├── sample_settlements.csv   # Sample settlement data
│   ├── generate_sample_data.py  # Sample data generator
│   ├── sample_analysis.py       # Analysis example script
│   └── demo_results/            # Pre-generated analysis result examples
├── docs/
│   ├── cli_guide.md         # CLI usage guide
│   └── examples/            # Typical analysis scenario examples
│       ├── full_hospital_analysis.md
│       ├── department_analysis.md
│       └── drg_analysis.md
├── tests/
│   ├── test_*.py            # Unit tests
│   └── test_integration.py  # Integration tests
├── api/
│   └── __init__.py
├── main.py                  # Program entry point
├── requirements.txt         # Python dependencies
├── config.example.yaml      # Configuration file example
├── README.md
├── buymeacoffee.png
├── CHANGELOG.md
├── LICENSE
└── .gitignore
```

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run tests with coverage
pytest tests/ -v --cov=src --cov-report=html

# Run specific test files
pytest tests/test_data_loader.py -v
pytest tests/test_dark_matter_engine.py -v
```

## Contributing

Issue submissions and Pull Requests are welcome!

### Submitting Issues

- Bug reports: Please describe the problem, environment information, and reproduction steps
- Feature requests: Please describe the background, expected functionality, and applicable scenarios
- Data issues: Please explain data format, exceptions, and expected behavior

### Submitting Pull Requests

1. Fork this repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Write code and add tests
4. Ensure all tests pass: `pytest tests/ -v`
5. Commit code: `git commit -m "Add: your feature description"`
6. Push to branch: `git push origin feature/your-feature-name`
7. Create Pull Request

### Development Standards

- Python code follows PEP 8 specification
- Use type hints for function parameters and return types
- All new modules must include unit tests
- CLI commands require documentation updates in `docs/cli_guide.md`

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

MIT License - See [LICENSE](LICENSE) file.
