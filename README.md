# GitHub PR Quality & Collaboration Analyzer

A comprehensive Python tool to analyze GitHub Pull Requests across multiple dimensions: collaboration quality, code quality, CI/CD status, and process efficiency.

## 🚀 Features

### PR Quality Metrics

**Overall PR Quality Score (0-100)**
- Weighted scoring across 5 dimensions
- Automated rating from 1-5 stars
- Detailed breakdown for each component

**Timing & Process Metrics**
- Time to first review
- Review cycles count
- Total cycle time (creation → merge)
- Merge delay (approval → merge)

**Description Quality Score (0-100)**
- Checks for linked issues
- Validates checklist presence
- Verifies testing information
- Assesses documentation quality

**Discussion Quality Analysis**
- Total discussion threads
- Resolved vs unresolved threads
- Resolution rate percentage
- Comment activity metrics

**CI/CD Build Status**
- All check runs (GitHub Actions, etc.)
- Commit statuses (Codecov, CircleCI, etc.)
- Pass/fail rates
- Build duration tracking
- Build quality score

**Reviewer Collaboration Metrics**
- Participation score (review count, comments)
- Quality score (defect detection, mentoring)
- Responsiveness score (wait time)
- Knowledge sharing score
- Overall collaboration score (0-100)

## 📋 Requirements

- Python 3.7+
- GitHub Personal Access Token
- Internet connection

## 🔧 Installation

### Step 1: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Create GitHub Personal Access Token

1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Select scopes:
   - `repo` (Full control of private repositories)
   - `read:org` (Read org and team membership)
4. Copy the token (shown only once!)

## 💻 Usage

### Run the script:

```bash
python github_pr_analyzer.py
```

### Input Process:

1. **Enter GitHub Token** when prompted
2. **Enter PR URLs** (one per line):
   ```
   https://github.com/owner/repo/pull/123
   https://github.com/owner/repo/pull/456
   https://github.com/owner/repo/pull/789
   ```
3. **Press Enter twice** to start analysis

### Example Session:

```bash
$ python github_pr_analyzer.py

================================================================================
          GitHub PR Quality & Collaboration Analyzer
================================================================================

Enter your GitHub Personal Access Token: ghp_xxxxxxxxxxxxxxxxxxxx

Enter PR URLs (one per line, press Enter twice when done):
Example: https://github.com/owner/repo/pull/123

https://github.com/facebook/react/pull/28000
https://github.com/facebook/react/pull/28001

[Press Enter twice]
```

## 📊 Output Examples

### 1. Overall Quality Score
```
🏆 OVERALL PR QUALITY SCORE
================================================================================

  Score: 78.5/100
  Rating: ⭐⭐⭐⭐ Good - Minor improvements needed

  Score Breakdown:
    • Build Quality: 71.4/100 (25%)
    • Process Efficiency: 85.0/100 (25%)
    • Description Quality: 75.0/100 (20%)
    • Discussion Quality: 87.5/100 (15%)
    • Merge Readiness: 80.0/100 (15%)
```

### 2. Timing Metrics
```
⏱️  TIMING & PROCESS METRICS
================================================================================

  📊 Key Timings:
    • Time to first review: 8.5 hours (0.4 days)
      └─ 🚀 Excellent (< 1 day)

    • Review cycles: 2
      └─ ✅ Normal iteration

    • Total cycle time: 53.5 hours (2.2 days)
      └─ ✅ Fast delivery

    • Merge delay: 0.5 hours
      └─ ✅ Merged immediately after approval
```

### 3. CI/CD Build Status
```
🏗️  CI/CD BUILDS & CHECKS
================================================================================

  📊 BUILD SUMMARY:
    • Total checks: 7
    • ✅ Passed: 5
    • ❌ Failed: 2
    • ⏳ Pending: 0
    • Pass rate: 71.4%
    • Avg duration: 2.3 minutes

  ❌ FAILED CHECKS:
    • codecov/patch: failure (1.2m)
    • codecov/project: failure (1.5m)
```

### 4. Reviewer Metrics
```
👥 REVIEWER COLLABORATION METRICS
================================================================================

🧑‍💻 Reviewer: john_doe
  ────────────────────────────────────────────────────────────────────────────
  📊 Participation: 10 interactions (2 reviews, 8 comments)
  ✨ Quality: 2 defects, 3 mentoring
  🎯 Status: ✅ Approved
  ⚡ Response: 8.5 hours
  🏆 Collaboration Score: 72.3/100
```

## 📈 Metrics Explanation

### Overall PR Quality Score Components

| Dimension | Weight | What It Measures |
|-----------|--------|------------------|
| **Build Quality** | 25% | CI/CD pass rate, number of failed checks |
| **Process Efficiency** | 25% | Time to first review, review cycle count |
| **Description Quality** | 20% | Issue links, checklist, testing info |
| **Discussion Quality** | 15% | Thread resolution rate |
| **Merge Readiness** | 15% | Mergeable state, conflicts |

### Rating Scale

- **85-100**: ⭐⭐⭐⭐⭐ Excellent - Production ready
- **70-84**: ⭐⭐⭐⭐ Good - Minor improvements needed
- **55-69**: ⭐⭐⭐ Average - Needs attention
- **40-54**: ⭐⭐ Below Average - Significant issues
- **0-39**: ⭐ Poor - Major issues present

