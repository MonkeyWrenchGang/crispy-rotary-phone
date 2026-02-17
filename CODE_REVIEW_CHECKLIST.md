# Code Review Checklist

Quick reference for reviewers to ensure consistent, thorough code reviews.

---

## 🚨 BLOCKERS - Must Fix Before Merge

**Security**
- [ ] No SQL injection vulnerabilities (parameterized queries used)
- [ ] No XSS vulnerabilities (input sanitized, output escaped)
- [ ] No secrets/credentials/API keys in code
- [ ] No PII/PCI data in logs or error messages
- [ ] Authentication and authorization properly implemented
- [ ] No hardcoded passwords or sensitive data

**Correctness**
- [ ] Code does what the PR description says
- [ ] No obvious bugs or logic errors
- [ ] Edge cases handled (null, empty, boundary values)
- [ ] No data loss risk
- [ ] Breaking changes coordinated with affected teams

**Testing**
- [ ] Critical paths have test coverage
- [ ] Tests actually test the right thing
- [ ] Tests pass in CI/CD
- [ ] No tests commented out or skipped without explanation

---

## ⚠️ MAJOR - Should Fix

**Code Quality**
- [ ] Code is readable and maintainable
- [ ] Functions/methods have single responsibility
- [ ] No excessive complexity (cyclomatic complexity < 10)
- [ ] Variable and function names are clear and descriptive
- [ ] No commented-out code (use git history instead)
- [ ] No TODOs without tickets

**Error Handling**
- [ ] Errors are caught and handled appropriately
- [ ] Error messages are helpful
- [ ] Failures are logged with context
- [ ] User-facing errors are friendly
- [ ] No silent failures (swallowing exceptions)

**Performance**
- [ ] No obvious performance issues
- [ ] Database queries are optimized (indexes used)
- [ ] No N+1 query problems
- [ ] Large datasets handled efficiently (pagination, streaming)
- [ ] No memory leaks

**Standards Compliance**
- [ ] Follows team coding standards
- [ ] Consistent with existing codebase patterns
- [ ] API follows REST conventions (if applicable)
- [ ] Follows established error response format

**Documentation**
- [ ] Public APIs have documentation
- [ ] Complex logic has explanatory comments
- [ ] README updated if behavior changes
- [ ] Architecture docs updated if design changes

---

## 💡 MINOR - Nice to Have (Suggestions Only)

**Code Style**
- [ ] Code could be more concise without losing clarity
- [ ] Nested logic could be flattened
- [ ] Duplicated code could be extracted to function
- [ ] Magic numbers could be named constants

**Improvements**
- [ ] Alternative approach might be cleaner
- [ ] Opportunity for refactoring
- [ ] Performance optimization possible (if measurable impact)
- [ ] Better error messages

---

## 🤔 QUESTIONS - Clarifications

- [ ] Why was this approach chosen over alternatives?
- [ ] Is this the intended behavior for edge case X?
- [ ] How does this interact with existing feature Y?
- [ ] What's the rollback plan if this causes issues?
- [ ] Have we considered the impact on [specific scenario]?

---

## Pod-Specific Checks

### 🔵 Ingestion Pod

**Data Quality**
- [ ] Data validation rules implemented
- [ ] CDC metadata fields populated correctly
- [ ] Idempotency verified (safe to re-run)
- [ ] Schema changes backward compatible
- [ ] Sample data provided for testing

**Performance**
- [ ] Tested with realistic data volumes (1M+ records)
- [ ] Throughput measured (records/second)
- [ ] Memory usage acceptable
- [ ] Latency from source to raw < 5 minutes

**Downstream Impact**
- [ ] Silver layer transformations considered
- [ ] Unity team notified of data model changes
- [ ] Portal team notified if affects UI

---

### 🟢 Portal Pod

**User Experience**
- [ ] UI matches design specs (Figma)
- [ ] Loading states implemented
- [ ] Error states handled gracefully
- [ ] Empty states handled
- [ ] Success feedback provided to user

**Accessibility**
- [ ] Keyboard navigation works (Tab, Enter, Esc)
- [ ] Screen reader compatible
- [ ] Color contrast meets WCAG AA
- [ ] Focus indicators visible
- [ ] Alt text for images

**Browser Compatibility**
- [ ] Screenshots provided
- [ ] Tested in Chrome, Firefox, Safari, Edge
- [ ] Mobile responsive (320px - 1920px)
- [ ] No console errors

**API Integration**
- [ ] Error handling for API failures
- [ ] Loading indicators during API calls
- [ ] Retry logic if appropriate
- [ ] Unity team review if API changes

---

### 🟣 Unity Pod (Integration)

**API Design**
- [ ] RESTful conventions followed
- [ ] Request/response examples provided
- [ ] OpenAPI/Swagger spec updated
- [ ] Versioning strategy clear (if breaking change)

**Error Handling**
- [ ] Consistent error response format
- [ ] Appropriate HTTP status codes
- [ ] Helpful error messages
- [ ] All error scenarios tested

**Performance**
- [ ] Load tested under expected volume
- [ ] Response time < 200ms (p95)
- [ ] Database queries optimized
- [ ] Caching strategy documented

**Cross-Pod Impact**
- [ ] Ingestion team review if data model change
- [ ] Portal team review if API contract change
- [ ] Breaking changes coordinated
- [ ] Deployment sequence defined

