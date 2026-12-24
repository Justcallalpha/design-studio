// Put before every library source: raw picture bytes must leave the program unchanged on Windows.
#ifndef _USE_MATH_DEFINES
#define _USE_MATH_DEFINES
#endif
#include <cmath>
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif
#ifdef _WIN32
#include <cstdio>
#include <fcntl.h>
#include <io.h>
namespace { struct RawOut { RawOut() { _setmode(_fileno(stdout), _O_BINARY); } } raw_out; }
#endif
