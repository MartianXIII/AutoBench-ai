from runner.benchmark_runner import calculate_config_hash, collect_host_metadata


def test_config_hash_is_stable():
    config = {
        "benchmark": {"id": "test"},
        "execution": {"threads": 2},
    }

    first_hash = calculate_config_hash(config)
    second_hash = calculate_config_hash(config)

    assert first_hash == second_hash


def test_host_metadata_contains_required_fields():
    metadata = collect_host_metadata()

    assert "system" in metadata
    assert "machine" in metadata
    assert "python_version" in metadata