# Chaos Report

{
  "dense_retriever_timeout": {
    "pass": true,
    "trace": {
      "trace_id": "3ba5a543",
      "pipeline_version": "v2",
      "stages_ms": {
        "retrieve": 1.91,
        "generate": 1.56
      },
      "sources": [
        "NR500-FW31-M#4.3",
        "T-1002",
        "T-1006",
        "T-1009",
        "T-1010",
        "T-1013"
      ],
      "confidence": 0.81,
      "router": {
        "model": "B",
        "reason": "needs_synthesis"
      },
      "flags": [
        "degraded:bm25_only"
      ],
      "fallback_events": [],
      "total_ms": 3.47,
      "active_tier": "L1"
    }
  },
  "reranker_timeout": {
    "pass": true,
    "trace": {
      "trace_id": "fc2ce267",
      "pipeline_version": "v2",
      "stages_ms": {
        "retrieve": 3.64,
        "generate": 2.98
      },
      "sources": [
        "T-1002",
        "T-1006",
        "T-1009",
        "T-1026",
        "T-1052",
        "T-1027"
      ],
      "confidence": 0.81,
      "router": {
        "model": "B",
        "reason": "needs_synthesis"
      },
      "flags": [
        "degraded:no_rerank"
      ],
      "fallback_events": [],
      "total_ms": 6.61,
      "active_tier": "L1"
    }
  },
  "primary_model_timeout": {
    "pass": true,
    "trace": {
      "trace_id": "eeaccd08",
      "pipeline_version": "v2",
      "stages_ms": {
        "retrieve": 2.73,
        "generate": 2.23
      },
      "sources": [
        "NR500-FW31-M#4.3",
        "NR500-FW24-M#4.2",
        "T-1002",
        "T-1006",
        "T-1009",
        "T-1026"
      ],
      "confidence": 0.81,
      "router": {
        "model": "B",
        "reason": "chaos_fallback"
      },
      "flags": [
        "fallback:model_swap"
      ],
      "fallback_events": [],
      "total_ms": 4.96,
      "active_tier": "L1"
    }
  },
  "both_models_timeout": {
    "pass": true,
    "trace": {
      "trace_id": "b3786d8c",
      "pipeline_version": "v2",
      "stages_ms": {
        "retrieve": 2.69,
        "generate": 2.2
      },
      "sources": [
        "NR500-FW31-M#4.3",
        "NR500-FW24-M#4.2",
        "T-1002",
        "T-1006",
        "T-1009",
        "T-1026"
      ],
      "confidence": 0.81,
      "router": {
        "model": "C",
        "reason": "chaos_fallback"
      },
      "flags": [
        "fallback:extractive"
      ],
      "fallback_events": [],
      "total_ms": 4.9,
      "active_tier": "L1"
    }
  },
  "fallback_success": 100
}
