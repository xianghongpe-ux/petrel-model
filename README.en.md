# 海燕党 Model Repository · 模型仓库

> **Party name: PETREL AI PARTY** ｜ **Chinese name: 海燕党** ｜ **Founder: LIU HAIYAN（刘海燕）**

This repository is the **AI model repository** of the PETREL AI PARTY open-source
protocol network. It hosts the DZN (Decentralized Zenith Network) governance model —
the distributed AI layer whose supreme design rule is **"AI advises, never decides."**

## Repository layout

```
03-model/
├── GENESIS.md              # Genesis inscription (shared)
├── dzn/                    # DZN distributed AI network
│   ├── dzn_scheduler.py    # Task splitting / node scoring / scheduling
│   ├── inference_node.py   # Volunteer node inference client (hardware autodetect)
│   ├── model_consensus.py  # Multi-model consensus (≥3 nodes, Byzantine-tolerant)
│   ├── ai_output_lock.py   # AI output format lock (human multi-sig credential)
│   ├── circuit_breaker_drill.py  # Three-level circuit breaker
│   ├── policy_simulator.py # Policy simulation engine
│   ├── dzn_sharding.py     # Shard routing
│   └── incentive_tuning.py # Contribution metering
├── tests/                  # Test suite
├── model-cards/            # Model cards
├── data-cards/             # Data cards
└── README.md / README.en.md
```

## Design guarantees

1. **Distributed inference** — policy simulation runs across global volunteer nodes.
2. **Multi-model consensus** — a result requires ≥3 independent nodes; semantic
   divergence is flagged, not hidden.
3. **Three-level circuit breaker** — error-rate thresholds 15% / 30% / 50% trip the
   output lock; AI output is intercepted the moment the network degrades.
4. **Human multi-sig credential** — no AI output becomes a decision without a human signature.

## Status

- ✅ Phase 2 complete — DZN Alpha shipped
- ✅ Phase 3 — release candidate `v1.0.0-rc1` frozen
- Measured: 100 concurrent tasks without crash; 5-node consensus in 2.52s; node
  memory baseline 16.8MB (Apple M4 / 32GB)

> **"AI advises, never decides."**
