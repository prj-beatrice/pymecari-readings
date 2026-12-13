#define PY_SSIZE_T_CLEAN
#define Py_LIMITED_API 0x030c0000
#include <Python.h>

#include <memory>
#include <string>
#include <utility>

#include "mecari/input_normalization.h"
#include "mecari/japanese_analyzer_linear_pron_only.h"
#include "mecari/japanese_lattice_mecari_pron_only.h"
#include "mecari/special_prons.h"
#include "mecari/util.h"
#include "mecari/web_demo/wasm_icu_init.h"

extern "C" const unsigned char mecari_readings[];

namespace {
using Lattice = mecari::JapaneseLatticeMecariPronOnly;
using Analyzer = mecari::JapaneseAnalyzerLinearPronOnly<Lattice>;
constexpr char kName[] = "pymecari_readings.Analyzer";

void Dispose(PyObject* owner) {
  delete static_cast<Analyzer*>(PyCapsule_GetPointer(owner, kName));
}

PyObject* Open(PyObject*, PyObject*) {
  const auto icu = mecari::web_demo::EnsureIcuDataInitialized();
  if (!icu.ok())
    return PyErr_Format(PyExc_RuntimeError, "%s", icu.ToString().c_str());
  auto resources =
      mecari::OwnedJapaneseAnalyzerLinearPronOnlyResources::BuildFromRoot(
          mecari_readings);
  if (!resources.ok())
    return PyErr_Format(PyExc_ValueError, "%s",
                        resources.status().ToString().c_str());
  auto analyzer = std::make_unique<Analyzer>(std::move(*resources));
  PyObject* owner = PyCapsule_New(analyzer.get(), kName, Dispose);
  if (owner) analyzer.release();
  return owner;
}

PyObject* Read(PyObject*, PyObject* args) {
  PyObject *owner, *text;
  if (!PyArg_ParseTuple(args, "OU", &owner, &text)) return nullptr;
  const auto* analyzer =
      static_cast<Analyzer*>(PyCapsule_GetPointer(owner, kName));
  if (!analyzer) return nullptr;
  Py_ssize_t size;
  const char* chars = PyUnicode_AsUTF8AndSize(text, &size);
  if (!chars) return nullptr;
  auto input = mecari::NormalizeAndRewrite(absl::string_view(chars, size));
  if (!input.ok())
    return PyErr_Format(PyExc_ValueError, "%s",
                        input.status().ToString().c_str());
  const auto line = mecari_util::StripTrailingWhitespace(*input);
  if (line.empty()) return Py_BuildValue("(s[])", "");
  Lattice lattice;
  auto nodes = analyzer->Analyze(line, &lattice, nullptr);
  if (!nodes.ok())
    return PyErr_Format(PyExc_RuntimeError, "%s",
                        nodes.status().ToString().c_str());
  std::string kana;
  PyObject* unknown = PyList_New(0);
  if (!unknown) return nullptr;
  for (const auto* node : *nodes) {
    bool missing = false;
    for (const auto& part : node->subnodes) {
      const auto pron = part.pron();
      missing |= pron == mecari::kUnkPron;
      // 無音と読み不明の部分には区切りを残す。
      if (mecari::IsSpecialPron(pron))
        kana.push_back(' ');
      else
        kana.append(pron.data(), pron.size());
    }
    if (missing) {
      const auto s = node->surface();
      PyObject* word = PyUnicode_FromStringAndSize(s.data(), s.size());
      if (!word || PyList_Append(unknown, word) < 0) {
        Py_XDECREF(word);
        Py_DECREF(unknown);
        return nullptr;
      }
      Py_DECREF(word);
    }
  }
  return Py_BuildValue("(s#N)", kana.data(),
                       static_cast<Py_ssize_t>(kana.size()), unknown);
}
PyMethodDef methods[] = {{"load", Open, METH_NOARGS, nullptr},
                         {"read", Read, METH_VARARGS, nullptr},
                         {nullptr, nullptr, 0, nullptr}};
PyModuleDef module = {PyModuleDef_HEAD_INIT, "_mecari", nullptr, -1, methods};
}  // namespace
PyMODINIT_FUNC PyInit__mecari() { return PyModule_Create(&module); }
