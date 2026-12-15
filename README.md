# -CA-query-intelligence
AI-powered CA Query Intelligence and Risk Management System


## Evaluation Metrics & Targets

| Component | Metric | Target (Realistic) | Owner |
| :--- | :--- | :--- | :--- |
| **Notice classification** | Accuracy / macro-F1 | 90%+ on the labeled set | M2 |
| **Field extraction** | Per-field F1 (section, tax year, deadline) | 90%+ on section and deadline | M2 |
| **Legal retrieval** | Recall@5, MRR | 85%+ recall@5 | M3 |
| **Answer quality** | Faithfulness and citation accuracy | No uncited legal claims | M3 |
| **Risk model** | PR-AUC, calibration, top-k precision | Beats the rules-only baseline | M4 |
| **Assignment** | Workload balance, skill match rate | Better than round-robin | M4 |
| **System** | End-to-end latency and cost per case | Reported from Langfuse | M5 / M1 |
