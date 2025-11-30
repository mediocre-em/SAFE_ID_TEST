# SAFE: Structured Analysis of Family Violence Evidence
**Constitutional AI for Domestic Violence Pattern Detection**

---

## 🚀 PROJECT STATUS

**Phase**: Ready to start Phase 1, Month 1, Week 1
**Timeline**: 9 months to production
**Confidence**: 85%

**Last Updated**: November 29, 2025

---

## 📁 PROJECT STRUCTURE

```
/home/claude/safe/
├── README.md                          ← You are here
├── READY_TO_START.md                  ← START HERE: Complete navigation guide
├── EXECUTIVE_SUMMARY.md               ← Non-technical overview
├── FINAL_SUMMARY_PATH_B.md            ← Decision framework & recommendation
│
├── database/
│   └── DATABASE_SCHEMA_V2_EXECUTABLE.sql  ← PostgreSQL schema (production-ready)
│
└── docs/
    ├── specifications/                ← Core architecture documents
    │   ├── PATH_B_FINAL_SPECIFICATION_V2.md
    │   ├── PRIVACY_AND_ERASURE_STRATEGY.md
    │   ├── SAFE_THREAT_MODEL.md
    │   ├── MULTITENANT_JURISDICTION_FRAMEWORK.md
    │   └── ARCHITECTURE_COMPARISON.md
    │
    ├── implementation/                ← Implementation guides
    │   ├── WEEK_1_PLAN.md
    │   ├── PRODUCTION_ROADMAP.md
    │   └── PATH_B_COMPLETE_GUIDE.md
    │
    └── stress-tests/                  ← Architecture validation
        ├── STRESS_TEST_PART1.md
        ├── STRESS_TEST_PART2.md
        ├── STRESS_TEST_PART3_FINAL.md
        ├── STRESS_TEST_LEVEL_2.md
        └── UPDATES_COMPLETE_SUMMARY.md
```

---

## 🎯 QUICK START

### Option 1: Jump Right In (35 min to coding)
```bash
# 1. Read navigation guide (5 min)
cat READY_TO_START.md

# 2. Read Week 1 plan (15 min)
cat docs/implementation/WEEK_1_PLAN.md

# 3. Set up database (15 min)
createdb safe_constitutional_ai
psql safe_constitutional_ai < database/DATABASE_SCHEMA_V2_EXECUTABLE.sql
psql safe_constitutional_ai -c "\dt"  # Verify 25+ tables created

# 4. Start coding!
```

### Option 2: Deep Dive First (2.5 hours)
```bash
# Read core specifications
cat docs/specifications/PATH_B_FINAL_SPECIFICATION_V2.md
cat docs/specifications/PRIVACY_AND_ERASURE_STRATEGY.md
cat docs/specifications/SAFE_THREAT_MODEL.md
cat docs/implementation/WEEK_1_PLAN.md

# Then proceed to setup
```

---

## 📚 DOCUMENT GUIDE

### **Start Here** 🔴
1. `READY_TO_START.md` - Complete navigation guide
2. `docs/implementation/WEEK_1_PLAN.md` - Your immediate work plan
3. `database/DATABASE_SCHEMA_V2_EXECUTABLE.sql` - Database schema

### **Core Specifications** 🟡
- `docs/specifications/PATH_B_FINAL_SPECIFICATION_V2.md` - Master specification
- `docs/specifications/PRIVACY_AND_ERASURE_STRATEGY.md` - GDPR compliance
- `docs/specifications/SAFE_THREAT_MODEL.md` - Security & adversaries

### **Implementation** 🟢
- `docs/implementation/PRODUCTION_ROADMAP.md` - 9-month timeline
- `docs/implementation/PATH_B_COMPLETE_GUIDE.md` - Complete implementation guide

### **Reference** 🔵
- `docs/stress-tests/` - Architecture validation & testing
- `EXECUTIVE_SUMMARY.md` - For stakeholders
- `FINAL_SUMMARY_PATH_B.md` - Decision rationale

---

## 🏗️ WHAT WE'RE BUILDING

SAFE is a constitutional AI system for domestic violence intelligence that:

✅ **Analyzes patterns** across 6 independent knowledge domains (Q1-Q6)
✅ **Protects survivors** through constitutional safety guarantees
✅ **Prevents dual-use** by blocking operational TTP detail from public
✅ **Maintains audit integrity** while enabling GDPR right to erasure
✅ **Resists adversaries** through threat modeling and defenses
✅ **Never predicts individuals** - only analyzes patterns

**Constitutional Principles**:
- Survivor safety above all else
- Silo independence (no domain dominance)
- Evidence preservation
- No harm hierarchies
- Immutable audit trail
- Right to erasure compliance

---

## 🔧 PREREQUISITES

**Required**:
- PostgreSQL 14+
- Python 3.11+
- Git

