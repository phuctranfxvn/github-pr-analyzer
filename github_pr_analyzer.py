#!/usr/bin/env python3
"""
GitHub PR Collaboration & Quality Metrics Analyzer
Comprehensive PR analysis: Collaboration + Code Quality + CI/CD + Process Efficiency
"""

import requests
import json
from datetime import datetime
from urllib.parse import urlparse
import statistics

class GitHubPRAnalyzer:
    def __init__(self, token):
        self.headers = {
            'Accept': 'application/vnd.github+json',
            'Authorization': f'Bearer {token}',
            'X-GitHub-Api-Version': '2022-11-28'
        }
        self.base_url = 'https://api.github.com'

    def parse_pr_url(self, url):
        """Parse GitHub PR URL to extract owner, repo, pr_number"""
        parts = urlparse(url).path.split('/')
        if len(parts) >= 5 and parts[3] == 'pull':
            return {
                'owner': parts[1],
                'repo': parts[2],
                'pr_number': int(parts[4])
            }
        raise ValueError(f"Invalid GitHub PR URL: {url}")

    def get_pr_details(self, owner, repo, pr_number):
        """Get PR basic information"""
        url = f'{self.base_url}/repos/{owner}/{repo}/pulls/{pr_number}'
        response = requests.get(url, headers=self.headers)

        if response.status_code != 200:
            raise Exception(f"Error fetching PR: {response.status_code} - {response.text}")

        return response.json()

    def get_pr_reviews(self, owner, repo, pr_number):
        """Get all reviews for a PR"""
        url = f'{self.base_url}/repos/{owner}/{repo}/pulls/{pr_number}/reviews'
        response = requests.get(url, headers=self.headers, params={'per_page': 100})

        if response.status_code != 200:
            return []

        return response.json()

    def get_pr_review_comments(self, owner, repo, pr_number):
        """Get review comments (inline code comments)"""
        url = f'{self.base_url}/repos/{owner}/{repo}/pulls/{pr_number}/comments'
        response = requests.get(url, headers=self.headers, params={'per_page': 100})

        if response.status_code != 200:
            return []

        return response.json()

    def get_pr_issue_comments(self, owner, repo, pr_number):
        """Get issue comments (general PR comments)"""
        url = f'{self.base_url}/repos/{owner}/{repo}/issues/{pr_number}/comments'
        response = requests.get(url, headers=self.headers, params={'per_page': 100})

        if response.status_code != 200:
            return []

        return response.json()

    def get_pr_commits(self, owner, repo, pr_number):
        """Get commits in PR"""
        url = f'{self.base_url}/repos/{owner}/{repo}/pulls/{pr_number}/commits'
        response = requests.get(url, headers=self.headers, params={'per_page': 100})

        if response.status_code != 200:
            return []

        return response.json()

    def get_pr_timeline(self, owner, repo, pr_number):
        """Get PR timeline events"""
        url = f'{self.base_url}/repos/{owner}/{repo}/issues/{pr_number}/timeline'
        timeline_headers = {**self.headers, 'Accept': 'application/vnd.github.mockingbird-preview+json'}
        response = requests.get(url, headers=timeline_headers, params={'per_page': 100})

        if response.status_code != 200:
            return []

        return response.json()

    def get_commit_check_runs(self, owner, repo, commit_sha):
        """Get all check runs (CI/CD) for a specific commit"""
        url = f'{self.base_url}/repos/{owner}/{repo}/commits/{commit_sha}/check-runs'
        response = requests.get(url, headers=self.headers, params={'per_page': 100})

        if response.status_code != 200:
            return []

        return response.json().get('check_runs', [])

    def get_commit_statuses(self, owner, repo, commit_sha):
        """Get commit statuses (legacy status API)"""
        url = f'{self.base_url}/repos/{owner}/{repo}/commits/{commit_sha}/statuses'
        response = requests.get(url, headers=self.headers, params={'per_page': 100})

        if response.status_code != 200:
            return []

        return response.json()

    def calculate_time_to_first_review(self, pr_created_at, reviews):
        """Calculate time from PR creation to first review"""
        if not reviews:
            return None

        reviews_with_time = [r for r in reviews if r.get('submitted_at')]
        if not reviews_with_time:
            return None

        pr_time = datetime.fromisoformat(pr_created_at.replace('Z', '+00:00'))
        first_review_time = min(
            datetime.fromisoformat(r['submitted_at'].replace('Z', '+00:00'))
            for r in reviews_with_time
        )

        hours = (first_review_time - pr_time).total_seconds() / 3600
        return hours

    def count_review_cycles(self, reviews):
        """Count how many times PR received CHANGES_REQUESTED"""
        if not reviews:
            return 0

        cycles = sum(1 for r in reviews if r['state'] == 'CHANGES_REQUESTED')
        return cycles

    def calculate_merge_delay(self, reviews, merged_at):
        """Calculate time from last approval to merge"""
        if not merged_at or not reviews:
            return None

        approvals = [r for r in reviews if r['state'] == 'APPROVED' and r.get('submitted_at')]
        if not approvals:
            return None

        last_approval = max(approvals, key=lambda x: x['submitted_at'])
        approval_time = datetime.fromisoformat(last_approval['submitted_at'].replace('Z', '+00:00'))
        merge_time = datetime.fromisoformat(merged_at.replace('Z', '+00:00'))

        hours = (merge_time - approval_time).total_seconds() / 3600
        return hours

    def score_pr_description(self, pr):
        """Score PR description quality (0-100)"""
        score = 0
        description = pr.get('body', '') or ''

        # Length check
        if len(description) > 50:
            score += 20
        if len(description) > 200:
            score += 10

        # Has linked issue
        link_keywords = ['closes #', 'fixes #', 'resolves #', 'close #', 'fix #', 'resolve #']
        if any(kw in description.lower() for kw in link_keywords):
            score += 25

        # Has checklist
        if '- [ ]' in description or '- [x]' in description:
            score += 20

        # Has testing section
        test_keywords = ['test', 'testing', 'tested', 'qa', 'verify']
        if any(kw in description.lower() for kw in test_keywords):
            score += 15

        # Has screenshots/media
        if '![' in description or 'https://' in description:
            score += 10

        return min(score, 100)

    def analyze_discussion_quality(self, review_comments, issue_comments):
        """Analyze quality of discussions in PR"""
        all_comments = review_comments + issue_comments

        if not all_comments:
            return {
                'total_threads': 0,
                'resolved': 0,
                'unresolved': 0,
                'resolution_rate': 0
            }

        # Count resolved conversations
        resolved = sum(1 for c in review_comments if c.get('in_reply_to_id') and 
                      c.get('pull_request_review_id'))

        total_threads = len([c for c in review_comments if not c.get('in_reply_to_id')])
        unresolved = max(total_threads - resolved, 0)

        resolution_rate = (resolved / total_threads * 100) if total_threads > 0 else 100

        return {
            'total_threads': total_threads,
            'resolved': resolved,
            'unresolved': unresolved,
            'resolution_rate': resolution_rate,
            'total_comments': len(all_comments)
        }

    def analyze_build_checks(self, check_runs, statuses):
        """Analyze CI/CD check results"""
        all_checks = []

        # Process Check Runs
        for check in check_runs:
            duration_minutes = None
            if check.get('started_at') and check.get('completed_at'):
                started = datetime.fromisoformat(check['started_at'].replace('Z', '+00:00'))
                completed = datetime.fromisoformat(check['completed_at'].replace('Z', '+00:00'))
                duration_minutes = (completed - started).total_seconds() / 60

            all_checks.append({
                'name': check['name'],
                'status': check['status'],
                'conclusion': check.get('conclusion'),
                'duration_minutes': duration_minutes,
                'url': check.get('html_url'),
                'type': 'check_run'
            })

        # Process Commit Statuses
        seen_contexts = set()
        for status in statuses:
            context = status['context']
            if context not in seen_contexts:
                seen_contexts.add(context)
                all_checks.append({
                    'name': context,
                    'status': 'completed',
                    'conclusion': status['state'],
                    'duration_minutes': None,
                    'url': status.get('target_url'),
                    'type': 'commit_status'
                })

        return all_checks

    def calculate_build_metrics(self, checks):
        """Calculate metrics from build checks"""
        if not checks:
            return None

        total = len(checks)
        passed = sum(1 for c in checks if c['conclusion'] in ['success', 'neutral', 'skipped'])
        failed = sum(1 for c in checks if c['conclusion'] in ['failure', 'action_required', 'cancelled', 'timed_out'])
        pending = sum(1 for c in checks if c['status'] in ['queued', 'in_progress', 'pending', 'waiting'])

        durations = [c['duration_minutes'] for c in checks if c['duration_minutes'] is not None]
        avg_duration = statistics.mean(durations) if durations else None

        return {
            'total_checks': total,
            'passed': passed,
            'failed': failed,
            'pending': pending,
            'pass_rate': (passed / total * 100) if total > 0 else 0,
            'avg_duration_minutes': avg_duration
        }

    def calculate_review_wait_times(self, timeline):
        """Calculate wait times from review request to first review"""
        wait_times = {}
        review_requests = {}

        for event in timeline:
            if event.get('event') == 'review_requested':
                reviewer = event.get('requested_reviewer', {}).get('login')
                if reviewer:
                    review_requests[reviewer] = event['created_at']

            elif event.get('event') == 'reviewed':
                reviewer = event.get('user', {}).get('login')
                submitted_at = event.get('submitted_at')

                if reviewer and submitted_at and reviewer in review_requests:
                    requested_time = datetime.fromisoformat(review_requests[reviewer].replace('Z', '+00:00'))
                    reviewed_time = datetime.fromisoformat(submitted_at.replace('Z', '+00:00'))
                    wait_hours = (reviewed_time - requested_time).total_seconds() / 3600
                    wait_times[reviewer] = wait_hours
                    del review_requests[reviewer]

        return wait_times

    def detect_defects_in_comments(self, comments, reviews):
        """Detect potential defects mentioned in reviews"""
        defect_keywords = [
            'bug', 'error', 'issue', 'problem', 'fix',
            'security', 'vulnerability', 'race condition',
            'leak', 'crash', 'fail', 'broken'
        ]

        defects_by_reviewer = {}

        for comment in comments:
            reviewer = comment['user']['login']
            body = comment.get('body', '').lower()

            if any(keyword in body for keyword in defect_keywords):
                defects_by_reviewer[reviewer] = defects_by_reviewer.get(reviewer, 0) + 1

        for review in reviews:
            reviewer = review['user']['login']
            if review['state'] == 'CHANGES_REQUESTED':
                defects_by_reviewer[reviewer] = defects_by_reviewer.get(reviewer, 0) + 1

        return defects_by_reviewer

    def detect_mentoring_comments(self, comments, reviews):
        """Detect mentoring/educational comments"""
        mentoring_keywords = [
            'why', 'because', 'instead', 'better approach',
            'consider', 'best practice', 'pattern', 'recommend',
            'documentation', 'example', 'learn', 'tip'
        ]

        mentoring_by_reviewer = {}

        for comment in comments:
            reviewer = comment['user']['login']
            body = comment.get('body', '')

            if len(body) > 100:
                if any(keyword in body.lower() for keyword in mentoring_keywords):
                    mentoring_by_reviewer[reviewer] = mentoring_by_reviewer.get(reviewer, 0) + 1

        for review in reviews:
            reviewer = review['user']['login']
            body = review.get('body', '')

            if len(body) > 100:
                if any(keyword in body.lower() for keyword in mentoring_keywords):
                    mentoring_by_reviewer[reviewer] = mentoring_by_reviewer.get(reviewer, 0) + 1

        return mentoring_by_reviewer

    def calculate_overall_pr_quality(self, pr_details, build_metrics, timing_metrics, 
                                     description_score, discussion_quality, review_cycles):
        """Calculate overall PR quality score (0-100)"""
        scores = {}

        # 1. Build Quality (25%)
        if build_metrics:
            build_score = build_metrics['pass_rate']
            if build_metrics['failed'] > 0:
                build_score = max(build_score - (build_metrics['failed'] * 10), 0)
            scores['build'] = build_score
        else:
            scores['build'] = None

        # 2. Process Efficiency (25%)
        process_score = 100

        if timing_metrics['time_to_first_review']:
            if timing_metrics['time_to_first_review'] <= 24:
                process_score -= 0
            elif timing_metrics['time_to_first_review'] <= 48:
                process_score -= 10
            else:
                process_score -= 25

        if review_cycles > 3:
            process_score -= (review_cycles - 3) * 10

        scores['process'] = max(process_score, 0)

        # 3. Description Quality (20%)
        scores['description'] = description_score

        # 4. Discussion Quality (15%)
        if discussion_quality['total_threads'] > 0:
            discussion_score = discussion_quality['resolution_rate']
        else:
            discussion_score = 100
        scores['discussion'] = discussion_score

        # 5. Merge Readiness (15%)
        merge_score = 100
        if pr_details['mergeable_state'] == 'blocked':
            merge_score -= 50
        elif pr_details['mergeable_state'] == 'behind':
            merge_score -= 20

        if not pr_details['mergeable']:
            merge_score -= 30

        scores['merge_readiness'] = max(merge_score, 0)

        # Calculate weighted average
        weights = {
            'build': 0.25,
            'process': 0.25,
            'description': 0.20,
            'discussion': 0.15,
            'merge_readiness': 0.15
        }

        total_weight = 0
        weighted_sum = 0

        for key, weight in weights.items():
            if scores[key] is not None:
                weighted_sum += scores[key] * weight
                total_weight += weight

        overall_score = (weighted_sum / total_weight) if total_weight > 0 else 0

        return {
            'overall_score': overall_score,
            'breakdown': scores
        }

    def analyze_pr(self, pr_url):
        """Main function to analyze a single PR"""
        print(f"\n{'='*80}")
        print(f"Analyzing PR: {pr_url}")
        print('='*80)

        try:
            pr_info = self.parse_pr_url(pr_url)
            owner = pr_info['owner']
            repo = pr_info['repo']
            pr_number = pr_info['pr_number']

            print("Fetching PR data...")
            pr_details = self.get_pr_details(owner, repo, pr_number)
            reviews = self.get_pr_reviews(owner, repo, pr_number)
            review_comments = self.get_pr_review_comments(owner, repo, pr_number)
            issue_comments = self.get_pr_issue_comments(owner, repo, pr_number)
            commits = self.get_pr_commits(owner, repo, pr_number)
            timeline = self.get_pr_timeline(owner, repo, pr_number)

            head_sha = pr_details['head']['sha']
            print(f"Fetching CI/CD checks for commit {head_sha[:7]}...")
            check_runs = self.get_commit_check_runs(owner, repo, head_sha)
            commit_statuses = self.get_commit_statuses(owner, repo, head_sha)

            time_to_first_review = self.calculate_time_to_first_review(
                pr_details['created_at'], reviews
            )
            review_cycles = self.count_review_cycles(reviews)
            merge_delay = self.calculate_merge_delay(reviews, pr_details.get('merged_at'))
            description_score = self.score_pr_description(pr_details)
            discussion_quality = self.analyze_discussion_quality(review_comments, issue_comments)

            all_checks = self.analyze_build_checks(check_runs, commit_statuses)
            build_metrics = self.calculate_build_metrics(all_checks) if all_checks else None

            timing_metrics = {
                'time_to_first_review': time_to_first_review,
                'review_cycles': review_cycles,
                'merge_delay': merge_delay
            }

            cycle_time_hours = None
            if pr_details.get('merged_at'):
                created = datetime.fromisoformat(pr_details['created_at'].replace('Z', '+00:00'))
                merged = datetime.fromisoformat(pr_details['merged_at'].replace('Z', '+00:00'))
                cycle_time_hours = (merged - created).total_seconds() / 3600
                timing_metrics['cycle_time'] = cycle_time_hours

            overall_quality = self.calculate_overall_pr_quality(
                pr_details, build_metrics, timing_metrics,
                description_score, discussion_quality, review_cycles
            )

            # Display results
            print(f"\nPR #{pr_number}: {pr_details['title']}")
            print(f"Author: {pr_details['user']['login']}")
            print(f"State: {pr_details['state']} | Created: {pr_details['created_at']}")
            if pr_details.get('merged_at'):
                print(f"Merged: {pr_details['merged_at']}")

            # Overall Quality Score
            print(f"\n{'='*80}")
            print("🏆 OVERALL PR QUALITY SCORE")
            print('='*80)

            score = overall_quality['overall_score']
            print(f"\n  Score: {score:.1f}/100")

            if score >= 85:
                print(f"  Rating: ⭐⭐⭐⭐⭐ Excellent - Production ready")
            elif score >= 70:
                print(f"  Rating: ⭐⭐⭐⭐ Good - Minor improvements needed")
            elif score >= 55:
                print(f"  Rating: ⭐⭐⭐ Average - Needs attention")
            elif score >= 40:
                print(f"  Rating: ⭐⭐ Below Average - Significant issues")
            else:
                print(f"  Rating: ⭐ Poor - Major issues present")

            print(f"\n  Score Breakdown:")
            breakdown = overall_quality['breakdown']
            if breakdown['build'] is not None:
                print(f"    • Build Quality: {breakdown['build']:.1f}/100 (25%)")
            print(f"    • Process Efficiency: {breakdown['process']:.1f}/100 (25%)")
            print(f"    • Description Quality: {breakdown['description']:.1f}/100 (20%)")
            print(f"    • Discussion Quality: {breakdown['discussion']:.1f}/100 (15%)")
            print(f"    • Merge Readiness: {breakdown['merge_readiness']:.1f}/100 (15%)")

            # Timing Metrics
            print(f"\n{'='*80}")
            print("⏱️  TIMING & PROCESS METRICS")
            print('='*80)

            print(f"\n  📊 Key Timings:")

            if time_to_first_review is not None:
                print(f"    • Time to first review: {time_to_first_review:.1f} hours ({time_to_first_review/24:.1f} days)")
                if time_to_first_review <= 24:
                    print(f"      └─ 🚀 Excellent (< 1 day)")
                elif time_to_first_review <= 48:
                    print(f"      └─ 👍 Good (1-2 days)")
                else:
                    print(f"      └─ ⚠️  Slow (> 2 days)")
            else:
                print(f"    • Time to first review: N/A (no reviews yet)")

            print(f"\n    • Review cycles: {review_cycles}")
            if review_cycles == 0:
                print(f"      └─ ✅ Approved first time or no reviews")
            elif review_cycles <= 2:
                print(f"      └─ ✅ Normal iteration")
            elif review_cycles <= 3:
                print(f"      └─ ⚠️  Multiple iterations")
            else:
                print(f"      └─ 🔴 Too many iterations ({review_cycles} changes requested)")

            if cycle_time_hours:
                print(f"\n    • Total cycle time: {cycle_time_hours:.1f} hours ({cycle_time_hours/24:.1f} days)")
                if cycle_time_hours <= 48:
                    print(f"      └─ ✅ Fast delivery")
                elif cycle_time_hours <= 168:
                    print(f"      └─ ⚠️  Normal (< 1 week)")
                else:
                    print(f"      └─ 🔴 Slow (> 1 week)")

            if merge_delay is not None:
                print(f"\n    • Merge delay: {merge_delay:.1f} hours")
                if merge_delay <= 1:
                    print(f"      └─ ✅ Merged immediately after approval")
                elif merge_delay <= 24:
                    print(f"      └─ ⚠️  Some delay after approval")
                else:
                    print(f"      └─ 🔴 Long delay after approval ({merge_delay/24:.1f} days)")

            # PR Description Quality
            print(f"\n{'='*80}")
            print("📝 PR DESCRIPTION QUALITY")
            print('='*80)

            print(f"\n  Score: {description_score}/100")
            if description_score >= 80:
                print(f"  Rating: ⭐⭐⭐⭐⭐ Excellent - Very detailed")
            elif description_score >= 60:
                print(f"  Rating: ⭐⭐⭐⭐ Good - Adequate information")
            elif description_score >= 40:
                print(f"  Rating: ⭐⭐⭐ Average - Could be better")
            else:
                print(f"  Rating: ⭐⭐ Poor - Needs improvement")

            description = pr_details.get('body', '') or ''
            print(f"\n  Checklist:")
            print(f"    {'✅' if len(description) > 50 else '❌'} Has substantial description (> 50 chars)")
            print(f"    {'✅' if any(kw in description.lower() for kw in ['closes #', 'fixes #', 'resolves #']) else '❌'} Links to issue")
            print(f"    {'✅' if '- [ ]' in description or '- [x]' in description else '❌'} Has checklist")
            print(f"    {'✅' if any(kw in description.lower() for kw in ['test', 'testing', 'qa']) else '❌'} Mentions testing")

            # Discussion Quality
            print(f"\n{'='*80}")
            print("💬 DISCUSSION QUALITY")
            print('='*80)

            print(f"\n  📊 Statistics:")
            print(f"    • Total discussion threads: {discussion_quality['total_threads']}")
            print(f"    • Total comments: {discussion_quality['total_comments']}")
            print(f"    • Resolved threads: {discussion_quality['resolved']}")
            print(f"    • Unresolved threads: {discussion_quality['unresolved']}")
            print(f"    • Resolution rate: {discussion_quality['resolution_rate']:.1f}%")

            if discussion_quality['total_threads'] == 0:
                print(f"\n  ℹ️  No discussions yet or very straightforward PR")
            elif discussion_quality['resolution_rate'] >= 90:
                print(f"\n  ✅ Excellent - Most discussions resolved")
            elif discussion_quality['resolution_rate'] >= 70:
                print(f"\n  ⚠️  Good - Some discussions still open")
            else:
                print(f"\n  🔴 Many unresolved discussions")

            # CI/CD Checks
            if all_checks:
                print(f"\n{'='*80}")
                print("🏗️  CI/CD BUILDS & CHECKS")
                print('='*80)

                print(f"\n  📊 BUILD SUMMARY:")
                print(f"    • Total checks: {build_metrics['total_checks']}")
                print(f"    • ✅ Passed: {build_metrics['passed']}")
                print(f"    • ❌ Failed: {build_metrics['failed']}")
                print(f"    • ⏳ Pending: {build_metrics['pending']}")
                print(f"    • Pass rate: {build_metrics['pass_rate']:.1f}%")

                if build_metrics['avg_duration_minutes']:
                    print(f"    • Avg duration: {build_metrics['avg_duration_minutes']:.1f} minutes")

                failed_checks = [c for c in all_checks if c['conclusion'] in ['failure', 'action_required', 'cancelled', 'timed_out']]
                if failed_checks:
                    print(f"\n  ❌ FAILED CHECKS:")
                    for check in failed_checks:
                        duration_str = f" ({check['duration_minutes']:.1f}m)" if check['duration_minutes'] else ""
                        print(f"    • {check['name']}: {check['conclusion']}{duration_str}")

            # Code Changes
            print(f"\n{'='*80}")
            print("📝 CODE CHANGES")
            print('='*80)

            additions = pr_details.get('additions', 0)
            deletions = pr_details.get('deletions', 0)
            changed_files = pr_details.get('changed_files', 0)

            print(f"\n  • Lines added: {additions}")
            print(f"  • Lines deleted: {deletions}")
            print(f"  • Files changed: {changed_files}")
            print(f"  • Total commits: {len(commits)}")

            # Reviewers
            reviewers = {}
            for review in reviews:
                reviewer = review['user']['login']
                if reviewer != pr_details['user']['login']:
                    if reviewer not in reviewers:
                        reviewers[reviewer] = {
                            'reviews': 0,
                            'comments': 0,
                            'approved': False,
                            'requested_changes': False
                        }
                    reviewers[reviewer]['reviews'] += 1

                    if review['state'] == 'APPROVED':
                        reviewers[reviewer]['approved'] = True
                    elif review['state'] == 'CHANGES_REQUESTED':
                        reviewers[reviewer]['requested_changes'] = True

            for comment in review_comments:
                reviewer = comment['user']['login']
                if reviewer != pr_details['user']['login']:
                    if reviewer not in reviewers:
                        reviewers[reviewer] = {
                            'reviews': 0,
                            'comments': 0,
                            'approved': False,
                            'requested_changes': False
                        }
                    reviewers[reviewer]['comments'] += 1

            if reviewers:
                print(f"\n{'='*80}")
                print("👥 REVIEWER COLLABORATION METRICS")
                print('='*80)

                defects_detected = self.detect_defects_in_comments(review_comments, reviews)
                mentoring_comments = self.detect_mentoring_comments(review_comments, reviews)
                wait_times = self.calculate_review_wait_times(timeline)

                for reviewer, stats in reviewers.items():
                    print(f"\n🧑‍💻 Reviewer: {reviewer}")
                    print(f"  {'─'*76}")

                    total_interactions = stats['reviews'] + stats['comments']
                    print(f"  📊 Participation: {total_interactions} interactions ({stats['reviews']} reviews, {stats['comments']} comments)")
                    print(f"  ✨ Quality: {defects_detected.get(reviewer, 0)} defects, {mentoring_comments.get(reviewer, 0)} mentoring")
                    print(f"  🎯 Status: {'✅ Approved' if stats['approved'] else '⏳ Pending'}")

                    if reviewer in wait_times:
                        print(f"  ⚡ Response: {wait_times[reviewer]:.1f} hours")

                    participation_score = min((total_interactions / 5) * 100, 100)
                    comment_density = stats['comments'] / stats['reviews'] if stats['reviews'] > 0 else 0
                    comment_density_score = min((comment_density / 5.5) * 100, 100)
                    defect_score = min((defects_detected.get(reviewer, 0) / 2) * 100, 100)
                    quality_score = (comment_density_score * 0.5 + defect_score * 0.5)

                    responsiveness_score = 0
                    if reviewer in wait_times:
                        responsiveness_score = max(100 - (wait_times[reviewer] / 24 * 100), 0)

                    knowledge_score = (mentoring_comments.get(reviewer, 0) / total_interactions * 100) if total_interactions > 0 else 0

                    final_score = (
                        participation_score * 0.40 +
                        quality_score * 0.35 +
                        responsiveness_score * 0.15 +
                        knowledge_score * 0.10
                    )

                    print(f"  🏆 Collaboration Score: {final_score:.1f}/100")

            print(f"\n{'='*80}")

            return {
                'pr_number': pr_number,
                'overall_quality': overall_quality,
                'timing_metrics': timing_metrics,
                'reviewers': reviewers
            }

        except Exception as e:
            print(f"❌ Error analyzing PR: {str(e)}")
            import traceback
            traceback.print_exc()
            return None

    def analyze_multiple_prs(self, pr_urls):
        """Analyze multiple PRs"""
        results = []

        for pr_url in pr_urls:
            result = self.analyze_pr(pr_url.strip())
            if result:
                results.append(result)

        if len(results) > 1:
            print(f"\n\n{'='*80}")
            print("📊 SUMMARY ACROSS ALL PRS")
            print('='*80)

            avg_quality = statistics.mean([r['overall_quality']['overall_score'] for r in results])
            print(f"\n  Average PR Quality Score: {avg_quality:.1f}/100")

            if 'cycle_time' in results[0]['timing_metrics']:
                avg_cycle_time = statistics.mean([r['timing_metrics']['cycle_time'] for r in results if 'cycle_time' in r['timing_metrics']])
                print(f"  Average Cycle Time: {avg_cycle_time:.1f} hours ({avg_cycle_time/24:.1f} days)")

def main():
    print("\n" + "="*80)
    print(" "*10 + "GitHub PR Quality & Collaboration Analyzer")
    print("="*80)

    token = input("\nEnter your GitHub Personal Access Token: ").strip()

    if not token:
        print("❌ Token is required!")
        return

    analyzer = GitHubPRAnalyzer(token)

    print("\nEnter PR URLs (one per line, press Enter twice when done):")
    print("Example: https://github.com/owner/repo/pull/123\n")

    pr_urls = []
    while True:
        url = input().strip()
        if not url:
            break
        pr_urls.append(url)

    if not pr_urls:
        print("❌ No PR URLs provided!")
        return

    analyzer.analyze_multiple_prs(pr_urls)

    print("\n" + "="*80)
    print("✅ Analysis complete!")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
