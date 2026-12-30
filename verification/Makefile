SIM := icarus
TOPLEVEL_LANG := verilog
COCOTB_TOPLEVEL := modexp
COCOTB_TEST_MODULES := test_modexp
VERILOG_SOURCES := $(abspath ../rtl/modexp.v)

export WIDTH ?= 16
COMPILE_ARGS += -Pmodexp.WIDTH=$(WIDTH)
SIM_BUILD := sim_build/width-$(WIDTH)
COCOTB_RESULTS_FILE := $(SIM_BUILD)/results.xml

include $(shell cocotb-config --makefiles)/Makefile.sim
