import pytest
from pydantic import ValidationError

from cortex_model_manager import (
    ModelHostConfig,
    ModelSpec,
    RosterError,
    TierArgs,
    build_roster,
    llama_server_argv,
    tier_spec,
)
from cortex_model_manager.config import DEFAULT_CONTAINER_STOP_PERIOD_S
from cortex_model_manager.supervisor import DEFAULT_STOP_GRACE_S

_BIN = "/app/llama-server"
_BIND_ALL = "0.0.0.0"  # noqa: S104 - asserted as the flag value, not bound by this process
_CORTEX_GGUF = "unsloth/gemma-4-12B-it-qat-GGUF/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf"
_DRAFTER_GGUF = "unsloth/gemma-4-31B-it-qat-GGUF/mtp-gemma-4-31B-it-Q8_0.gguf"
_DRAFT_FLAG = "--model-draft"
_CORTEX_DRAFT = "CORTEX_MODEL_FILE_CORTEX_DRAFT"
_DEEP_CACHE = ("--cache-type-k", "q8_0", "--cache-type-v", "q8_0")
_DEEP_DRAFT_CACHE = ("--cache-type-k-draft", "q8_0", "--cache-type-v-draft", "q8_0")
_STOCK_BUDGET = ("--reasoning-budget", "512")


@pytest.fixture(autouse=True)
def _cortex_without_its_drafter(monkeypatch: pytest.MonkeyPatch) -> None:  # pyright: ignore[reportUnusedFunction]
    """The cortex tails these tests read end before the drafter test_tier_drafters.py covers."""
    monkeypatch.setenv(_CORTEX_DRAFT, "")


def _tier(**overrides: object) -> TierArgs:
    fields: dict[str, object] = {
        "model": "cortex",
        "model_path": "/models/c.gguf",
        "port": 8080,
        "ngl": 99,
        "ctx_size": 4096,
        "parallel": 1,
    }
    return TierArgs(**(fields | overrides))  # pyright: ignore[reportArgumentType]


def test_the_argv_is_the_compose_command_it_replaces() -> None:
    assert llama_server_argv(_BIN, _tier(model_path=f"/models/{_CORTEX_GGUF}", ctx_size=16384)) == (
        _BIN,
        "--model",
        f"/models/{_CORTEX_GGUF}",
        "--host",
        _BIND_ALL,
        "--port",
        "8080",
        "-ngl",
        "99",
        "--ctx-size",
        "16384",
        "--parallel",
        "1",
        "--jinja",
    )


def test_a_tiers_tail_goes_in_extra_rather_than_a_flag_per_setting() -> None:
    argv = llama_server_argv(_BIN, _tier(extra=("--chat-template-kwargs", '{"a": false}')))
    assert argv[-3:] == ("--jinja", "--chat-template-kwargs", '{"a": false}')


def test_a_spec_has_its_port_and_the_loopback_url_its_own_probe_uses() -> None:
    spec = tier_spec(_BIN, _tier(port=8083))
    assert (spec.model, spec.port) == ("cortex", 8083)
    assert spec.health_url == "http://127.0.0.1:8083/health"


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("model", "", "non-empty logical id"),
        ("port", 0, "must be in 1..65535"),
        ("port", 70000, "must be in 1..65535"),
        ("argv", (), "must name a binary"),
    ],
)
def test_a_spec_refuses_what_could_not_be_run(field: str, value: object, message: str) -> None:
    fields: dict[str, object] = {"model": "cortex", "port": 8080, "argv": (_BIN,)}
    with pytest.raises(RosterError, match=message):
        ModelSpec(**(fields | {field: value}))  # pyright: ignore[reportArgumentType]


def test_two_tiers_sharing_a_port_are_refused_at_boot() -> None:
    with pytest.raises(RosterError, match="share port 8080"):
        build_roster(
            [tier_spec(_BIN, _tier(model="cortex")), tier_spec(_BIN, _tier(model="brain"))]
        )


def test_two_tiers_sharing_an_id_are_refused_at_boot() -> None:
    with pytest.raises(RosterError, match="duplicate logical model id in the roster: 'cortex'"):
        build_roster([tier_spec(_BIN, _tier(port=8080)), tier_spec(_BIN, _tier(port=8081))])


