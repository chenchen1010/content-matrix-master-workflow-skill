#!/usr/bin/env python3
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

DEFAULT_STATE_DIR = Path.home() / ".content-matrix" / "report-sessions"
DEFAULT_MAX_APIFY_CALLS = 5
DEFAULT_MAX_DELIVERIES = 1


class SessionLimitError(RuntimeError):
    pass


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def resolve_state_dir(state_dir: Optional[Path] = None) -> Path:
    return Path(state_dir) if state_dir else DEFAULT_STATE_DIR


def state_path(session_key: str, state_dir: Optional[Path] = None) -> Path:
    digest = hashlib.sha1(session_key.encode("utf-8")).hexdigest()[:20]
    return resolve_state_dir(state_dir) / f"{digest}.json"


def load_state(session_key: str, state_dir: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    path = state_path(session_key, state_dir)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(session_key: str, state: Dict[str, Any], state_dir: Optional[Path] = None) -> Dict[str, Any]:
    path = state_path(session_key, state_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return state


def _new_state(session_key: str, max_apify_calls: int, max_deliveries: int) -> Dict[str, Any]:
    now = utc_now_iso()
    return {
        "session_key": session_key,
        "created_at": now,
        "updated_at": now,
        "max_apify_calls": int(max_apify_calls),
        "max_deliveries": int(max_deliveries),
        "apify_calls": 0,
        "deliveries": 0,
        "apify_events": [],
        "delivery_events": [],
    }


def ensure_session(
    session_key: str,
    state_dir: Optional[Path] = None,
    max_apify_calls: int = DEFAULT_MAX_APIFY_CALLS,
    max_deliveries: int = DEFAULT_MAX_DELIVERIES,
) -> Dict[str, Any]:
    state = load_state(session_key, state_dir)
    if state is None:
        state = _new_state(session_key, max_apify_calls=max_apify_calls, max_deliveries=max_deliveries)
        return save_state(session_key, state, state_dir)
    return state


def assert_apify_call_allowed(state: Dict[str, Any]) -> None:
    if int(state.get("apify_calls", 0)) >= int(state.get("max_apify_calls", DEFAULT_MAX_APIFY_CALLS)):
        raise SessionLimitError(
            f"Apify call limit exceeded: {state.get('apify_calls')} used / {state.get('max_apify_calls')} allowed"
        )


def assert_delivery_allowed(state: Dict[str, Any]) -> None:
    if int(state.get("deliveries", 0)) >= int(state.get("max_deliveries", DEFAULT_MAX_DELIVERIES)):
        raise SessionLimitError(
            f"Delivery limit exceeded: {state.get('deliveries')} used / {state.get('max_deliveries')} allowed"
        )


def record_apify_call(
    session_key: str,
    state_dir: Optional[Path] = None,
    metadata: Optional[Dict[str, Any]] = None,
    max_apify_calls: int = DEFAULT_MAX_APIFY_CALLS,
    max_deliveries: int = DEFAULT_MAX_DELIVERIES,
) -> Dict[str, Any]:
    state = ensure_session(
        session_key,
        state_dir=state_dir,
        max_apify_calls=max_apify_calls,
        max_deliveries=max_deliveries,
    )
    assert_apify_call_allowed(state)
    state["apify_calls"] = int(state.get("apify_calls", 0)) + 1
    state.setdefault("apify_events", []).append({
        "at": utc_now_iso(),
        "metadata": metadata or {},
    })
    state["updated_at"] = utc_now_iso()
    return save_state(session_key, state, state_dir)


def record_delivery(
    session_key: str,
    state_dir: Optional[Path] = None,
    doc_url: str = "",
    metadata: Optional[Dict[str, Any]] = None,
    max_apify_calls: int = DEFAULT_MAX_APIFY_CALLS,
    max_deliveries: int = DEFAULT_MAX_DELIVERIES,
) -> Dict[str, Any]:
    state = ensure_session(
        session_key,
        state_dir=state_dir,
        max_apify_calls=max_apify_calls,
        max_deliveries=max_deliveries,
    )
    assert_delivery_allowed(state)
    state["deliveries"] = int(state.get("deliveries", 0)) + 1
    state.setdefault("delivery_events", []).append({
        "at": utc_now_iso(),
        "doc_url": doc_url,
        "metadata": metadata or {},
    })
    state["updated_at"] = utc_now_iso()
    return save_state(session_key, state, state_dir)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Guard Xiaohongshu report sessions: max 5 Apify calls, max 1 delivery")
    subparsers = parser.add_subparsers(dest="command", required=True)

    def add_common(p: argparse.ArgumentParser):
        p.add_argument("--session-key", required=True)
        p.add_argument("--state-dir", default="")
        p.add_argument("--max-apify-calls", type=int, default=DEFAULT_MAX_APIFY_CALLS)
        p.add_argument("--max-deliveries", type=int, default=DEFAULT_MAX_DELIVERIES)

    p_init = subparsers.add_parser("init")
    add_common(p_init)

    p_status = subparsers.add_parser("status")
    add_common(p_status)

    p_apify = subparsers.add_parser("apify")
    add_common(p_apify)
    p_apify.add_argument("--metadata", default="{}")

    p_deliver = subparsers.add_parser("deliver")
    add_common(p_deliver)
    p_deliver.add_argument("--doc-url", default="")
    p_deliver.add_argument("--metadata", default="{}")

    return parser


def parse_metadata(raw: str) -> Dict[str, Any]:
    raw = (raw or "{}").strip() or "{}"
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("metadata must be a JSON object")
    return value


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    state_dir = Path(args.state_dir) if getattr(args, "state_dir", "") else None

    if args.command == "init":
        state = ensure_session(args.session_key, state_dir=state_dir, max_apify_calls=args.max_apify_calls, max_deliveries=args.max_deliveries)
    elif args.command == "status":
        state = ensure_session(args.session_key, state_dir=state_dir, max_apify_calls=args.max_apify_calls, max_deliveries=args.max_deliveries)
    elif args.command == "apify":
        state = record_apify_call(
            args.session_key,
            state_dir=state_dir,
            metadata=parse_metadata(args.metadata),
            max_apify_calls=args.max_apify_calls,
            max_deliveries=args.max_deliveries,
        )
    elif args.command == "deliver":
        state = record_delivery(
            args.session_key,
            state_dir=state_dir,
            doc_url=args.doc_url,
            metadata=parse_metadata(args.metadata),
            max_apify_calls=args.max_apify_calls,
            max_deliveries=args.max_deliveries,
        )
    else:
        raise SystemExit(2)

    print(json.dumps({"ok": True, "state": state}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
