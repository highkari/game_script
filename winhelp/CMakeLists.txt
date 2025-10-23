cmake_minimum_required(VERSION 3.15)
project(winhelper)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_WINDOWS_EXPORT_ALL_SYMBOLS ON)

# 设置输出为 Python 扩展模块 (.pyd)
set(PYTHON_MODULE_NAME "winhelper")

# 查找 Python
find_package(Python REQUIRED COMPONENTS Interpreter Development)
message(STATUS "Python include dirs: ${Python_INCLUDE_DIRS}")
message(STATUS "Python libs: ${Python_LIBRARIES}")

# 添加 pybind11 子模块
add_subdirectory(extern/pybind11)

# 编译 DLL/PYD
pybind11_add_module(${PYTHON_MODULE_NAME} winhelper.cpp)

# 链接 Python 库
target_include_directories(${PYTHON_MODULE_NAME} PRIVATE ${Python_INCLUDE_DIRS})
target_link_libraries(${PYTHON_MODULE_NAME} PRIVATE ${Python_LIBRARIES})
target_link_libraries(winhelper PRIVATE d3d11)
target_link_libraries(winhelper PRIVATE pybind11::module PRIVATE d3d9.lib)