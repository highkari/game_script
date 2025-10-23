#include <windows.h>
#include <string>
#include <iostream>
#include <vector>
#include <io.h>
#include <fcntl.h>
#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <pybind11/stl.h>     // 支持 std::vector, std::tuple
#include <dxgi1_2.h>
#include <stdexcept>
#include <wrl/client.h>


#pragma comment(lib, "d3d9.lib")

namespace py = pybind11;
using Microsoft::WRL::ComPtr;


namespace py = pybind11;

static HWND g_cachedHwnd = nullptr;
static bool g_isBackground = false;

// string → wstring
std::wstring to_wstr(const std::string& s) {
    int len = MultiByteToWideChar(CP_UTF8, 0, s.c_str(), -1, nullptr, 0);
    std::wstring ws(len, L'\0');
    MultiByteToWideChar(CP_UTF8, 0, s.c_str(), -1, &ws[0], len);
    ws.pop_back();
    return ws;
}

std::string wstring_to_utf8(const std::wstring& wstr) {
    if (wstr.empty()) return {};
    int size_needed = WideCharToMultiByte(CP_UTF8, 0, wstr.data(), (int)wstr.size(), NULL, 0, NULL, NULL);
    std::string strTo(size_needed, 0);
    WideCharToMultiByte(CP_UTF8, 0, wstr.data(), (int)wstr.size(), strTo.data(), size_needed, NULL, NULL);
    return strTo;
}

// 窗口信息结构
struct WindowInfo {
    uintptr_t hwnd;    // 句柄
    std::wstring title; // 标题
    std::wstring cls;   // 类名
};

// 回调函数
BOOL CALLBACK EnumWindowsProc2(HWND hwnd, LPARAM lParam) {
    std::vector<WindowInfo>* windows = reinterpret_cast<std::vector<WindowInfo>*>(lParam);

    wchar_t title[256] = {0};
    wchar_t cls[256] = {0};

    GetWindowTextW(hwnd, title, 256);
    GetClassNameW(hwnd, cls, 256);

    windows->push_back(WindowInfo{
        reinterpret_cast<uintptr_t>(hwnd),
        title,
        cls
    });

    return TRUE;
}


std::vector<py::dict> get_all_windows() {
    std::vector<WindowInfo> windows;
    EnumWindows(EnumWindowsProc2, reinterpret_cast<LPARAM>(&windows));

    std::vector<py::dict> result;
    for (auto& win : windows) {
        py::dict d;
        d["hwnd"] = win.hwnd;
        // 转换 wstring -> utf8 string
        d["title"] = wstring_to_utf8(win.title);      // 转 UTF-8
        d["class_name"] = wstring_to_utf8(win.cls);  // 转 UTF-8
        result.push_back(d);
    }

    return result;
}

BOOL CALLBACK EnumWindowsProc(HWND hwnd, LPARAM lParam) {
    wchar_t title[256];
    wchar_t className[256];

    GetWindowTextW(hwnd, title, 256);
    GetClassNameW(hwnd, className, 256);

    auto* params = reinterpret_cast<std::pair<std::wstring, std::wstring>*>(lParam);

    std::wstring targetTitle = params->first;
    std::wstring targetClass = params->second;

    std::wstring winTitle(title);
    std::wstring winClass(className);
	
    //std::wcout << L"Enum: title=[" << winTitle 
    //           << L"], class=[" << winClass << L"]" << std::endl;

    bool matchTitle = targetTitle.empty() || (winTitle.find(targetTitle) != std::wstring::npos);
    bool matchClass = targetClass.empty() || (winClass.find(targetClass) != std::wstring::npos);

    if (matchTitle && matchClass) {
        g_cachedHwnd = hwnd;
        return FALSE; // stop enum
    }
    return TRUE;
}

int GetHwnd(const std::string& title, const std::string& cls) {
	//std::cout << title << "," << cls << std::endl;
    g_cachedHwnd = nullptr;

    // 转换成 wstring
    std::wstring wtitle(title.begin(), title.end());
    std::wstring wcls(cls.begin(), cls.end());

    std::pair<std::wstring, std::wstring> params = {wtitle, wcls};
    EnumWindows(EnumWindowsProc, reinterpret_cast<LPARAM>(&params));

    return reinterpret_cast<intptr_t>(g_cachedHwnd); // 返回整数句柄
}

