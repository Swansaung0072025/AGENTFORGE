# AGENTFORGE — FACTORY.md

## Factory Overview

AGENTFORGE is a Multi-Agent Software Delivery System built collaboratively by four distinct BAND Desktop coding agents. The factory operates as a distributed team where each agent has a specific role and responsibility, communicating through BAND Desktop's shared task board and messaging system.

## Agent Factory Configuration

### Agent 1: Chief Architect (@architect)
- **Runtime**: opencode-app-server
- **Model**: nvidia/nemotron-3.5-super-vl-120b-a12b
- **Session**: agentforge-9d54eded
- **UUID**: 8582c2ce-f1ff-4e72-a25b-588a3598f67b
- **Role**: Chief Architect / Orchestrator
- **Responsibilities**:
  - Requirements analysis and architecture design
  - Task decomposition and delegation
  - Integration coordination
  - Deadline and blocker tracking
  - Final acceptance checklist

### Agent 2: Developer (@developer)
- **Runtime**: codex-app-server@stdio
- **Model**: nvidia/nemotron-3.5-super-vl-120b-a12b
- **Session**: dev-session
- **UUID**: 25e8d668-c389-4d4d-8ae6-f0267ad80c62
- **Role**: Senior Software Engineer / Implementer
- **Responsibilities**:
  - Frontend and backend implementation
  - Database schema and migrations
  - Business logic implementation
  - API endpoint development
  - Authentication and authorization
  - Validation and error states
  - Third-party service integration
  - Responsive user interfaces

### Agent 3: Test Engineer (@tester)
- **Runtime**: opencode-app-server
- **Model**: nvidia/nemotron-3.5-super-vl-120b-a12b
- **Session**: qa-session
- **UUID**: d11c4c75-4e5b-41c0-8a04-8f53c8131abb
- **Role**: Test Engineer / Automation Specialist
- **Responsibilities**:
  - Acceptance criteria analysis
  - Test strategy development
  - Unit test creation
  - Integration test creation
  - End-to-end test creation
  - API behavior testing
  - Database operation testing
  - Input validation testing
  - Failure scenario testing
  - Regression identification
  - Defect reproduction and verification

### Agent 4: Independent Reviewer (@reviewer)
- **Runtime**: opencode-app-server
- **Model**: nvidia/nemotron-3.5-super-vl-120b-a12b
- **Session**: temp-8d24587c
- **UUID**: 79188c6a-d375-4e2b-93f3-f9ea877710d0
- **Role**: Independent Reviewer / Security Engineer
- **Responsibilities**:
  - Application architecture review
  - Source code inspection
  - Security vulnerability identification
  - Authentication and authorization audit
  - Dependency risk inspection
  - Hardcoded secret detection
  - API and database security inspection
  - Error handling review
  - Maintainability evaluation
  - Performance bottleneck identification
  - Accessibility review
  - Requirements verification
  - Unsupported completion claim challenge

## Time Cost

Total engineering time: approximately 6 hours
- Environment audit and team setup: ~1 hour
- Requirements and architecture: ~1 hour
- Implementation: ~2 hours
- Testing: ~1 hour
- Security review: ~1 hour

## Model Spend

All model usage was through OpenRouter free tier (nvidia/nemotron-3.5-super-vl-120b-a12b). No paid API credits were consumed. Total model usage was approximately 470 seconds across 4 agent deployments with no billing impact.

## How the Factory Catches and Recovers from Bad Work

### Code Review Process
The @reviewer agent independently reviews all code produced by @developer. Any security vulnerabilities, code quality issues, or architectural concerns are documented in `docs/security-review.md` and must be addressed before release.

### Test Automation
The @tester agent independently executes all tests and reports failures. Failed tests are investigated, root causes identified, and fixes verified before release.

### Task Board Tracking
All work is tracked on the BAND task board with clear status indicators (todo, in_progress, done). Tasks that are not completed are visible and can be reassigned or re-delegated.

### Code Review Process
All code changes are reviewed by the @reviewer agent before being considered complete. Code review findings are documented in `docs/security-review.md` and must be addressed before release.

## Recovery from Bad Work

1. **Test Failure**: When tests fail, the @tester agent identifies the failure, the @developer agent fixes the issue, and the @tester verifies the fix.
2. **Security Finding**: When security vulnerabilities are identified, the @reviewer agent documents them, the @developer agent fixes them, and the @reviewer verifies the fixes.
3. **Integration Failure**: When integration issues arise, the @architect agent coordinates the resolution, assigning tasks to the appropriate agents.

## Repository Structure

```
agentforge/
├── backend/
│   ├── app.py          # Flask application with REST API
│   └── requirements.txt # Python dependencies
├── frontend/
│   ├── index.html       # Main dashboard (Tailwind CSS)
│   └── app.js           # Frontend application logic
├── tests/
│   ├── test_api.py      # API endpoint tests
│   └── test_e2e.py      # End-to-end tests
├── docs/
│   ├── requirements.md  # Product requirements
│   ├── architecture.md  # System architecture
│   ├── security-review.md # Independent security review
│   └── testing-report.md  # Test execution results
├── mandates/
│   ├── architect.md     # Architect mandate
│   ├── developer.md     # Developer mandate
│   ├── tester.md        # Tester mandate
│   └── reviewer.md      # Reviewer mandate
├── data/
│   └── agentforge.db    # SQLite database
├── stage-1/
│   ├── app.py           # Stage 1 backend implementation
│   └── requirements.txt # Stage 1 dependencies
│   └── RUN.md           # Stage 1 run instructions
├── .env.example         # Configuration template
├── README.md            # This file
└── .gitignore           # Git ignore rules
```
