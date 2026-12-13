load("@rules_cc//cc:cc_binary.bzl", "cc_binary")

cc_binary(
    name = "_mecari.abi3.so",
    additional_compiler_inputs = ["mecari_readings.bin"],
    srcs = ["binding.cc", "model.S"] + glob(["include/**/*.h"]),
    copts = ["-Ibindings/include", "-fvisibility=hidden"],
    linkshared = True,
    additional_linker_inputs = ["exports.map"],
    linkopts = ["-Wl,--version-script=$(location exports.map)"],
    linkstatic = True,
    deps = [
        "//mecari:input_normalization",
        "//mecari:japanese_analyzer_linear_pron_only",
        "//mecari:japanese_analyzer_linear_pron_only_resources",
        "//mecari:japanese_lattice_mecari_pron_only",
        "//mecari:special_prons",
        "//mecari:util",
        "//mecari/web_demo:wasm_icu_init",
    ],
)