// 2. BindHwnd
int BindHwnd(unsigned int hwnd_val, bool isBackGround) {
    HWND hwnd = (HWND)(intptr_t)hwnd_val;
    if (!IsWindow(hwnd)) return 0;
    g_cachedHwnd = hwnd;
    g_isBackground = isBackGround;
    OutputDebugStringA("Bind window successfully\n");
	//ShowWindow(hwnd, SW_RESTORE);
    return  1;
}

int SetForeground() {
    if (!g_cachedHwnd) {
        throw std::runtime_error("No hwnd bound");
    }
    ShowWindow(g_cachedHwnd, SW_RESTORE);
    return SetForegroundWindow(g_cachedHwnd);
}

// 3. SetScale
int SetScale(int w, int h) {
    if (!g_cachedHwnd) return 0;

    // 获取窗口样式
    DWORD style = (DWORD)GetWindowLongPtr(g_cachedHwnd, GWL_STYLE);
    DWORD exStyle = (DWORD)GetWindowLongPtr(g_cachedHwnd, GWL_EXSTYLE);

    RECT rc = { 0, 0, w, h };
    // 调整为窗口矩形大小（含边框 + 标题栏）
    if (!AdjustWindowRectEx(&rc, style, FALSE, exStyle)) {
        return 0;
    }

    int winW = rc.right - rc.left;
    int winH = rc.bottom - rc.top;

    // 保持窗口左上角位置不变
    RECT winRc;
    GetWindowRect(g_cachedHwnd, &winRc);

    return MoveWindow(
        g_cachedHwnd,
        winRc.left, winRc.top,
        winW, winH,
        TRUE
    ) ? 1 : 0;
}




POINT g_lastMouse = { 0, 0 };  // 缓存鼠标位置

// 鼠标移动
int MouseMove(int x, int y) {
    if (!g_cachedHwnd) return 0;

    g_lastMouse.x = x;
    g_lastMouse.y = y;

    if (g_isBackground) {
        LPARAM lParam = MAKELPARAM(x, y);
        SendMessage(g_cachedHwnd, WM_MOUSEMOVE, 0, lParam);
    }
    else {
        POINT pt = { x, y };
        ClientToScreen(g_cachedHwnd, &pt);
        return SetCursorPos(pt.x, pt.y) ? 1 : 0;
    }
    return 1;
}

// 鼠标点击（使用上一次 MouseMove 缓存的坐标）
int MouseClick(int button) {
    if (!g_cachedHwnd) return 0;

    UINT downMsg = 0, upMsg = 0;
    WPARAM wParamDown = 0, wParamUp = 0;

    switch (button) {
    case 1: downMsg = WM_LBUTTONDOWN; upMsg = WM_LBUTTONUP; wParamDown = MK_LBUTTON; wParamUp = 0; break;
    case 2: downMsg = WM_MBUTTONDOWN; upMsg = WM_MBUTTONUP; wParamDown = MK_MBUTTON; wParamUp = 0; break;
    case 3: downMsg = WM_RBUTTONDOWN; upMsg = WM_RBUTTONUP; wParamDown = MK_RBUTTON; wParamUp = 0; break;
    default: return 0;
    }

    if (g_isBackground) {
        LPARAM lParam = MAKELPARAM(g_lastMouse.x, g_lastMouse.y);
        SendMessage(g_cachedHwnd, downMsg, wParamDown, lParam);
        SendMessage(g_cachedHwnd, upMsg, wParamUp, lParam);
    }
    else {
        INPUT inputs[2] = {};
        inputs[0].type = INPUT_MOUSE;
        inputs[0].mi.dwFlags = downMsg == WM_LBUTTONDOWN ? MOUSEEVENTF_LEFTDOWN :
            downMsg == WM_MBUTTONDOWN ? MOUSEEVENTF_MIDDLEDOWN :
            MOUSEEVENTF_RIGHTDOWN;
        inputs[1].type = INPUT_MOUSE;
        inputs[1].mi.dwFlags = downMsg == WM_LBUTTONDOWN ? MOUSEEVENTF_LEFTUP :
            downMsg == WM_MBUTTONDOWN ? MOUSEEVENTF_MIDDLEUP :
            MOUSEEVENTF_RIGHTUP;
        return SendInput(2, inputs, sizeof(INPUT)) == 2 ? 1 : 0;
    }

    return 1;
}

