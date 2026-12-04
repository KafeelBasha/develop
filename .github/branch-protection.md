# Branch Protection Configuration

This file documents the **required** branch protection rules for `main` and `develop`.

Apply these settings via:
- **GitHub UI**: `github.com/KafeelBasha/develop → Settings → Branches → Add rule`
- **GitHub CLI**: run the script below (requires `gh` installed and authenticated)

---

## Protection rules for `main`

| Setting | Value |
|---|---|
| Branch name pattern | `main` |
| Require a pull request before merging | ✅ |
| Require approvals | `1` |
| Dismiss stale pull request approvals when new commits are pushed | ✅ |
| Require review from Code Owners | ❌ (enable if you add a CODEOWNERS file) |
| Require status checks to pass before merging | ✅ |
| Require branches to be up to date before merging | ✅ |
| Status checks that are required: | • `Lint (ruff)`<br>• `Test (pytest)` |
| Require conversation resolution before merging | ✅ |
| Do not allow bypassing the above settings | ✅ |
| Restrict who can push to matching branches | ❌ (optional: enable to limit to specific users/teams) |

**Effect**: 
- No direct commits to `main`
- PRs must have 1 approval + green CI before merge button is enabled
- Streamlit deploy only happens after a successful, approved merge

---

## Protection rules for `develop`

| Setting | Value |
|---|---|
| Branch name pattern | `develop` |
| Require a pull request before merging | ✅ |
| Require approvals | `1` |
| Dismiss stale pull request approvals when new commits are pushed | ✅ |
| Require status checks to pass before merging | ✅ |
| Require branches to be up to date before merging | ✅ |
| Status checks that are required: | • `Lint (ruff)`<br>• `Test (pytest)` |
| Require conversation resolution before merging | ✅ |
| Do not allow bypassing the above settings | ✅ |

**Effect**: 
- No direct commits to `develop`
- Feature branches (`feat/*`) require 1 approval + green CI before merging
- Integration point for all new work before releasing to `main`

---

## Applying via GitHub CLI (automated)

```bash
# Install GitHub CLI if not present: https://cli.github.com/
# Authenticate: gh auth login

# Apply main branch protection
gh api repos/KafeelBasha/develop/branches/main/protection \
  --method PUT \
  --field required_status_checks='{"strict":true,"contexts":["Lint (ruff)","Test (pytest)"]}' \
  --field enforce_admins=true \
  --field required_pull_request_reviews='{"dismiss_stale_reviews":true,"require_code_owner_reviews":false,"required_approving_review_count":1}' \
  --field restrictions=null \
  --field required_conversation_resolution=true

# Apply develop branch protection
gh api repos/KafeelBasha/develop/branches/develop/protection \
  --method PUT \
  --field required_status_checks='{"strict":true,"contexts":["Lint (ruff)","Test (pytest)"]}' \
  --field enforce_admins=true \
  --field required_pull_request_reviews='{"dismiss_stale_reviews":true,"require_code_owner_reviews":false,"required_approving_review_count":1}' \
  --field restrictions=null \
  --field required_conversation_resolution=true

echo "✅ Branch protection applied to main and develop"
```

---

## Applying via GitHub UI (manual)

1. Go to `https://github.com/KafeelBasha/develop/settings/branches`
2. Click **Add branch protection rule**
3. For `main`:
   - Branch name pattern: `main`
   - Check **Require a pull request before merging**
     - Required approvals: `1`
     - Check **Dismiss stale pull request approvals when new commits are pushed**
   - Check **Require status checks to pass before merging**
     - Check **Require branches to be up to date before merging**
     - Search and add: `Lint (ruff)`, `Test (pytest)`
   - Check **Require conversation resolution before merging**
   - Check **Do not allow bypassing the above settings**
   - Click **Create**
4. Repeat step 2-3 for `develop` with the same settings

---

## Validating protection is active

Run this from your local repo:

```bash
gh api repos/KafeelBasha/develop/branches/main/protection | jq '{
  required_status_checks: .required_status_checks.contexts,
  required_approving_review_count: .required_pull_request_reviews.required_approving_review_count,
  enforce_admins: .enforce_admins.enabled
}'

gh api repos/KafeelBasha/develop/branches/develop/protection | jq '{
  required_status_checks: .required_status_checks.contexts,
  required_approving_review_count: .required_pull_request_reviews.required_approving_review_count,
  enforce_admins: .enforce_admins.enabled
}'
```

Expected output:
```json
{
  "required_status_checks": [
    "Lint (ruff)",
    "Test (pytest)"
  ],
  "required_approving_review_count": 1,
  "enforce_admins": true
}
```

---

## What changes after protection is enabled

### Before (now)
- Anyone can push directly to `main` or `develop`
- Merge button is always clickable, even if CI fails
- No approval needed

### After (recommended)
- Direct pushes to `main` and `develop` are **rejected**
- Merge button is **disabled** until:
  1. CI passes (ruff + pytest green)
  2. 1 approval from another contributor
  3. All review comments are resolved
- Only then does the merge button become clickable

---

## Emergency override (use sparingly)

If you need to bypass protection (e.g., fixing a production incident), temporarily disable:

```bash
# Disable protection on main (emergency only)
gh api repos/KafeelBasha/develop/branches/main/protection --method DELETE

# Re-enable after fix (run the PUT command above)
```

**Better approach**: grant yourself admin bypass in the UI (`Settings → Branches → Allow specified actors to bypass`), then use `git push --force-with-lease` only when absolutely necessary.
