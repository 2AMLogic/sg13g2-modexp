"""Gate the WIDTH=16 bring-up on the synthesis, DEF, LVS and ERC evidence."""

import hashlib
import json
import os
import re
from pathlib import Path

FLOW = Path(__file__).resolve().parent
BUILD = FLOW / "build"
SUPPLIES = {"VDD": "POWER", "VSS": "GROUND"}
GRID = {"Metal1": "FOLLOWPIN", "TopMetal1": "STRIPE", "TopMetal2": "STRIPE"}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def check_def():
    text = (BUILD / "route/modexp.def").read_text()
    section = re.search(
        r"^SPECIALNETS \d+ ;(.*?)^END SPECIALNETS", text, re.MULTILINE | re.DOTALL
    )
    require(section, "routed DEF lacks SPECIALNETS")
    nets = dict(re.findall(r"^\s*- (\w+) ([^;]+);", section[1], re.MULTILINE))
    for net, use in SUPPLIES.items():
        body = nets.get(net, "")
        require(f"+ USE {use}" in body, f"DEF lacks {net} with USE {use}")
        for layer, shape in GRID.items():
            # A zero-width via placement can also carry SHAPE STRIPE. Count
            # only positive-width segments with both endpoints.
            pattern = rf"(?:ROUTED|NEW) {layer} [1-9]\d* \+ SHAPE {shape} \([^)]+\) \("
            count = len(re.findall(pattern, body))
            require(count, f"{net} lacks a {layer} {shape} wire")
            print(f"{net} {layer} {shape} wires = {count}")


def main():
    synth = read(BUILD / "synth.json")
    par = read(BUILD / "par.json")
    lvs = read(BUILD / "lvs.json")
    erc = read(BUILD / "erc.json")
    extract = read(BUILD / "extract.json")
    mapped = BUILD / "synth/modexp_synth.v"
    gds = BUILD / "route/modexp.gds"
    pin = read(FLOW.parent / "layout/toolchain.json")["klt_last_verified_commit"]
    for report, source in [
        (synth, FLOW.parent / "rtl/modexp.v"),
        (par, mapped),
        (extract, gds),
        (lvs, BUILD / "modexp.gate.spice"),
        (erc, gds),
    ]:
        provenance = report["provenance"]
        require(provenance["klt_git_commit"] == pin, f"klt pin mismatch for {source}")
        require(
            provenance["input"]["content_hash"] == digest(source),
            f"stale report for {source}",
        )

    require(
        synth["status"] == "ok" and synth["parameters"] == {"WIDTH": 16},
        "expected WIDTH=16 synthesis",
    )
    require(
        "sha256:" + synth["netlist_sha256"] == digest(mapped),
        "mapped netlist differs from synthesis output",
    )
    cells = synth["instance_counts_by_type"]
    libdir = Path(os.environ["PDK_ROOT"]) / "ihp-sg13g2/libs.ref/sg13g2_stdcell/lib"
    liberty = (libdir / "sg13g2_stdcell_typ_1p20V_25C.lib").read_text()
    masters = set(re.findall(r"^\s*cell\s*\(\s*(\w+)\s*\)", liberty, re.MULTILINE))
    require(
        cells and not (cells.keys() - masters),
        f"unmapped cell types: {cells.keys() - masters}",
    )
    require(
        sum(cells.values()) == synth["instance_count"], "incomplete mapped cell count"
    )
    print(
        f"WIDTH=16 mapped {synth['instance_count']} cells from {len(cells)} SG13G2 masters"
    )

    require(
        par["status"] == "ok" and par["stage_reached"] == "route",
        "detailed route incomplete",
    )
    power = par["power"]
    for key in ("pdn", "global_connect", "tapless"):
        require(power[key] is True, f"power.{key} must be true")
    for key in ("tapcell_master", "endcap_master"):
        require(power[key] is None, f"power.{key} must be null for sg13g2_stdcell")
    require(
        (power["power_net"], power["ground_net"]) == ("VDD", "VSS"),
        "unexpected supplies",
    )
    check_def()

    require(extract["status"] == "extracted", "GDS extraction incomplete")
    require(
        lvs["reference_conversion"]["form"] == "gate-level-verilog",
        "LVS requires gate-level Verilog",
    )
    require(
        lvs["status"] == lvs["power_connectivity"]["status"] == "match",
        "LVS signal or power mismatch",
    )
    spec_path = FLOW / "erc-spec.json"
    require(
        erc["provenance"]["spec"]["content_hash"] == digest(spec_path), "stale ERC spec"
    )
    spec = read(spec_path)
    layers = {entry["name"] for entry in spec["stackup"]}
    require(
        all(strap["layer"] in layers for strap in power["straps"]),
        "ERC omits a strap layer",
    )
    require(
        {n["name"] for n in spec["nets"] if n["kind"] == "supply"} == SUPPLIES.keys(),
        "ERC supplies missing",
    )
    islands = {net["name"]: net["matched_islands"] for net in erc["nets"]}
    require(islands == {"VDD": 1, "VSS": 1}, f"ERC island counts: {islands}")
    require(
        erc["erc_status"] == "clean" and erc["erc_finding_count"] == 0,
        "ERC findings present",
    )
    checked = erc["erc_coverage"]["checked"]
    for tie in ("psub_vss", "nwell_vdd"):
        require(f'erc.missing_tie:["{tie}"]' in checked, f"ERC did not check {tie}")
    print(
        "LVS signal and power match. ERC found one island per supply and zero missing ties."
    )


if __name__ == "__main__":
    main()
