import json

from mc_datagen_py.validation import validate_pack


def _resourcepack(root):
    root.mkdir(parents=True, exist_ok=True)
    (root / "pack.mcmeta").write_text(
        json.dumps({"pack": {"pack_format": 34, "description": "test"}}),
        encoding="utf-8",
    )
    (root / "assets/example/blockstates").mkdir(parents=True)
    (root / "assets/example/models/block").mkdir(parents=True)
    (root / "assets/example/textures/block").mkdir(parents=True)
    return root


def test_resourcepack_warns_about_missing_in_pack_model(tmp_path):
    root = _resourcepack(tmp_path / "pack")
    (root / "assets/example/blockstates/test.json").write_text(
        json.dumps({"variants": {"": {"model": "example:block/missing"}}}),
        encoding="utf-8",
    )
    result = validate_pack(root, pack_type="resourcepack")
    assert any("Referenced model" in issue.message for issue in result.warnings)


def test_resourcepack_checks_model_parent_and_texture_references(tmp_path):
    root = _resourcepack(tmp_path / "pack")
    (root / "assets/example/models/block/test.json").write_text(
        json.dumps({
            "parent": "example:block/missing_parent",
            "textures": {"all": "example:block/missing_texture", "particle": "#all"},
        }),
        encoding="utf-8",
    )
    result = validate_pack(root, pack_type="resourcepack")
    messages = [issue.message for issue in result.warnings]
    assert any("model is not present" in message for message in messages)
    assert any("texture is not present" in message for message in messages)


def test_resourcepack_accepts_existing_local_model_and_texture(tmp_path):
    root = _resourcepack(tmp_path / "pack")
    (root / "assets/example/models/block/test.json").write_text(
        json.dumps({
            "parent": "example:block/base",
            "textures": {"all": "example:block/stone"},
        }),
        encoding="utf-8",
    )
    (root / "assets/example/models/block/base.json").write_text("{}")
    (root / "assets/example/textures/block/stone.png").write_bytes(b"png")
    result = validate_pack(root, pack_type="resourcepack")
    assert not result.warnings


def test_datapack_tag_identifiers_and_optional_entries(tmp_path):
    root = tmp_path / "pack"
    root.mkdir(parents=True, exist_ok=True)
    (root / "pack.mcmeta").write_text(
        json.dumps({"pack": {"pack_format": 48, "description": "test"}}),
        encoding="utf-8",
    )
    tag = root / "data/example/tags/item/test.json"
    tag.parent.mkdir(parents=True)
    tag.write_text(json.dumps({
        "values": ["minecraft:diamond", "#example:other", {"id": "minecraft:stick", "required": False}]
    }), encoding="utf-8")
    result = validate_pack(root, pack_type="datapack")
    assert not result.errors



def test_resourcepack_checks_sound_file_references(tmp_path):
    root = _resourcepack(tmp_path / "pack")
    (root / "assets/example/sounds.json").write_text(json.dumps({
        "test.sound": {
            "subtitle": "subtitles.test.sound",
            "sounds": ["test/missing", {"name": "test/also_missing", "type": "file"}],
        }
    }), encoding="utf-8")
    result = validate_pack(root, pack_type="resourcepack")
    messages = [issue.message for issue in result.warnings]
    assert any("sound file is not present" in message for message in messages)


def test_resourcepack_accepts_existing_sound_and_external_namespace(tmp_path):
    root = _resourcepack(tmp_path / "pack")
    (root / "assets/example/sounds/test").mkdir(parents=True)
    (root / "assets/example/sounds/test/ok.ogg").write_bytes(b"ogg")
    (root / "assets/example/sounds.json").write_text(json.dumps({
        "test.sound": {
            "sounds": ["test/ok", "othermod:ambient/forest"],
        }
    }), encoding="utf-8")
    result = validate_pack(root, pack_type="resourcepack")
    assert not result.warnings


def test_resourcepack_rejects_malformed_sound_definitions(tmp_path):
    root = _resourcepack(tmp_path / "pack")
    (root / "assets/example/sounds.json").write_text(json.dumps({
        "broken.sound": {"sounds": ["valid", {"type": "file"}]},
    }), encoding="utf-8")
    result = validate_pack(root, pack_type="resourcepack")
    assert any("Sound entry objects require a string 'name'" in issue.message
               for issue in result.errors)


def test_resourcepack_accepts_sound_event_without_sounds_array(tmp_path):
    root = _resourcepack(tmp_path / "pack")
    (root / "assets/example/sounds.json").write_text(json.dumps({
        "silent.event": {"subtitle": "subtitles.example.silent"}
    }), encoding="utf-8")
    result = validate_pack(root, pack_type="resourcepack")
    assert not result.errors


def test_resourcepack_rejects_invalid_sound_entry_properties(tmp_path):
    root = _resourcepack(tmp_path / "pack")
    (root / "assets/example/sounds.json").write_text(json.dumps({
        "bad.sound": {
            "replace": "yes",
            "sounds": [
                {"name": "bad/volume", "volume": 0},
                {"name": "bad/weight", "weight": 0},
                {"name": "bad/attenuation", "attenuation_distance": 0},
                {"name": "bad/stream", "stream": "yes"},
            ],
        }
    }), encoding="utf-8")
    result = validate_pack(root, pack_type="resourcepack")
    assert len(result.errors) >= 5


def test_validator_rejects_nonstandard_json_constants(tmp_path):
    root = _resourcepack(tmp_path / "pack")
    (root / "assets/example/test.json").write_text('{"value": NaN}', encoding="utf-8")
    result = validate_pack(root, pack_type="resourcepack")
    assert any("Non-standard JSON constant" in issue.message for issue in result.errors)
