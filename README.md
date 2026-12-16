# GeneScope Pipeline 

## Project Overview

GeneScope Pipeline is a web and Android-based bioinformatics application designed for genomic sequence analysis and FASTQ quality assessment. It provides an interactive platform for analyzing sequencing data, visualizing biological metrics and generating analysis reports.

## Live Application

- [Web Application](https://genescope-pipeline-1.onrender.com)
- [GitHub Pages Application](https://kanishka533.github.io/genescope-pipeline/app/)
- [Master QA and Security Portal](https://kanishka533.github.io/genescope-pipeline/)
- [Download Android APK](https://github.com/kanishka533/genescope-pipeline/releases/download/v2.0.0/app-debug.apk)

## Key Features

- Secure user registration and authentication
- FASTQ, FQ and compressed FASTQ file analysis
- Interactive genomic analysis dashboard
- Sequence quality visualization
- Analysis history and search
- Downloadable analysis reports
- User profile management
- Android application with QR-based installation
- Automated testing and CI/CD

## Biological Parameters

| Parameter | Description |
|---|---|
| Total Reads | Number of sequencing reads |
| Total Bases | Total number of nucleotides |
| GC Content | Percentage of guanine and cytosine |
| Mean Phred Score | Average sequencing quality score |
| Ambiguous Bases | Number of unidentified N bases |
| Average Read Length | Average number of bases per read |
| Q20 | Percentage of bases with quality scores of at least 20 |
| Q30 | Percentage of bases with quality scores of at least 30 |

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js, JavaScript, HTML, CSS |
| Backend | Python, Flask |
| Bioinformatics | Biopython |
| Database | PostgreSQL, SQLite |
| Authentication | JWT |
| Visualization | Recharts |
| Mobile Application | Capacitor, Android Studio |
| Deployment | Render, GitHub Pages |
| CI/CD | GitHub Actions |

## System Architecture

User → React Web / Android Application → Flask REST API → Biopython Analysis → Database → Results Dashboard

## Automated Testing

Previously verified test execution results:

| Testing Category | Tool | Passed |
|---|---|---:|
| Web Automation | Selenium | 100 |
| Backend API Testing | Pytest | 100 |
| Mobile Automation | Appium | 11 |
| Unit Testing | Python unittest | 19 |
| **Total** | | **230** |

Additional testing includes k6 performance testing, passive security assessment, Semgrep, Gitleaks and dependency vulnerability scanning.

## CI/CD Workflows

1. GeneScope CI/CD
2. Unit Tests
3. Selenium QA
4. Backend API Testing
5. Passive Security QA
6. Security Review
7. k6 Load QA
8. Appium QA
9. Master QA and Security Portal

## Local Installation

Clone the repository:

```bash
git clone -b genescope-v2 https://github.com/kanishka533/genescope-pipeline.git
cd genescope-pipeline
```

### Backend Setup (Windows PowerShell)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Backend URL: http://localhost:5000

### Frontend Setup

Open a separate terminal from the project root:

```powershell
cd frontend
npm ci
$env:REACT_APP_API_URL="http://localhost:5000"
npm start
```

Frontend URL: http://localhost:3000

## Android Installation

1. Download the APK from GitHub Releases or scan the QR code available on the website.
2. Open the APK on an Android device.
3. Allow installation from the relevant source when prompted.
4. Install and launch GeneScope.

The distributed APK is a debug-signed academic demonstration build.

## Limitations and Future Enhancements

- Further expansion of Selenium and Appium test coverage
- Comprehensive security assessment and remediation
- Advanced performance and stress testing
- Historical QA reporting
- Support for additional genomic file formats
- Improved large-scale sequence processing

The application uses conventional bioinformatics algorithms and mathematical calculations rather than embedded artificial intelligence or machine learning.

## Conclusion

GeneScope Pipeline integrates bioinformatics, full-stack development, mobile application development, automated software testing and cloud deployment into a unified genomic sequence analysis platform.

## Developer

**Kanishka**

B.Tech Bioinformatics

Academic Project — 2026