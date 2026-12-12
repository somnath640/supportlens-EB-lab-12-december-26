# Chaos Report

{
  "reranker_timeout": {
    "pass": true,
    "trace": {
      "trace_id": "01d2a065",
      "pipeline_version": "v2",
      "stages_ms": {
        "retrieve": 6.78,
        "generate": 5.55
      },
      "sources": [
        "T-1005",
        "T-1014",
        "T-1027",
        "T-1047",
        "T-1054",
        "T-1023"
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
      "total_ms": 12.33,
      "active_tier": "L1"
    }
  },
  "both_models_timeout": {
    "pass": true,
    "trace": {
      "trace_id": "3740d1cd",
      "pipeline_version": "v2",
      "stages_ms": {
        "retrieve": 6.45,
        "generate": 5.28
      },
      "sources": [
        "T-1005",
        "T-1014",
        "T-1027",
        "T-1047",
        "T-1054",
        "T-1023"
      ],
      "confidence": 0.81,
      "router": {
        "model": "C",
        "reason": "chaos_fallback"
      },
      "flags": [
        "degraded:no_rerank",
        "fallback:extractive"
      ],
      "fallback_events": [],
      "total_ms": 11.73,
      "active_tier": "L1"
    }
  },
  "fallback_success": 100
}