def test_the_stock_deployment_hosts_the_cortex_and_nothing_it_has_no_artifact_for(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name in ("CORTEX_MODEL_FILE_BRAIN", "CORTEX_MODEL_FILE_SUBAGENT_GPU"):
        monkeypatch.delenv(name, raising=False)
    roster = ModelHostConfig().roster()
    assert list(roster) == ["cortex"]
    assert roster["cortex"].argv == llama_server_argv(
        _BIN,
        _tier(
            model_path=f"/models/{_CORTEX_GGUF}",
            ctx_size=16384,
            extra=("--cache-ram", "8192", *_STOCK_BUDGET),
        ),
    )


def test_naming_every_tiers_artifact_hosts_all_three_on_the_documented_ports(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_BRAIN", "deep/brain.gguf")
    monkeypatch.setenv("CORTEX_MODEL_FILE_SUBAGENT_GPU", "small/sub.gguf")
    monkeypatch.setenv("CORTEX_MODEL_BRAIN", "deep")
    monkeypatch.setenv("CORTEX_CTX_SIZE_BRAIN", "32768")
    monkeypatch.setenv("CORTEX_SUBAGENTS_GPU_PARALLEL", "3")
    roster = ModelHostConfig().roster()
    assert {model: spec.port for model, spec in roster.items()} == {
        "cortex": 8080,
        "deep": 8081,
        "subagent-gpu": 8083,
        "subagent-gpu-2": 8084,
    }
    assert roster["deep"].argv[:3] == (_BIN, "--model", "/models/deep/brain.gguf")
    assert "32768" in roster["deep"].argv
    assert roster["subagent-gpu"].argv[-8:] == (
        "3",
        "--jinja",
        "--chat-template-kwargs",
        '{"enable_thinking": false}',
        "--reasoning-budget",
        "0",
        "--cache-ram",
        "0",
    )
    assert "-ngl" in roster["subagent-gpu"].argv
    assert roster["subagent-gpu"].argv[roster["subagent-gpu"].argv.index("-ngl") + 1] == "99"


def _subagent_servers(monkeypatch: pytest.MonkeyPatch, **settings: str) -> dict[str, ModelSpec]:
    monkeypatch.setenv("CORTEX_MODEL_FILE_SUBAGENT_GPU", "small/sub.gguf")
    for name in ("CORTEX_SUBAGENTS_GPU_SERVERS", "CORTEX_SUBAGENTS_GPU_PARALLEL"):
        monkeypatch.delenv(name, raising=False)
    for name, value in settings.items():
        monkeypatch.setenv(name, value)
    roster = ModelHostConfig().roster()
    return {model: spec for model, spec in roster.items() if model.startswith("subagent-gpu")}


def _flag(spec: ModelSpec, flag: str) -> str:
    return spec.argv[spec.argv.index(flag) + 1]


def test_the_subagent_tier_starts_two_servers_of_one_slot_by_default(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    servers = _subagent_servers(monkeypatch)
    assert {model: spec.port for model, spec in servers.items()} == {
        "subagent-gpu": 8083,
        "subagent-gpu-2": 8084,
    }
    assert {_flag(spec, "--parallel") for spec in servers.values()} == {"1"}


def test_a_server_count_starts_that_many_servers_of_the_one_file_on_the_next_ports(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    servers = _subagent_servers(monkeypatch, CORTEX_SUBAGENTS_GPU_SERVERS="3")
    assert {model: spec.port for model, spec in servers.items()} == {
        "subagent-gpu": 8083,
        "subagent-gpu-2": 8084,
        "subagent-gpu-3": 8085,
    }
    first, *others = servers.values()
    for other in others:
        assert _without_port(other.argv) == _without_port(first.argv)


def _without_port(argv: tuple[str, ...]) -> tuple[str, ...]:
    at = argv.index("--port")
    return (*argv[:at], *argv[at + 2 :])


def test_the_slot_shape_starts_one_server_holding_every_slot(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    servers = _subagent_servers(
        monkeypatch, CORTEX_SUBAGENTS_GPU_SERVERS="1", CORTEX_SUBAGENTS_GPU_PARALLEL="2"
    )
    assert list(servers) == ["subagent-gpu"]
    assert _flag(servers["subagent-gpu"], "--parallel") == "2"


def test_the_container_stop_period_is_a_grace_for_each_default_child_and_the_daemons_exit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_BRAIN", "deep/brain.gguf")
    servers = _subagent_servers(monkeypatch)
    children = len(ModelHostConfig().roster())
    assert children == len(servers) + 2
    assert children * DEFAULT_STOP_GRACE_S + 15 == DEFAULT_CONTAINER_STOP_PERIOD_S


def test_a_server_count_that_reaches_another_tiers_port_is_refused_at_boot(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODELHOST_SUBAGENT_GPU_PORT", "8079")
    with pytest.raises(RosterError, match="share port 8080"):
        _subagent_servers(monkeypatch, CORTEX_SUBAGENTS_GPU_SERVERS="2")


@pytest.mark.parametrize("name", ["CORTEX_SUBAGENTS_GPU_SERVERS", "CORTEX_SUBAGENTS_GPU_PARALLEL"])
def test_a_subagent_tier_of_no_server_or_no_slot_is_refused(
    monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    monkeypatch.setenv(name, "0")
    with pytest.raises(ValidationError, match="greater than 0"):
        ModelHostConfig()


def test_the_deep_tier_starts_at_the_context_the_shared_history_window_was_sized_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_BRAIN", "deep/brain.gguf")
    for name in ("CORTEX_CTX_SIZE", "CORTEX_CTX_SIZE_BRAIN", "CORTEX_MODEL_BRAIN"):
        monkeypatch.delenv(name, raising=False)
    roster = ModelHostConfig().roster()
    contexts = [
        roster[model].argv[roster[model].argv.index("--ctx-size") + 1]
        for model in ("cortex", "brain")
    ]
    assert contexts == ["16384", "16384"]


def test_the_models_root_is_joined_without_doubling_a_separator(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODELHOST_MODELS_ROOT", "/mnt/models/")
    monkeypatch.setenv("CORTEX_MODEL_FILE_CORTEX", "a/b.gguf")
    assert "/mnt/models/a/b.gguf" in ModelHostConfig().roster()["cortex"].argv


def test_naming_a_projector_gives_the_cortex_tier_eyes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_CORTEX_MMPROJ", "google/gemma-4-12B/mmproj.gguf")
    argv = ModelHostConfig().roster()["cortex"].argv
    assert argv[-8:-6] == ("--mmproj", "/models/google/gemma-4-12B/mmproj.gguf")


def test_a_deployment_that_names_no_projector_stays_text_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("CORTEX_MODEL_FILE_CORTEX_MMPROJ", raising=False)
    assert "--mmproj" not in ModelHostConfig().roster()["cortex"].argv


def test_the_projector_is_resolved_under_the_read_only_models_mount(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODELHOST_MODELS_ROOT", "/srv/models")
    monkeypatch.setenv("CORTEX_MODEL_FILE_CORTEX_MMPROJ", "mmproj.gguf")
    argv = ModelHostConfig().roster()["cortex"].argv
    assert "/srv/models/mmproj.gguf" in argv


def test_a_raised_image_budget_raises_the_micro_batch_with_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_CORTEX_MMPROJ", "mmproj.gguf")
    monkeypatch.setenv("CORTEX_IMAGE_MAX_TOKENS", "1024")
    argv = ModelHostConfig().roster()["cortex"].argv
    assert argv[-6:-2] == ("--image-max-tokens", "1024", "--ubatch-size", "1024")


def test_a_budget_under_the_engine_default_leaves_the_micro_batch_alone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_CORTEX_MMPROJ", "mmproj.gguf")
    monkeypatch.setenv("CORTEX_IMAGE_MAX_TOKENS", "128")
    argv = ModelHostConfig().roster()["cortex"].argv
    assert argv[-6:-2] == ("--image-max-tokens", "128", "--ubatch-size", "512")


def test_the_shipped_default_buys_the_measured_resolution_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_CORTEX_MMPROJ", "mmproj.gguf")
    monkeypatch.delenv("CORTEX_IMAGE_MAX_TOKENS", raising=False)
    argv = ModelHostConfig().roster()["cortex"].argv
    assert argv[-6:-2] == ("--image-max-tokens", "1024", "--ubatch-size", "1024")


def test_a_deployment_can_still_hand_the_budget_back_to_the_model(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_CORTEX_MMPROJ", "mmproj.gguf")
    monkeypatch.setenv("CORTEX_IMAGE_MAX_TOKENS", "0")
    argv = ModelHostConfig().roster()["cortex"].argv
    assert "--image-max-tokens" not in argv
    assert "--ubatch-size" not in argv
    assert argv[-4:] == ("--mmproj", "/models/mmproj.gguf", *_STOCK_BUDGET)


def test_an_image_budget_without_a_projector_costs_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("CORTEX_MODEL_FILE_CORTEX_MMPROJ", raising=False)
    monkeypatch.setenv("CORTEX_IMAGE_MAX_TOKENS", "1024")
    argv = ModelHostConfig().roster()["cortex"].argv
    assert "--image-max-tokens" not in argv
    assert "--ubatch-size" not in argv


def test_a_negative_image_budget_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORTEX_IMAGE_MAX_TOKENS", "-1")
    with pytest.raises(ValidationError):
        ModelHostConfig()


def test_a_thinking_budget_reaches_the_cortex_tier_as_the_engines_own_flag(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_REASONING_BUDGET", "128")
    argv = ModelHostConfig().roster()["cortex"].argv
    assert argv[-2:] == ("--reasoning-budget", "128")


def test_an_unbudgeted_tier_names_no_flag_at_all(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORTEX_REASONING_BUDGET", "-1")
    assert "--reasoning-budget" not in ModelHostConfig().roster()["cortex"].argv


def test_the_cortex_bounds_its_trace_by_default_and_the_deep_tier_does_not(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_BRAIN", "deep/brain.gguf")
    for name in ("CORTEX_REASONING_BUDGET", "CORTEX_REASONING_BUDGET_BRAIN"):
        monkeypatch.delenv(name, raising=False)
    roster = ModelHostConfig().roster()
    assert roster["cortex"].argv[-2:] == _STOCK_BUDGET
    assert "--reasoning-budget" not in roster["brain"].argv


def test_a_zero_budget_is_a_setting_rather_than_an_absent_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_REASONING_BUDGET", "0")
    assert ModelHostConfig().roster()["cortex"].argv[-2:] == ("--reasoning-budget", "0")


def test_the_deep_tier_has_its_own_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_BRAIN", "deep/brain.gguf")
    monkeypatch.setenv("CORTEX_REASONING_BUDGET_BRAIN", "1024")
    monkeypatch.delenv("CORTEX_REASONING_BUDGET", raising=False)
    roster = ModelHostConfig().roster()
    assert roster["brain"].argv[-6:] == ("--reasoning-budget", "1024", *_DEEP_CACHE)
    assert roster["cortex"].argv[-2:] == _STOCK_BUDGET


def test_a_budgeted_seeing_cortex_keeps_both_tails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_CORTEX_MMPROJ", "mmproj.gguf")
    monkeypatch.setenv("CORTEX_IMAGE_MAX_TOKENS", "1024")
    monkeypatch.setenv("CORTEX_REASONING_BUDGET", "256")
    argv = ModelHostConfig().roster()["cortex"].argv
    assert argv[-6:] == (
        "--image-max-tokens",
        "1024",
        "--ubatch-size",
        "1024",
        "--reasoning-budget",
        "256",
    )
    assert "--mmproj" in argv


def test_the_subagent_tier_ends_the_thought_rather_than_bounding_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_SUBAGENT_GPU", "small/sub.gguf")
    monkeypatch.setenv("CORTEX_REASONING_BUDGET", "128")
    argv = ModelHostConfig().roster()["subagent-gpu"].argv
    assert argv[-6:-2] == (
        "--chat-template-kwargs",
        '{"enable_thinking": false}',
        "--reasoning-budget",
        "0",
    )
    assert "128" not in argv


def test_every_tier_states_the_prompt_cache_it_was_measured_at(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_MODEL_FILE_SUBAGENT_GPU", "small/sub.gguf")
    monkeypatch.setenv("CORTEX_MODEL_FILE_BRAIN", "deep/brain.gguf")
    roster = ModelHostConfig().roster()
    assert roster["subagent-gpu"].argv[-2:] == ("--cache-ram", "0")
    assert roster["brain"].argv[-6:] == ("--cache-ram", "0", *_DEEP_CACHE)
    assert roster["cortex"].argv[-4:] == ("--cache-ram", "8192", *_STOCK_BUDGET)


def test_a_budget_below_the_engines_own_default_is_refused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CORTEX_REASONING_BUDGET", "-2")
    with pytest.raises(ValidationError):
        ModelHostConfig()


def _draft_env(monkeypatch: pytest.MonkeyPatch, *, drafter: str | None) -> None:
    """A deployment with every tier named, and the deep tier's drafter named or left unset."""
    monkeypatch.setenv("CORTEX_MODEL_FILE_BRAIN", "deep/brain.gguf")
    monkeypatch.setenv("CORTEX_MODEL_FILE_SUBAGENT_GPU", "small/sub.gguf")
    monkeypatch.delenv("CORTEX_REASONING_BUDGET_BRAIN", raising=False)
    if drafter is None:
        monkeypatch.delenv("CORTEX_MODEL_FILE_BRAIN_DRAFT", raising=False)
    else:
        monkeypatch.setenv("CORTEX_MODEL_FILE_BRAIN_DRAFT", drafter)


def test_naming_a_drafter_gives_the_deep_tier_the_measured_pair(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _draft_env(monkeypatch, drafter=_DRAFTER_GGUF)
    roster = ModelHostConfig().roster()
    assert roster["brain"].argv[-16:] == (
        "--cache-ram",
        "0",
        _DRAFT_FLAG,
        f"/models/{_DRAFTER_GGUF}",
        "--spec-type",
        "draft-mtp",
        "--spec-draft-n-max",
        "3",
        *_DEEP_CACHE,
        *_DEEP_DRAFT_CACHE,
    )
    assert _DRAFT_FLAG not in roster["cortex"].argv
    assert _DRAFT_FLAG not in roster["subagent-gpu"].argv


def test_a_deployment_naming_no_drafter_starts_the_deep_tier_without_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _draft_env(monkeypatch, drafter=None)
    argv = ModelHostConfig().roster()["brain"].argv
    assert argv[-6:] == ("--cache-ram", "0", *_DEEP_CACHE)
    assert _DRAFT_FLAG not in argv
    assert "--spec-type" not in argv
    assert not set(_DEEP_DRAFT_CACHE[::2]) & set(argv)


def test_the_drafter_follows_a_budgeted_deep_tier_and_is_resolved_under_the_mount(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _draft_env(monkeypatch, drafter="d.gguf")
    monkeypatch.setenv("CORTEX_MODELHOST_MODELS_ROOT", "/srv/models/")
    monkeypatch.setenv("CORTEX_REASONING_BUDGET_BRAIN", "1024")
    assert ModelHostConfig().roster()["brain"].argv[-16:] == (
        "--reasoning-budget",
        "1024",
        _DRAFT_FLAG,
        "/srv/models/d.gguf",
        "--spec-type",
        "draft-mtp",
        "--spec-draft-n-max",
        "3",
        *_DEEP_CACHE,
        *_DEEP_DRAFT_CACHE,
    )


@pytest.mark.parametrize("drafter", [None, "", _DRAFTER_GGUF])
def test_no_argv_names_a_drafter_without_its_speculative_type(
    monkeypatch: pytest.MonkeyPatch, drafter: str | None
) -> None:
    _draft_env(monkeypatch, drafter=drafter)
    for spec in ModelHostConfig().roster().values():
        argv = spec.argv
        drafts = [index for index, item in enumerate(argv) if item == _DRAFT_FLAG]
        types = [index for index, item in enumerate(argv) if item == "--spec-type"]
        assert types == [index + 2 for index in drafts]
        for index in drafts:
            assert argv[index + 2 : index + 5] == ("--spec-type", "draft-mtp", "--spec-draft-n-max")