---

## Sprint Context

**Sprint Alignment**
- [ ] PR addresses the story acceptance criteria
- [ ] Story points/estimate seem accurate
- [ ] Work completed within sprint (not carrying over)
- [ ] No scope creep (new work should be new story)

**Definition of Done**
- [ ] Code complete and reviewed
- [ ] Tests written and passing
- [ ] Documentation updated
- [ ] Ready to merge (not waiting on other PRs)
- [ ] Deployable to production

---

## Comment Templates

### Blocker
```markdown
🚨 BLOCKER: [Specific issue]

This needs to be fixed because [reason/risk].

Suggested fix:
[Provide specific guidance or code example]
```

### Major Issue
```markdown
⚠️ MAJOR: [Issue description]

Consider [alternative approach] because [reason].

Example:
[Code example if helpful]
```

### Minor Suggestion
```markdown
💡 MINOR: [Suggestion]

This would be cleaner/more performant/more readable if [suggestion].

But current approach works fine - this is optional.
```

### Question
```markdown
🤔 QUESTION: [What you're asking about]

I'm trying to understand [specific aspect]. Can you help me understand
why [this choice] over [alternative]?
```

### Learning Moment
```markdown
ℹ️ FYI: [Interesting insight]

I learned that [something] from this PR. Thanks for teaching me!
```

---

## Review Speed Guidelines

| PR Size | Review Time Target |
|---------|-------------------|
| < 200 lines | 15-30 minutes |
| 200-400 lines | 30-60 minutes |
| 400-800 lines | 1-2 hours |
| > 800 lines | Ask author to split it |

**If you can't review within SLA:**
- Comment: "I'll review this by [time]"
- Or tag another team member to help
- Don't let PRs go stale

---

## Approval Decision Tree

```
Can this PR be deployed safely?
├─ Yes
│  ├─ Are there minor suggestions?
│  │  ├─ Yes → "Approve with comments" (trust author to address)
│  │  └─ No → "Approve"
│  └─ Request changes if author should verify something
└─ No → "Request changes" with specific blockers
```

**When to "Approve with comments":**
- Minor style suggestions
- Optional refactoring ideas
- Questions that don't block merge
- Trust author to address before merging

**When to "Request changes":**
- Security issues
- Correctness bugs
- Missing tests for critical paths
- Breaking changes not coordinated

---

## Anti-Patterns to Avoid

**❌ Rubber Stamping**
```
LGTM 👍
```
*No comments, approved in 30 seconds, clearly didn't read it.*

**❌ Nitpicking**
```
Can you rename this variable from `data` to `paymentData`?
Can you add a space here?
This comment should end with a period.
```
*47 comments about formatting. Use a linter instead.*

**❌ Vague Feedback**
```
This is confusing.
I don't like this approach.
```
*Not specific, not actionable, not helpful.*

**❌ Blocking on Style**
```
REQUEST CHANGES: Use map instead of forEach
```
*Personal preference shouldn't block merge.*

---

## Good Review Examples

**✅ Specific and Actionable**
```markdown
⚠️ MAJOR: Line 47 - This SQL query will perform a full table scan.

Consider adding an index on (tenant_id, transaction_date):

CREATE INDEX idx_tenant_date ON payments(tenant_id, transaction_date);

This should improve query time from ~2s to ~50ms based on our data volume.
```

**✅ Educational**
```markdown
💡 MINOR: Line 89 - Python 3.10+ has a cleaner syntax for this:

match payment_type:
    case "ACH": process_ach()
    case "WIRE": process_wire()
    case _: raise ValueError()

But your if/elif approach works perfectly fine. Just FYI!
```

**✅ Asks Questions**
```markdown
🤔 QUESTION: Line 134 - I see we're calling the API twice here.

Is this intentional for retry logic, or is it a bug? If it's retry logic,
should we add exponential backoff?
```

---

## After Approval

**Author Responsibilities:**
- Address all blocker comments
- Consider major suggestions
- Respond to questions
- Verify CI/CD passing
- Merge when ready (don't wait unless coordinated deployment)

**Reviewer Responsibilities:**
- Be responsive to follow-up questions
- Re-review if significant changes made
- Don't ghost the author

---

## Metrics (Track but Don't Weaponize)

**Healthy Team Indicators:**
- Average review time < 4 hours
- < 10% of PRs over 3 days old
- Average PR size < 300 lines
- < 3 revision cycles per PR
- Feedback is mostly Major/Minor, not Blockers

**Unhealthy Patterns:**
- Many PRs sitting unreviewed
- Rubber stamp approvals (no comments)
- Nitpick wars (20+ minor comments)
- Large PRs (800+ lines) common
- Blockers found in review (should catch earlier)

---

## Getting Help

**Questions about review standards:** #engineering-process

**Need another reviewer:** Tag team in PR

**Disagreement on feedback:** Escalate to engineering lead

**PR review taking too long:** Post in #engineering-reviews

---

**Remember:** Code review is about:
- ✅ Catching bugs early
- ✅ Sharing knowledge
- ✅ Maintaining quality
- ✅ Learning from each other

**Not about:**
- ❌ Asserting authority
- ❌ Finding fault
- ❌ Enforcing personal preferences
- ❌ Gatekeeping

**We're all on the same team building great software together.**