**Recommended**:
- VS Code or similar editor
- pgAdmin or database GUI
- pytest (testing)
- structlog (logging)

---

## 📅 TIMELINE

**Month 1-2**: Foundation + Q3 Silo
- Database setup
- Signal governance
- Q3 lived experience classifier
- Constitutional enforcement framework

**Month 3-4**: Silo Expansion
- Q1, Q2, Q4, Q5, Q6 operational
- Silo isolation verified
- Citation chain detection

**Month 5-6**: Fusion + Patterns
- Multi-silo convergence
- Pattern detection
- TTP automation integration

**Month 7**: Risk + Safety
- Risk geometry engine
- Output safety layer
- Role-based access

**Month 8**: Integration
- Frontend integration
- Full end-to-end flow
- Governance operational

**Month 9**: Testing + Deployment
- Full corpus processing
- Security audit
- Production deployment

---

## ✅ PHASE 1 SUCCESS CRITERIA

**By end of Month 2**:

Technical:
- ✅ PostgreSQL database deployed
- ✅ 500+ signals processed
- ✅ Q3 silo operational
- ✅ Constitutional enforcement active
- ✅ Test coverage >70%

Governance:
- ✅ Bootstrap council operational (4 members)
- ✅ First governance vote completed
- ✅ 0 constitutional violations

Quality:
- ✅ 0 silo boundary violations
- ✅ 100% provenance integrity
- ✅ Duplicate detection working

---

## 🔐 SECURITY & PRIVACY

**Privacy Architecture**:
- All PII encrypted with per-subject keys
- Right to erasure via key destruction
- Pseudonymized audit trail (no identifiers)
- GDPR-compliant by design

**Threat Model**:
- 8 documented threat scenarios
- Adversarial test suite
- Data poisoning detection
- Probing attack prevention
- Exfiltration monitoring

See `docs/specifications/PRIVACY_AND_ERASURE_STRATEGY.md` and `SAFE_THREAT_MODEL.md`

---

## 📊 METRICS

**Current Status**:
- Documents: 16 files, 356 KB
- Database tables: 25+ tables
- Constitutional articles: 177 articles across 13 modules
- Test scenarios: 50+ documented
- Threat scenarios: 8 modeled

**Phase 1 Targets**:
- Signals processed: 500+
- Test coverage: >70%
- Constitutional compliance: 100%
- Silo isolation: 100%

---

## 🤝 GOVERNANCE

**Bootstrap Council** (Months 1-3):
- Em (founder)
- Claude (AI advisor)
- 2 human advisors (survivor + technical)
- Approval: 2/4 required

**Alpha Council** (Months 4-6):
- 5 members
- Approval: 3/5 required

**Production Council** (Month 7+):
- 7 members (per Module 8)
- Approval: varies by change tier
- Full constitutional authority

---

## 🐛 REPORTING ISSUES

During development:
1. Document in bootstrap council notes
2. Check constitutional articles for guidance
3. Raise with advisors if needed
4. Log decision in governance_events table

Constitutional conflicts:
1. Never resolve silently
2. Document both sides
3. Council vote required
4. Log outcome immutably

---

## 📞 SUPPORT

**Documentation**: All answers in `/home/claude/safe/docs/`
**Week 1 Help**: See `docs/implementation/WEEK_1_PLAN.md`
**Constitutional Questions**: Refer to modules in `/mnt/project/`
**Privacy Questions**: See `docs/specifications/PRIVACY_AND_ERASURE_STRATEGY.md`
**Security Questions**: See `docs/specifications/SAFE_THREAT_MODEL.md`

---

## 🎓 FOR NEW CONTRIBUTORS

**Day 1**: Read READY_TO_START.md, EXECUTIVE_SUMMARY.md
**Day 2**: Read Module 1 (Foundational Principles)
**Day 3**: Read DATABASE_SCHEMA_V2_EXECUTABLE.sql, set up PostgreSQL
**Day 4**: Read PRIVACY_AND_ERASURE_STRATEGY.md, SAFE_THREAT_MODEL.md
**Day 5**: Read WEEK_1_PLAN.md, ready to contribute

---

## 🚀 NEXT STEPS

1. ✅ Read `READY_TO_START.md` (5 min)
2. ✅ Read `docs/implementation/WEEK_1_PLAN.md` (15 min)
3. ✅ Set up PostgreSQL
4. ✅ Run `database/DATABASE_SCHEMA_V2_EXECUTABLE.sql`
5. ✅ Start Week 1, Day 1

---

## 📜 LICENSE

TBD - Constitutional framework will require open governance

---

## ✨ THE VISION

SAFE exists to make domestic violence patterns visible without:
- Predicting individuals
- Ranking harms
- Exposing survivors
- Teaching perpetrators
- Becoming surveillance tech

**It's constitutional AI for harm intelligence.**

**Let's build it.** 🚀
