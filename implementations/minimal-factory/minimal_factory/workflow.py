"""Load workflow policy and prompts; persist their contents with each version."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import tomllib


DEFAULT_WORKFLOW = Path(__file__).parent / "workflows" / "regression" / "config.toml"


@dataclass(frozen=True)
class Workflow:
    definition: dict

    @classmethod
    def load(cls, path: Path = DEFAULT_WORKFLOW) -> "Workflow":
        path = Path(path)
        data = tomllib.loads(path.read_text())
        for state in data["states"].values():
            if "prompt" in state:
                prompt = (path.parent / state.pop("prompt")).resolve()
                if not prompt.is_relative_to(path.parent.resolve()):
                    raise ValueError("A prompt must be inside its workflow directory")
                state["instructions"] = prompt.read_text()
        workflow = cls(data)
        workflow.validate()
        return workflow

    @property
    def fingerprint(self) -> str:
        return sha256(self.serialize().encode()).hexdigest()

    def serialize(self) -> str:
        return json.dumps(self.definition, sort_keys=True)

    def validate(self) -> None:
        data = self.definition
        for key in ("name", "version", "initial"):
            if not isinstance(data.get(key), str) or not data[key]:
                raise ValueError(f"Workflow {key} must be a nonempty string")
        if type(data.get("max_failures")) is not int or data["max_failures"] < 1:
            raise ValueError("max_failures must be a positive integer")
        states = data.get("states", {})
        if data["initial"] not in states or states[data["initial"]]["kind"] != "work":
            raise ValueError("The initial state must be a work state")
        if states.get("stopped", {}).get("kind") != "terminal":
            raise ValueError("A terminal stopped state is required")
        for name, state in states.items():
            kind = state.get("kind")
            if kind not in ("work", "wait", "terminal"):
                raise ValueError(f"Unknown state kind in {name}")
            if kind == "work":
                if not state.get("instructions", "").strip():
                    raise ValueError(f"Missing instructions for {name}")
                targets = state.get("transitions", [])
                if not isinstance(targets, list) or not targets:
                    raise ValueError(f"Missing transitions for {name}")
                if "action" in state and not isinstance(state["action"], str):
                    raise ValueError(f"Invalid action in {name}")
            elif kind == "wait":
                if not state.get("source") or not state.get("event"):
                    raise ValueError(f"Missing subscription filter for {name}")
                targets = [state.get("next")]
            else:
                targets = []
            if any(target not in states for target in targets):
                raise ValueError(f"Unknown transition target in {name}")
        # An event may advance several waiting states in one transaction. Prevent
        # a config from consuming the same event forever in a wait-only cycle.
        for start in states:
            seen = set()
            current = start
            while states[current]["kind"] == "wait":
                if current in seen:
                    raise ValueError("Wait-only cycles are not supported")
                seen.add(current)
                current = states[current]["next"]
