from mc_datagen_py import NumberProvider, VanillaProvider, WritableResource


def test_public_type_aliases_and_base_protocol_are_runtime_exports():
    assert NumberProvider is not None
    assert VanillaProvider is not None
    assert WritableResource is not None
