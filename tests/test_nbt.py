import pytest
nbtlib = pytest.importorskip("nbtlib")
from mc_datagen_py import DatagenProject, DevelopmentProvider, VanillaDatagen, convert_nbt_to_snbt, convert_snbt_to_nbt, nbt_bytes, parse_snbt, read_nbt, serialize_snbt, write_nbt

SNBT = '{DataVersion: 3955, name: "test", values: [I; 1, 2, 3], nested: {enabled: 1b}}'

def test_snbt_parse_and_serialize_round_trip():
    tag = parse_snbt(SNBT)
    assert parse_snbt(serialize_snbt(tag)) == tag

def test_snbt_requires_compound_root():
    with pytest.raises(ValueError, match="compound root"):
        parse_snbt("42")

@pytest.mark.parametrize("gzipped", [True, False])
@pytest.mark.parametrize("byteorder", ["big", "little"])
def test_nbt_bytes_round_trip(gzipped, byteorder):
    from io import BytesIO
    import gzip
    payload = nbt_bytes(SNBT, root_name="structure", gzipped=gzipped, byteorder=byteorder)
    stream = BytesIO(gzip.decompress(payload) if gzipped else payload)
    parsed = nbtlib.File.parse(stream, byteorder=byteorder)
    assert parsed.root_name == "structure"
    assert parsed.root == parse_snbt(SNBT)

def test_file_conversions(tmp_path):
    source, binary, restored = tmp_path / "source.snbt", tmp_path / "structure.nbt", tmp_path / "restored.snbt"
    source.write_text(SNBT, encoding="utf-8")
    assert convert_snbt_to_nbt(source, binary) == binary
    assert read_nbt(binary).root["DataVersion"] == 3955
    assert convert_nbt_to_snbt(binary, restored) == restored
    assert parse_snbt(restored.read_text(encoding="utf-8")) == parse_snbt(SNBT)
    assert write_nbt(tmp_path / "direct.nbt", SNBT).is_file()

def test_development_provider_exposes_conversions(tmp_path):
    assert DevelopmentProvider.write_snbt(tmp_path / "source.snbt", SNBT).is_file()
    assert DevelopmentProvider.convert_snbt_to_nbt(tmp_path / "source.snbt", tmp_path / "converted.nbt").is_file()
    assert DevelopmentProvider.convert_nbt_to_snbt(tmp_path / "converted.nbt", tmp_path / "restored.snbt").is_file()

def test_structure_provider_accepts_snbt(tmp_path):
    project = DatagenProject(tmp_path, namespace="example")
    resource = VanillaDatagen(project).server.structure_snbt("example:test", SNBT)
    assert resource.path.as_posix() == "data/example/structure/test.nbt"
    project.generate()
    assert read_nbt(tmp_path / resource.path).root["name"] == "test"
