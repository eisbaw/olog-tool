"""Tests for C olog extractor."""

from olog.extract_c import extract_from_c_source, extract_c_to_yaml


SAMPLE_C = '''
typedef struct device_config {
    uint32_t base_addr;
    uint16_t reg_count;
    struct clock_source *clk;
    struct peripheral_bus *bus;
    struct device_config *next;
    struct interrupt_handler handlers[16];
} device_config_t;

struct clock_source {
    uint32_t frequency_hz;
    struct pll_config *pll;
};

struct peripheral_bus {
    uint8_t bus_id;
    struct clock_source *clk;
};

struct pll_config {
    uint32_t multiplier;
    uint32_t divider;
};

struct interrupt_handler {
    uint8_t irq_number;
};

enum device_state {
    STATE_IDLE,
    STATE_ACTIVE,
    STATE_ERROR,
    STATE_RESET
};
'''


def test_extract_struct_types():
    result = extract_from_c_source(SAMPLE_C)
    type_ids = [t["id"] for t in result["types"]]
    assert "clock_source" in type_ids
    assert "peripheral_bus" in type_ids
    assert "pll_config" in type_ids
    assert "device_config" in type_ids


def test_extract_enum_types():
    result = extract_from_c_source(SAMPLE_C)
    type_ids = [t["id"] for t in result["types"]]
    assert "device_state" in type_ids


def test_extract_pointer_aspects():
    result = extract_from_c_source(SAMPLE_C)
    aspect_ids = [a["id"] for a in result["aspects"]]
    assert "clock_source_pll" in aspect_ids
    assert "peripheral_bus_clk" in aspect_ids


def test_array_excluded():
    result = extract_from_c_source(SAMPLE_C)
    aspect_ids = [a["id"] for a in result["aspects"]]
    assert "device_config_handlers" not in aspect_ids


def test_array_warning():
    result = extract_from_c_source(SAMPLE_C)
    warnings = result.get("_warnings", [])
    assert any("handlers" in w for w in warnings)


def test_labels():
    result = extract_from_c_source(SAMPLE_C)
    cs = next(t for t in result["types"] if t["id"] == "clock_source")
    assert cs["label"] == "a clock source"


def test_c_to_yaml():
    yaml_str = extract_c_to_yaml(SAMPLE_C)
    assert "clock_source" in yaml_str
    assert "peripheral_bus" in yaml_str
'''


def test_self_referential():
    result = extract_from_c_source(SAMPLE_C)
    aspect_ids = [a["id"] for a in result["aspects"]]
    assert "device_config_next" in aspect_ids
'''
