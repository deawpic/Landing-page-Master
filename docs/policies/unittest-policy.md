# Policy: Strict Token Optimization & Test Control (Zero-Test by Default)

This policy applies to every agent, script, and contributor operating inside **Landing-page-Master**. It is enforced both socially (`AGENTS.md`) and programmatically (`harness/test_guardian.py`).

---

## 1. Decision Flow

```mermaid
flowchart TD
    Prompt["<b>Incoming User Prompt</b>"] --> Check{"Contains Explicit<br/>Test Trigger?"}
    Check -- "No (Default)" --> Impl["<b>Implementation-Only Mode</b><br/>- No test creation or edits<br/>- No autonomous test runner calls<br/>- Use static checks (exit code 0)"]
    Check -- "Yes (Opt-In)" --> Test["<b>Targeted Testing Mode</b><br/>- Single file/function scope only<br/>- Log suppression flags required<br/>- Max 2 auto-fix attempts"]
    Test --> Result{"Pass?"}
    Result -- "Yes" --> Done["<b>Done & Report</b>"]
    Result -- "No" --> Attempt{"Attempt < 2?"}
    Attempt -- "Yes" --> Fix["<b>Targeted Fix & Re-run</b>"] --> Test
    Attempt -- "No" --> Stop["<b>Hard Stop</b><br/>Revert broken test edits,<br/>report &lt; 5 lines, ask user"]
```

---

## 2. Default Mode: Zero-Test Policy (Implementation-Only)

- **Do NOT create, update, mock, or delete** any test files (`*.test.*`, `*.spec.*`, `tests/`, `__tests__/`).
- **Do NOT execute** test runners (`pytest`, `vitest`, `jest`, `npm test`, `cargo test`) autonomously.
- **Do NOT read** existing test files unless a broken import in production code prevents compilation.

---

## 3. Explicit Opt-In Triggers

Transition to **Testing Mode** only when the user prompt explicitly includes one of:
- `"write test"`, `"unit test"`, `"test this"`, `"run tests"`, `"run test"`, `"generate test suite"`
- `"เขียนเทส"`, `"รันเทส"`, `"ทดสอบระบบ"`

---

## 4. Log-Suppressed Commands (When Testing Mode Is Active)

| Language | Required Command Pattern |
| :--- | :--- |
| Python | `pytest <path> -q --tb=short --maxfail=1` |
| TypeScript | `npx vitest run <path> --reporter=compact` |
| JavaScript | `npm test -- <path> --bail` |
| Go | `go test -v -run <TestName> <pkg>` |
| Rust | `cargo test <test_name> -- --nocapture` |

---

## 5. Lightweight Static Verification Alternatives

| Stack | Default Static Checks |
| :--- | :--- |
| Python Harness | `python -m py_compile <files>`, `ruff check`, `mypy --quick` |
| Landing Page (TS/React) | `npx tsc --noEmit`, `npm run lint`, `python -m harness.cli audit-page --path sites/<slug>` |
| Documentation | `python -m harness.cli audit-doc --path <file.md>` |
