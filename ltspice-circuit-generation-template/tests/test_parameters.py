from __future__ import annotations

from circuitgen.parameters import load_parameters, write_params_inc


def test_params_inc_has_one_ltspice_param_per_variable(tmp_path) -> None:
    params = load_parameters(
        {
            "parameters": {
                "R1": {"value": 1000, "min": 100, "max": 10000, "unit": "ohm"},
                "C1": {"value": 1e-7, "min": 1e-9, "max": 1e-5, "unit": "F"},
            }
        }
    )
    output = tmp_path / "params.inc"

    write_params_inc(params, output)

    text = output.read_text(encoding="ascii")
    assert ".param R1=1000" in text
    assert ".param C1=1e-07" in text


def test_parameter_outside_bounds_is_rejected() -> None:
    params = load_parameters(
        {
            "parameters": {
                "R1": {"value": 1000, "min": 100, "max": 10000, "unit": "ohm"},
            }
        }
    )

    try:
        params.with_values({"R1": 1})
    except ValueError as exc:
        assert "R1" in str(exc)
    else:
        raise AssertionError("out-of-range parameter must fail")

