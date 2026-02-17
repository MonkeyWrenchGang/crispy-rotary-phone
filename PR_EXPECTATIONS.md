# Pull Request & Code Review Expectations

**Last Updated:** February 2026
**Teams:** Ingestion, Portal, Unity

---

## Table of Contents

1. [PR Size Guidelines](#pr-size-guidelines)
2. [Review Turnaround SLA](#review-turnaround-sla)
3. [PR Requirements by Pod](#pr-requirements-by-pod)
4. [Code Review Standards](#code-review-standards)
5. [Approval Workflow](#approval-workflow)
6. [Cross-Pod Dependencies](#cross-pod-dependencies)
7. [PR Templates](#pr-templates)

---

## PR Size Guidelines

### Target Sizes

| Size | Lines Changed | Review Time | Status |
|------|---------------|-------------|--------|
| **Small** | < 200 | ~15-30 min | ✅ Ideal |
| **Medium** | 200-400 | ~30-60 min | ⚠️ Acceptable |
| **Large** | 400-800 | 1-2 hours | 🔴 Avoid |
| **Too Large** | > 800 | 2+ hours | 🚫 Break it up |

### Breaking Down Large PRs

**Instead of one 1000-line PR, create:**
1. PR #1: Data model changes (150 lines)
2. PR #2: Business logic implementation (300 lines)
3. PR #3: API endpoints (200 lines)
4. PR #4: Tests and documentation (200 lines)

**Use Draft PRs** for early feedback on large features, then break into smaller mergeable PRs.

---

## Review Turnaround SLA

### Team Commitments

| Priority | First Review | Final Review | Merge |
|----------|--------------|--------------|-------|
| **🚨 Urgent/Blocking** | < 1 hour | Same day | Immediate after approval |
| **High** | < 4 hours | Same day | Within 24 hours |
| **Normal** | Same day | Within 1 day | Within 2 days |
| **Low/Refactor** | Within 1 day | Within 2 days | Flexible |

### Review Capacity
- Each developer should spend ~20% of sprint capacity on code reviews
- Rotate "reviewer on duty" weekly for faster response
- Flag urgent PRs in #engineering-reviews Slack channel
- Mention reviewers in standup if PR is blocking

### Stale PR Protocol
- **3 days old:** Reviewer pings author for status
- **5 days old:** Escalate to engineering lead
- **1 week old:** Close and re-open with smaller scope

---

## PR Requirements by Pod

### Ingestion Pod

**What to Include:**
- ✅ Schema changes with migration script
- ✅ Sample input/output data
- ✅ CDC metadata handling verified
- ✅ Data validation tests
- ✅ Performance impact measured (record throughput)
- ✅ Backward compatibility plan for schema changes

**Breaking Changes:**
- Must notify Portal and Unity teams 48 hours before merge
- Include migration guide in PR description
- Coordinate merge timing with downstream consumers

**Common Review Focus:**
- Data quality checks
- Error handling for malformed source data
- Idempotency of ingestion jobs
- Impact on downstream silver layer

---

### Portal Pod

**What to Include:**
- ✅ Screenshots/video for UI changes
- ✅ Browser compatibility tested (Chrome, Firefox, Safari, Edge)
- ✅ Mobile responsiveness verified
- ✅ Accessibility (WCAG) considerations
- ✅ UX decisions documented
- ✅ API contract changes coordinated with Unity

**Breaking Changes:**
- API contract changes require Unity team review
- User-facing changes require Product Owner sign-off
- Feature flags for gradual rollout

**Common Review Focus:**
- User experience consistency
- Error messages and edge cases
- Loading states and performance
- Security (XSS, CSRF, auth)

---

### Unity Pod (Integration Layer)

**What to Include:**
- ✅ API contract definition (OpenAPI/Swagger)
- ✅ Backward compatibility verification
- ✅ Integration test coverage
- ✅ Example requests/responses
- ✅ Error handling for all failure modes
- ✅ Cross-pod impact analysis

**Breaking Changes:**
- Must have both Ingestion and Portal team approval
- Versioned APIs (v1, v2) preferred over breaking changes
- Coordinated deployment plan required

**Common Review Focus:**
- API design consistency
- Error response standards
- Performance under load
- Data transformation logic

---

## Code Review Standards

### What Reviewers Must Check

#### 🚨 BLOCKERS (Must fix before merge)
- [ ] Security vulnerabilities (SQL injection, XSS, etc.)
- [ ] Correctness bugs
- [ ] Secrets/credentials committed
- [ ] Breaking changes without coordination
- [ ] Missing tests for critical paths
- [ ] Data loss risk

#### ⚠️ MAJOR (Should fix)
- [ ] Poor error handling
- [ ] Performance concerns
- [ ] Maintainability issues
- [ ] Technical debt without plan
- [ ] Incomplete documentation
- [ ] Code standards violations

#### 💡 MINOR (Suggestions)
- [ ] Code style improvements
- [ ] Refactoring opportunities
- [ ] Better naming
- [ ] Optimization ideas

#### 🤔 QUESTIONS
- [ ] Clarification on approach
- [ ] Understanding design decisions
- [ ] Learning opportunities

### Comment Template

```markdown
🚨 BLOCKER: [Describe the critical issue]
Suggested fix: [Provide specific guidance]

⚠️ MAJOR: [Describe the important issue]
Consider: [Provide alternative approach]

💡 MINOR: [Describe the suggestion]
Optional: [Explain why it might be better]

🤔 QUESTION: [Ask for clarification]
Context: [Explain why you're asking]
```

### Reviewer Responsibilities

**DO:**
- ✅ Review within SLA timeframe
- ✅ Provide constructive, actionable feedback
- ✅ Ask questions to understand, not criticize
- ✅ Approve with minor comments if non-blocking
- ✅ Test locally for complex changes
- ✅ Verify tests pass in CI/CD

**DON'T:**
- ❌ Nitpick formatting (use linters instead)
- ❌ Block for subjective style preferences
- ❌ Approve without reading ("LGTM 👍")
- ❌ Leave vague feedback ("this is confusing")
- ❌ Demand your preferred solution without discussion

---

## Approval Workflow

### Standard PRs
- **1 approval required** from pod team member
- Author can merge after approval
- CI/CD must pass before merge

### Complex PRs (any of):
- Changes to shared libraries/contracts
- Database migrations
- Architecture changes
- Security-sensitive code

**Requirements:**
- **2 approvals required**
- At least 1 from senior engineer
- Cross-pod review if affecting multiple teams

### Emergency Hotfixes
- **1 approval required** (can be async)
- Post-merge review acceptable
- Document in #engineering channel
- Retrospective item to prevent recurrence

---

## Cross-Pod Dependencies

### Coordination Protocol

#### 1. Identify Dependencies Early (Sprint Planning)
```markdown
Story: Add tenant filtering to payment API

Dependencies:
- Unity: New API parameter (1 day)
- Ingestion: Backfill tenant_id in raw tables (2 days)
- Portal: Update UI filters (1 day)

Sequence: Ingestion → Unity → Portal
```

#### 2. Use Draft PRs for Visibility
- Open draft PR when starting work
- Tag dependent teams for early feedback
- Convert to ready when complete

#### 3. Coordinate Merges
- Post in #engineering-cross-pod channel
- Merge in sequence (upstream first)
- Verify integration after all merges

#### 4. Use Feature Flags
```python
if feature_flags.is_enabled('tenant_filtering', tenant_id):
    # New code path
else:
    # Old code path (backward compatible)
```

### Cross-Pod Review Matrix

| PR Pod | Requires Review From | Reason |
|--------|---------------------|--------|
| Ingestion → Schema change | Unity | Data contract |
| Unity → API change | Portal, Ingestion | Consumers |
| Portal → API requirements | Unity | Backend coordination |
| Any → Shared library | All pods | Affects everyone |

---

## PR Templates

### Standard PR Template

Save as `.github/pull_request_template.md`:

```markdown
## 📋 Summary
Brief description of what this PR does (1-2 sentences)

## 🎯 Why
- Link to Jira ticket: [JHBI-XXX](link)
- Business justification or problem solved

## 🔨 What Changed
- Bullet list of specific changes
- Keep it factual and concise

## 🧪 Testing
- [ ] Unit tests added/updated
- [ ] Integration tests pass
- [ ] Manual testing completed
- [ ] Tested on dev environment
- [ ] Performance impact measured (if applicable)

## 📸 Screenshots (if UI changes)
Before | After
-------|-------
[img]  | [img]

## 🚀 Deployment Notes
- [ ] Database migrations included
- [ ] Environment variables needed
- [ ] Feature flags configured
- [ ] Backward compatible OR migration plan documented

## ✅ Checklist
- [ ] Self-reviewed the diff
- [ ] Added/updated documentation
- [ ] No secrets or credentials
- [ ] Follows team coding standards
- [ ] CI/CD passing

## 🔗 Related PRs
- Link to related/dependent PRs

## ⚠️ Breaking Changes
None / Describe any breaking changes

## 🔄 Rollback Plan
Describe how to rollback if issues arise
```

---

### Pod-Specific Templates

#### Ingestion Pod PR Template

```markdown
## Ingestion PR: [JHBI-XXX] Brief Title

### Data Source
- Source system: [iPay / PayCenter / EPS / CPS / etc.]
- Data type: [ACH / Wire / Card / etc.]

### Schema Changes
- [ ] DDL migration script included
- [ ] Rollback script included
- [ ] Backward compatible: Yes / No

### Sample Data
```json
// Include sample input/output
{
  "source_transaction_id": "...",
  "amount": 100.00,
  "_cdc_timestamp": "2026-02-17T10:00:00Z"
}
```

### Performance Impact
- Records processed per second: [before → after]
- Memory usage: [before → after]
- Query performance: [before → after]

### Downstream Impact
- [ ] Silver layer transformations updated
- [ ] Portal team notified (if API contract change)
- [ ] Unity team notified (if data model change)

### Testing
- [ ] Unit tests for data validation
- [ ] Integration tests with sample data
- [ ] Tested with 1M+ records
- [ ] CDC metadata verified
- [ ] Idempotency verified
```

---

#### Portal Pod PR Template

```markdown
## Portal PR: [JHBI-XXX] Brief Title

### User Story
As a [user type], I want to [action] so that [benefit]

### UI Changes
#### Screenshots
**Before:**
[screenshot]

**After:**
[screenshot]

#### Video Demo (for complex interactions)
[link to Loom/recording]

### Browser Testing
- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)
- [ ] Mobile responsive verified

### Accessibility
- [ ] Keyboard navigation works
- [ ] Screen reader compatible
- [ ] Color contrast meets WCAG AA
- [ ] Alt text for images

### API Changes
- [ ] No API changes
- [ ] API changes coordinated with Unity team
- [ ] Error handling tested

### Feature Flag
- [ ] Not applicable
- [ ] Feature flag: `feature_name` (default: off)

### UX Decisions
Document any UX choices made and rationale
```

---

#### Unity Pod PR Template

```markdown
## Unity PR: [JHBI-XXX] Brief Title

### API Changes
- [ ] No API changes
- [ ] New endpoint
- [ ] Modified endpoint (backward compatible)
- [ ] Breaking change (requires coordination)

### API Contract
```yaml
# OpenAPI/Swagger snippet
paths:
  /api/v1/payments:
    get:
      parameters:
        - name: tenant_id
          required: true
          schema:
            type: string
      responses:
        200:
          description: Success
        404:
          description: Not found
```

### Example Request/Response
```bash
# Request
curl -X GET "https://api.jhbi.com/v1/payments?tenant_id=FI_12345" \
  -H "Authorization: Bearer $TOKEN"

# Response
{
  "data": [...],
  "pagination": {...}
}
```

### Error Handling
- [ ] All error cases handled
- [ ] Consistent error response format
- [ ] Appropriate HTTP status codes
- [ ] Error logging included

### Cross-Pod Impact
**Ingestion Team:**
- [ ] No impact
- [ ] Requires data model change: [describe]

**Portal Team:**
- [ ] No impact
- [ ] Requires UI update: [describe]

### Performance
- [ ] Load tested with expected volume
- [ ] Response time: [X ms at Y req/sec]
- [ ] Database query optimized
- [ ] Caching strategy: [describe or N/A]

### Backward Compatibility
- [ ] Fully backward compatible
- [ ] Versioned API (v1 → v2)
- [ ] Breaking change with migration plan: [describe]

### Deployment Coordination
- [ ] Can deploy independently
- [ ] Requires coordinated deployment: [sequence]
```

---

## Review Examples

### Good Review Comments

**✅ Specific and actionable:**
```markdown
⚠️ MAJOR: Line 47 - This SQL query will perform a full table scan.

Consider adding an index on (tenant_id, transaction_date):
CREATE INDEX idx_tenant_date ON payments(tenant_id, transaction_date);

Or limit the query to specific date ranges.
```

**✅ Asks clarifying questions:**
```markdown
🤔 QUESTION: Line 92 - Why do we call the API twice here?

Is this intentional for retry logic, or can we combine these calls?
```

**✅ Teaches, doesn't dictate:**
```markdown
💡 MINOR: Line 134 - Using a dictionary comprehension here would be more Pythonic:

result = {k: v.upper() for k, v in data.items()}

But the current approach is fine if you prefer readability.
```

### Bad Review Comments

**❌ Vague:**
```markdown
This is confusing.
```

**❌ Nitpicky without value:**
```markdown
Can you rename this variable to `transactionDataList` instead of `txn_data`?
```

**❌ Dismissive:**
```markdown
Why would you do it this way? This is terrible.
```

---

## Metrics We Track (But Don't Weaponize)

### Health Indicators
- **PR Age:** Median time from open to merge
- **Review Time:** Time from "ready for review" to first review
- **Revision Cycles:** Average back-and-forth iterations
- **PR Size Distribution:** Percentage of small/medium/large PRs

### How We Use Metrics
- ✅ Identify process bottlenecks
- ✅ Spot teams that need help
- ✅ Celebrate improvements
- ❌ NOT used for individual performance reviews
- ❌ NOT used to create quotas

---

## Tools & Automation

### Required CI/CD Checks
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Linting (ESLint, Pylint, etc.)
- [ ] Code formatting (Prettier, Black, etc.)
- [ ] Security scan (Snyk, etc.)
- [ ] Build succeeds

### GitHub Settings
```yaml
# .github/CODEOWNERS
# Automatic reviewer assignment

# Ingestion pod
/ingestion/**  @ingestion-team

# Portal pod
/portal/**  @portal-team

# Unity pod
/unity/**  @unity-team

# Shared libraries require all teams
/shared/**  @ingestion-team @portal-team @unity-team
```

### Slack Integration
- PR opened → #engineering-reviews
- PR approved → Author notified
- PR stale (3 days) → Reminder sent
- PR merged → Team channel notification

---

## FAQs

### Q: What if I disagree with a review comment?
**A:** Discuss in the PR thread. If you can't reach consensus:
1. Try to understand the reviewer's concern
2. Explain your reasoning
3. If still stuck, involve engineering lead as tiebreaker
4. Document the decision for future reference

### Q: Can I merge my own PR?
**A:** Yes, after receiving required approvals. Use judgment:
- ✅ Safe to merge: Straightforward changes, CI passing
- ⚠️ Wait for author approval: Complex/risky changes

### Q: What if my PR is urgent but reviewers are unavailable?
**A:**
1. Post in #engineering-reviews with urgency explanation
2. Message reviewers directly on Slack
3. Mention in standup
4. If truly urgent (production down), merge with 1 approval and post-merge review

### Q: How do I handle a PR that's too large?
**A:**
1. Close the PR
2. Break into smaller, logical PRs
3. Use a feature branch for coordination
4. Open PRs in sequence: foundation → implementation → tests

### Q: What if CI/CD is failing due to infrastructure issues?
**A:**
1. Document the issue in PR
2. Get manual review approval
3. Merge only if confident the code is correct
4. Create ticket to fix CI/CD

---

## Sprint Integration

### PR Expectations Within Sprint

**Day 1-2 (Planning):**
- Draft PRs opened for visibility
- Dependencies identified

**Day 3-7 (Mid-sprint):**
- Active development and reviews
- Merge small PRs continuously

**Day 8-9:**
- All PRs should be in review
- No new PRs started

**Day 10 (Last day):**
- Only emergency fixes
- Open PRs = incomplete work

### Definition of Done
Work is not "done" until:
- ✅ Code complete
- ✅ Tests passing
- ✅ PR approved
- ✅ **Merged to main**
- ✅ Deployed to dev environment

---

## Continuous Improvement

### Retrospective Questions
- Are our PRs getting smaller over time?
- Is review turnaround meeting SLA?
- Are we catching bugs in review?
- Do review comments lead to better code?
- Are cross-pod dependencies handled smoothly?

### Monthly Review
Engineering leads review:
- PR size trends
- Review time trends
- Common blockers
- Team feedback

**Adjust these standards based on what works for your team.**

---

## Getting Help

- **Process questions:** #engineering-process
- **Technical questions:** #engineering-help
- **Urgent PR reviews:** #engineering-reviews
- **Cross-pod coordination:** #engineering-cross-pod

**Engineering Leads:**
- Ingestion Pod: [Name]
- Portal Pod: [Name]
- Unity Pod: [Name]

---

**Remember:** Code review is about learning, collaboration, and quality—not gatekeeping or finding fault. We're all on the same team.
