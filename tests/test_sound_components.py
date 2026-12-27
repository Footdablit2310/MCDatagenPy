from pathlib import Path

import pytest

from mc_datagen_py import (
    DatagenProject,
    SoundDefinitions,
    SoundEntry,
    SoundEvent,
    VanillaDatagen,
)


def test_sound_definitions_write_typed_events(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    definitions = SoundDefinitions({
        "machine.start": SoundEvent(
            sounds=(
                SoundEntry.file("example:machine/start", volume=0.8, pitch=1.1),
                SoundEntry.event("machine.loop", weight=2),
            ),
            subtitle="subtitles.example.machine_start",
        ),
        "machine.loop": SoundEvent(
            sounds=(SoundEntry.file("example:machine/loop", stream=True),),
            replace=True,
        ),
    })
    resource = VanillaDatagen(project).client.sound_definitions(definitions)
    assert resource.path == Path("assets/example/sounds.json")
    assert resource.data["machine.start"]["sounds"][0] == {
        "name": "example:machine/start", "volume": 0.8, "pitch": 1.1
    }
    assert resource.data["machine.start"]["sounds"][1] == {
        "name": "machine.loop", "type": "event", "weight": 2
    }
    assert resource.data["machine.start"]["subtitle"] == "subtitles.example.machine_start"


def test_sound_provider_keeps_raw_mapping_compatibility(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).client.sound_definitions({
        "example:test": {"sounds": ["example:test/sound"]}
    })
    assert resource.data == {"test": {"sounds": ["example:test/sound"]}}


def test_sound_entry_uses_string_shorthand_when_possible():
    assert SoundEntry.file("example:test").to_json() == "example:test"
    assert SoundEntry.event("example:other").to_json() == {
        "name": "example:other", "type": "event"
    }


def test_sound_components_validate_fields():
    with pytest.raises(ValueError, match="non-empty"):
        SoundEntry("")
    with pytest.raises(ValueError, match="type"):
        SoundEntry("example:test", type="unknown")
    with pytest.raises(ValueError, match="weight"):
        SoundEntry("example:test", weight=0)
    with pytest.raises(ValueError, match="positive number"):
        SoundEntry("example:test", pitch=0)
    assert SoundEvent(()).to_json() == {}
    with pytest.raises(TypeError, match="boolean"):
        SoundEvent(("example:test",), replace=1)
    assert SoundDefinitions({}).to_json() == {}


def test_sound_integer_fields_follow_minecraft_limits():
    with pytest.raises(ValueError, match="weight"):
        SoundEntry("example:test", weight=2_147_483_648)
    with pytest.raises(ValueError, match="attenuation_distance"):
        SoundEntry("example:test", attenuation_distance=0)
    with pytest.raises(ValueError, match="attenuation_distance"):
        SoundEntry("example:test", attenuation_distance=2_147_483_648)


def test_sound_event_keys_must_match_output_namespace(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    with pytest.raises(ValueError, match="must belong to namespace"):
        VanillaDatagen(project).client.sound_definitions(
            {"other:machine.start": {"sounds": ["example:machine/start"]}}
        )


def test_typed_sound_definitions_reject_namespace_in_event_key():
    with pytest.raises(ValueError, match="unqualified names"):
        SoundDefinitions({"example:machine.start": SoundEvent(("example:machine/start",))})


def test_sound_event_may_omit_optional_sounds_array():
    project = DatagenProject(tmp_path := Path("."))
    event = SoundEvent(subtitle="subtitles.example.silent")
    assert event.to_json() == {"subtitle": "subtitles.example.silent"}
