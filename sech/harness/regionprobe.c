/* Counted region for callgrind: run with --toggle-collect=counted_region --dump-after=counted_region, so one
   profile part holds exactly one call of the Python callable passed to regionprobe.call. Declares
   Py_MOD_GIL_NOT_USED so importing it keeps the GIL off. Build with -O0 so the symbol stays a real frame. */
#define PY_SSIZE_T_CLEAN
#include <Python.h>

__attribute__((noinline, visibility("default"))) PyObject *counted_region(PyObject *f)
{
    PyObject *result = PyObject_CallNoArgs(f);
    return result;
}

static PyObject *call(PyObject *self, PyObject *f) { return counted_region(f); }

static PyMethodDef methods[] = {{"call", call, METH_O, "call f() inside the counted region"}, {NULL, NULL, 0, NULL}};
static PyModuleDef_Slot slots[] = {{Py_mod_gil, Py_MOD_GIL_NOT_USED}, {0, NULL}};
static struct PyModuleDef def = {PyModuleDef_HEAD_INIT, "regionprobe", NULL, 0, methods, slots};
PyMODINIT_FUNC PyInit_regionprobe(void) { return PyModuleDef_Init(&def); }