// 键盘按键
int KeyPress(int vk) {
    if (!g_cachedHwnd) return 0;

    if (g_isBackground) {
        SendMessage(g_cachedHwnd, WM_KEYDOWN, vk, 0);
        SendMessage(g_cachedHwnd, WM_KEYUP, vk, 0);
    }
    else {
        INPUT inputs[2] = {};
        inputs[0].type = INPUT_KEYBOARD; inputs[0].ki.wVk = (WORD)vk;
        inputs[1].type = INPUT_KEYBOARD; inputs[1].ki.wVk = (WORD)vk; inputs[1].ki.dwFlags = KEYEVENTF_KEYUP;
        return SendInput(2, inputs, sizeof(INPUT)) == 2 ? 1 : 0;
    }

    return 1;
}

py::array_t<uint8_t> CaptureClientArea() {
    
    if (!g_cachedHwnd) throw std::runtime_error("No hwnd bound");
    HWND hwnd = g_cachedHwnd;
    // --- 1) 客户区尺寸 & 客户区左上角的屏幕坐标 ---
    RECT rcClient;
    GetClientRect(hwnd, &rcClient); // rcClient:0,0,w,h  这里返回的是相对坐标
    int clientW = rcClient.right - rcClient.left;
    int clientH = rcClient.bottom - rcClient.top;
    if (clientW <= 0 || clientH <= 0) throw std::runtime_error("Invalid client size");

    POINT clientTopLeft = { 0, 0 };
    ClientToScreen(hwnd, &clientTopLeft); // 获取客户区在屏幕上的坐标 ，这里才是客户区的绝对坐标,x,y

    // --- 2) 整个窗口尺寸（含标题栏/边框）与偏移计算 ---
    RECT wndRect;
    GetWindowRect(hwnd, &wndRect);  
    int wndW = wndRect.right - wndRect.left;
    int wndH = wndRect.bottom - wndRect.top;
    if (wndW <= 0 || wndH <= 0) throw std::runtime_error("Invalid window size");

    int offsetX = clientTopLeft.x - wndRect.left;
    int offsetY = clientTopLeft.y - wndRect.top;

    HDC hdcWindow = GetWindowDC(hwnd);
    if (!hdcWindow) throw std::runtime_error("GetWindowDC failed");
    HDC hdcMem = CreateCompatibleDC(hdcWindow);
    if (!hdcMem) {
        ReleaseDC(hwnd, hdcWindow);
        throw std::runtime_error("CreateCompatibleDC failed");
    }

    HBITMAP hbmWindow = CreateCompatibleBitmap(hdcWindow, wndW, wndH);
    if (!hbmWindow) {
        DeleteDC(hdcMem);
        ReleaseDC(hwnd, hdcWindow);
        throw std::runtime_error("CreateCompatibleBitmap failed");
    }
    HGDIOBJ oldWindowBmp = SelectObject(hdcMem, hbmWindow);


    BOOL pwRes = PrintWindow(hwnd, hdcMem, PW_RENDERFULLCONTENT);

    if (!pwRes) {
        HDC hdcScreen = GetDC(nullptr);
        if (!hdcScreen) {
            SelectObject(hdcMem, oldWindowBmp);
            DeleteObject(hbmWindow);
            DeleteDC(hdcMem);
            ReleaseDC(hwnd, hdcWindow);
            throw std::runtime_error("PrintWindow failed and GetDC(NULL) failed");
        }

        if (!BitBlt(hdcMem, 0, 0, wndW, wndH, hdcScreen, wndRect.left, wndRect.top, SRCCOPY)) {
            ReleaseDC(nullptr, hdcScreen);
            SelectObject(hdcMem, oldWindowBmp);
            DeleteObject(hbmWindow);
            DeleteDC(hdcMem);
            ReleaseDC(hwnd, hdcWindow);
            throw std::runtime_error("PrintWindow failed and BitBlt from screen failed");
        }
        ReleaseDC(nullptr, hdcScreen);
    }

    HDC hdcCrop = CreateCompatibleDC(hdcWindow);
    if (!hdcCrop) {
        SelectObject(hdcMem, oldWindowBmp);
        DeleteObject(hbmWindow);
        DeleteDC(hdcMem);
        ReleaseDC(hwnd, hdcWindow);
        throw std::runtime_error("CreateCompatibleDC (crop) failed");
    }
    HBITMAP hbmCrop = CreateCompatibleBitmap(hdcWindow, clientW, clientH);
    if (!hbmCrop) {
        DeleteDC(hdcCrop);
        SelectObject(hdcMem, oldWindowBmp);
        DeleteObject(hbmWindow);
        DeleteDC(hdcMem);
        ReleaseDC(hwnd, hdcWindow);
        throw std::runtime_error("CreateCompatibleBitmap (crop) failed");
    }
    HGDIOBJ oldCropBmp = SelectObject(hdcCrop, hbmCrop);

    if (!BitBlt(hdcCrop, 0, 0, clientW, clientH, hdcMem, offsetX, offsetY, SRCCOPY)) {
        SelectObject(hdcCrop, oldCropBmp);
        DeleteObject(hbmCrop);
        DeleteDC(hdcCrop);
        SelectObject(hdcMem, oldWindowBmp);
        DeleteObject(hbmWindow);
        DeleteDC(hdcMem);
        ReleaseDC(hwnd, hdcWindow);
        throw std::runtime_error("BitBlt crop failed");
    }

    BITMAP bmp;
    GetObject(hbmCrop, sizeof(BITMAP), &bmp);

    BITMAPINFOHEADER bi;
    ZeroMemory(&bi, sizeof(bi));
    bi.biSize = sizeof(BITMAPINFOHEADER);
    bi.biWidth = clientW;
    bi.biHeight = -clientH; // top-down
    bi.biPlanes = 1;
    bi.biBitCount = 24;     
    bi.biCompression = BI_RGB;

    int rowBytes = ((clientW * 24 + 31) / 32) * 4;
    std::vector<uint8_t> dibBuf(rowBytes * clientH);

    if (!GetDIBits(hdcCrop, hbmCrop, 0, clientH, dibBuf.data(), reinterpret_cast<BITMAPINFO*>(&bi), DIB_RGB_COLORS)) {
        SelectObject(hdcCrop, oldCropBmp);
        DeleteObject(hbmCrop);
        DeleteDC(hdcCrop);
        SelectObject(hdcMem, oldWindowBmp);
        DeleteObject(hbmWindow);
        DeleteDC(hdcMem);
        ReleaseDC(hwnd, hdcWindow);
        throw std::runtime_error("GetDIBits failed");
    }

    std::vector<uint8_t> outBuf(clientW * clientH * 3);
    for (int y = 0; y < clientH; ++y) {
        uint8_t* srcRow = dibBuf.data() + y * rowBytes;
        uint8_t* dstRow = outBuf.data() + y * (clientW * 3);
        memcpy(dstRow, srcRow, clientW * 3);
    }

    SelectObject(hdcCrop, oldCropBmp);
    DeleteObject(hbmCrop);
    DeleteDC(hdcCrop);

    SelectObject(hdcMem, oldWindowBmp);
    DeleteObject(hbmWindow);
    DeleteDC(hdcMem);
    ReleaseDC(hwnd, hdcWindow);

    py::array_t<uint8_t> result({ clientH, clientW, 3 });
    auto buf = result.request();
    memcpy(buf.ptr, outBuf.data(), outBuf.size());

    return result;
}


PYBIND11_MODULE(winhelper, m) {
	m.def("listWindows", &get_all_windows, "Print all top-level windows (HWND, Title, ClassName)");
    m.def("GetHwnd", &GetHwnd);
    m.def("BindHwnd", &BindHwnd);
    m.def("SetScale", &SetScale);
    m.def("SetForeground", &SetForeground);
    m.def("Capture_gdi", &CaptureClientArea);
    m.def("MouseMove", &MouseMove);
    m.def("MouseClick", &MouseClick);
    m.def("KeyPress", &KeyPress);
}
