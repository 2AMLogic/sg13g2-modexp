"""Check the public ports of each Icarus elaboration against Python pow."""

import os
import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer


async def start(dut, base, exp, mod):
    # Drive and sample at falling edges, after the rising-edge register updates.
    assert int(dut.done.value) == 0
    dut.base_in.value = base
    dut.exp_in.value = exp
    dut.mod_in.value = mod
    dut.start.value = 1
    await FallingEdge(dut.clk)
    dut.start.value = 0
    assert int(dut.done.value) == 0


@cocotb.test()
async def check_modexp(dut):
    width = len(dut.result)
    assert width == int(os.environ["WIDTH"])
    assert all(len(port) == width for port in (dut.base_in, dut.exp_in, dut.mod_in))
    maximum = (1 << width) - 1
    seed = int(os.environ.get("MODEXP_SEED", "0"))
    rng = random.Random(seed)
    vectors = [
        (0, 0, 2),
        (0, maximum, 2),
        (maximum - 1, maximum, maximum),
        (maximum - 1, 0, maximum),
        (3, 5, 7),
    ]
    random_cases = 40
    for _ in range(random_cases):
        mod = rng.randint(2, maximum)
        vectors.append((rng.randrange(mod), rng.randint(0, maximum), mod))
    dut._log.info(
        "DUT WIDTH=%d seed=%d cases=%d (%d random)",
        width,
        seed,
        len(vectors),
        random_cases,
    )

    dut.rst_n.value = 0
    dut.start.value = 0
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start(start_high=False))
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    assert int(dut.result.value) == int(dut.done.value) == 0
    dut.rst_n.value = 1

    # Two multiplies per bit at most, each with load, WIDTH steps and commit.
    deadline = width * (2 * (width + 2) + 1) + 2
    await start(dut, 3, maximum, 7)
    await FallingEdge(dut.clk)
    assert int(dut.result.value) == 1
    # Assert AND release reset before the next rising edge.
    dut.rst_n.value = 0
    await Timer(2, unit="ns")
    assert int(dut.result.value) == int(dut.done.value) == 0
    dut.rst_n.value = 1
    for _ in range(deadline):
        await FallingEdge(dut.clk)
        assert int(dut.done.value) == 0, "aborted transaction completed"

    for base, exp, mod in vectors:
        await start(dut, base, exp, mod)
        for _ in range(deadline):
            await FallingEdge(dut.clk)
            if int(dut.done.value):
                break
        else:
            raise AssertionError(f"missing completion within {deadline} clocks")
        expected = pow(base, exp, mod)
        actual = int(dut.result.value)
        assert actual == expected, (
            f"pow({base}, {exp}, {mod}) expected {expected}, got {actual}"
        )
        await FallingEdge(dut.clk)
        assert int(dut.done.value) == 0, "done exceeded one clock"