### Timing Benchmarks

**Time to First Review:**
- < 24 hours: 🚀 Excellent
- 24-48 hours: 👍 Good
- \> 48 hours: ⚠️ Slow

**Review Cycles:**
- 0: ✅ Approved first time or no reviews
- 1-2: ✅ Normal iteration
- 3: ⚠️ Multiple iterations
- 4+: 🔴 Too many iterations

**Cycle Time (Creation → Merge):**
- < 48 hours: ✅ Fast delivery
- 48h - 1 week: ⚠️ Normal
- \> 1 week: 🔴 Slow

### Description Quality Scoring

- +20 points: Length > 50 characters
- +10 points: Length > 200 characters
- +25 points: Has linked issue (`closes #`, `fixes #`, `resolves #`)
- +20 points: Has checklist (`- [ ]` or `- [x]`)
- +15 points: Mentions testing (test, testing, QA, verify)
- +10 points: Has media (images, links)

**Max Score: 100**

### Collaboration Score Components

- **Participation (40%)**: Review count, comment count
- **Quality (35%)**: Comment density, defect detection
- **Responsiveness (15%)**: Wait time from request to review
- **Knowledge Sharing (10%)**: Mentoring comments ratio

## 🎯 Use Cases

### 1. Performance Reviews
Use metrics to evaluate developer performance:
```bash
# Analyze all PRs by a developer in a month
python github_pr_analyzer.py
# Enter all PR URLs from that developer
```

Metrics to track:
- Average Overall Quality Score
- Average Time to First Review (for reviewers)
- Collaboration Score trends
- Build pass rate

### 2. Team Analytics
Analyze collaboration patterns:
- Who reviews the most?
- What's the review quality?
- What's the average response time?
- Are discussions being resolved?

### 3. Process Improvement
Identify bottlenecks:
- Which PRs have long cycle times?
- Which reviewers respond slowly?
- Where do we need to improve code review culture?

### 4. Quality Gates
Set minimum standards:
- Overall Quality Score ≥ 70 before merge
- Failed checks = 0
- Description Quality Score ≥ 60
- Resolution rate ≥ 80%

## 🔒 Security

- **NEVER commit tokens** to Git
- Token is only used during session, not stored
- Create tokens with minimum necessary permissions
- Revoke tokens after use if only testing

## 📝 Important Notes

### API Rate Limits
- GitHub API limit: 5,000 requests/hour (authenticated)
- Script makes ~8 requests per PR
- Can analyze ~600 PRs per hour

### Metrics Accuracy

**Defects Detected**: Based on keywords ("bug", "error", "security") and CHANGES_REQUESTED status

**Mentoring Comments**: Comments longer than 100 chars with educational keywords ("why", "best practice", etc.)

**Wait Time**: Only calculable if review_requested event exists in timeline

### Limitations
- Only analyzes public PRs or PRs you have access to
- Cannot analyze PRs from forks without proper permissions
- Timeline events may be incomplete for old PRs

## 🛠️ Troubleshooting

### Error: "Invalid GitHub PR URL"
- Ensure URL format: `https://github.com/owner/repo/pull/NUMBER`
- Don't use shortened or mobile URLs

### Error: 401 Unauthorized
- Token is invalid or expired
- Create new token with correct permissions

### Error: 404 Not Found
- PR doesn't exist or you don't have access
- Check PR number and repository permissions

### Error: 403 Rate Limit Exceeded
- Exceeded 5,000 requests/hour
- Wait 1 hour or use different token

## 💡 Advanced Usage

### Export Results to JSON

Modify the script to save results:

```python
import json

# Add at end of analyze_pr():
with open(f'pr_{pr_number}_analysis.json', 'w') as f:
    json.dump(result, f, indent=2)
```

### Batch Analysis from File

Create `pr_urls.txt`:
```
https://github.com/owner/repo/pull/1
https://github.com/owner/repo/pull/2
https://github.com/owner/repo/pull/3
```

Modify script:
```python
with open('pr_urls.txt', 'r') as f:
    pr_urls = [line.strip() for line in f if line.strip()]
```

### Integration with CI/CD

Use as quality gate in pipeline:

```yaml
# .github/workflows/pr-quality-check.yml
name: PR Quality Check
on: pull_request

jobs:
  quality-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Analyze PR Quality
        run: |
          python github_pr_analyzer.py ${{ github.event.pull_request.html_url }}
```

## 🔄 Update History

- **v1.0**: Initial release with basic metrics
- **v2.0**: Added CI/CD checks integration
- **v3.0**: Added comprehensive quality scoring system
  - Overall PR Quality Score
  - Timing & Process Metrics
  - Description Quality Score
  - Discussion Quality Analysis

## 📧 Support

For issues or questions:
- GitHub API Documentation: https://docs.github.com/en/rest
- Check script source code for detailed comments

## 📜 License

Free to use and modify for your organization.

## 🙏 Credits

Built with:
- GitHub REST API
- Python requests library

Inspired by modern DevOps and DORA metrics practices.
