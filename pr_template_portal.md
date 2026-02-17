# Portal Pod PR Template

## 📋 Summary
<!-- Brief description of the UI/UX change -->

## 🎯 User Story
**As a** [user type]
**I want to** [action]
**So that** [benefit]

**Jira:** [JHBI-XXX](https://jira.company.com/browse/JHBI-XXX)

---

## 🎨 UI Changes

### Screenshots

#### Before
<!-- Screenshot of current state -->

#### After
<!-- Screenshot of new state -->

### Video Demo
<!-- For complex interactions, include Loom/recording link -->
🎥 [Demo Video](link-to-recording)

### Figma/Design
<!-- Link to design specs if applicable -->
🎨 [Figma Design](link)

---

## 🔨 Changes Made

### Frontend
- [ ] New component created
- [ ] Existing component modified
- [ ] Routing changes
- [ ] State management updates
- [ ] API integration changes

**Files Changed:**
<!-- List key files and what changed -->
- `src/components/PaymentList.tsx` - Added tenant filtering
- `src/api/payments.ts` - Updated API call signature
- `src/hooks/usePayments.ts` - New hook for data fetching

### Backend (if applicable)
- [ ] No backend changes
- [ ] API endpoint modified (coordinated with Unity team)
- [ ] New API endpoint needed: [link to Unity PR]

---

## 🌐 Browser Testing

Tested on:
- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)

Mobile Testing:
- [ ] iOS Safari
- [ ] Android Chrome
- [ ] Responsive design verified (320px - 1920px)

**Browser Issues:**
<!-- Note any browser-specific issues or workarounds -->

---

## ♿ Accessibility

- [ ] Keyboard navigation works (Tab, Enter, Esc)
- [ ] Screen reader compatible (tested with NVDA/VoiceOver)
- [ ] Color contrast meets WCAG AA standards
- [ ] Focus indicators visible
- [ ] Alt text for all images
- [ ] ARIA labels for interactive elements
- [ ] Form validation messages announced

**Accessibility Notes:**
<!-- Any specific accessibility considerations -->

---

## 🧪 Testing

### Manual Testing
- [ ] Happy path tested
- [ ] Error states tested (API errors, network failure)
- [ ] Loading states verified
- [ ] Empty states handled
- [ ] Permission-based rendering tested

### Edge Cases
- [ ] Very long text strings (overflow handling)
- [ ] Empty/null data
- [ ] Large datasets (pagination/virtualization)
- [ ] Slow network (loading indicators)
- [ ] Offline behavior

### Automated Testing
- [ ] Unit tests added/updated
- [ ] Component tests passing
- [ ] E2E tests added (if applicable)
- [ ] Test coverage: X%

---

## 🔌 API Changes

- [ ] **No API changes**
- [ ] **Using existing API** - No Unity coordination needed
- [ ] **New API endpoint** - Unity PR: [link]
- [ ] **Modified API contract** - Unity PR: [link]

### API Contract
<!-- If API changes, document the contract -->

**Endpoint:** `GET /api/v1/payments`

**Request:**
```typescript
interface PaymentRequest {
  tenant_id: string;
  start_date: string;
  end_date: string;
  page: number;
  limit: number;
}
```

**Response:**
```typescript
interface PaymentResponse {
  data: Payment[];
  pagination: {
    total: number;
    page: number;
    pages: number;
  };
}
```

### Error Handling
<!-- How does the UI handle API errors? -->
- 400 errors: Display validation message
- 401 errors: Redirect to login
- 403 errors: Show "Access Denied" message
- 404 errors: Show "No data found"
- 500 errors: Show generic error + retry button

---

## 🎭 Feature Flag

- [ ] **No feature flag needed**
- [ ] **Feature flag:** `feature_payment_filtering`
  - **Default:** OFF
  - **Rollout plan:** Gradual rollout starting with 10% of users
  - **Kill switch:** Can disable immediately if issues

**Feature Flag Configuration:**
```typescript
if (featureFlags.isEnabled('feature_payment_filtering')) {
  // New UI
} else {
  // Old UI (fallback)
}
```

---

## 🎨 UX Decisions

### Design Choices
<!-- Document any UX decisions made and rationale -->

**Decision 1:** Used dropdown instead of multi-select
**Rationale:** User research showed 90% of users filter by single tenant

**Decision 2:** Added loading skeleton instead of spinner
**Rationale:** Better perceived performance

### User Feedback
<!-- If you got feedback from users or stakeholders -->

---

## 🚀 Deployment

### Environment Variables
<!-- Any new env vars needed? -->
- [ ] No new environment variables
- [ ] New variables: <!-- list -->

```bash
REACT_APP_FEATURE_PAYMENT_FILTERING=false
REACT_APP_API_BASE_URL=https://api.jhbi.com
```

### Build
- [ ] Production build tested
- [ ] Bundle size impact: <!-- X KB increase/decrease -->
- [ ] No console errors in production mode

### Deployment Steps
1. Merge to main
2. CI/CD builds and deploys to staging
3. Verify in staging environment
4. Promote to production
5. Monitor for 1 hour post-deployment

---

## ⚠️ Breaking Changes

- [ ] **No breaking changes**
- [ ] **Breaking change:** <!-- describe -->

**Migration Path:**
<!-- How do users adapt to the change? -->

---

## 🔄 Rollback Plan

**If issues arise:**
1. Disable feature flag (immediate rollback)
2. OR revert deployment: `kubectl rollout undo deployment/portal-frontend`
3. Notify in #engineering-portal

**Risk Level:** 🟢 Low / 🟡 Medium / 🔴 High

---

## 📊 Metrics to Monitor

Post-deployment, monitor:
- [ ] Page load time (< 2 seconds)
- [ ] API error rate (< 1%)
- [ ] User session duration
- [ ] Feature adoption rate (if new feature)

**Dashboard:** [Link to DataDog/CloudWatch dashboard]

---

## ✅ Checklist

- [ ] Self-reviewed the diff
- [ ] Tested in all required browsers
- [ ] Accessibility verified
- [ ] Mobile responsive
- [ ] API integration working
- [ ] Error states handled gracefully
- [ ] Loading states implemented
- [ ] Feature flag configured (if applicable)
- [ ] No console errors
- [ ] Bundle size acceptable
- [ ] All CI/CD checks passing

---

## 🔍 Review Focus Areas

**Please pay special attention to:**
<!-- Guide reviewers on what to focus on -->
- API error handling (src/components/PaymentList.tsx, lines 45-60)
- Responsive design breakpoints (styles.css, lines 120-150)
- Accessibility of new filter component

---

## 📝 Documentation Updates

- [ ] Component documentation updated
- [ ] Storybook story added/updated
- [ ] API documentation updated (if changes)
- [ ] User guide updated (if user-facing change)

---

## 📞 Questions or Concerns?

**Slack:** #portal-team or tag @portal-lead

**Related Documentation:**
- [Portal Design System](link)
- [API Documentation](link)
- [Accessibility Guidelines](link)
