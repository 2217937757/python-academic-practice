package com.xuetong.app;

import android.app.Activity;
import android.os.Build;
import android.os.Bundle;
import android.view.DisplayCutout;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.graphics.Color;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;

public class MainActivity extends Activity {

    private WebView web;
    private File dataDir;

    /** JS 桥接对象：原生持久化到应用私有目录，清除浏览器缓存不会丢失 */
    public class XuetongNativeBridge {
        @JavascriptInterface
        public boolean isNative() { return true; }

        private File keyFile(String key) {
            String safe = key.replaceAll("[^A-Za-z0-9_\\-]", "_");
            return new File(dataDir, "xt_" + safe + ".json");
        }

        @JavascriptInterface
        public void save(String key, String value) {
            try {
                FileOutputStream fos = new FileOutputStream(keyFile(key));
                fos.write(value.getBytes(StandardCharsets.UTF_8));
                fos.close();
            } catch (Exception e) { }
        }

        @JavascriptInterface
        public String load(String key) {
            try {
                File f = keyFile(key);
                if (!f.exists()) return null;
                FileInputStream fis = new FileInputStream(f);
                byte[] buf = new byte[(int) f.length()];
                int len = fis.read(buf);
                fis.close();
                return new String(buf, 0, Math.max(len, 0), StandardCharsets.UTF_8);
            } catch (Exception e) { return null; }
        }

        @JavascriptInterface
        public void remove(String key) {
            try { keyFile(key).delete(); } catch (Exception e) { }
        }

        /** 从 APK 内置 assets 读取文件（绕过 file:// 的 CORS 限制） */
        @JavascriptInterface
        public String loadAsset(String path) {
            String[] paths = new String[]{path, path.replace('/', '\\'), path.replace('\\', '/')};
            for (String p : paths) {
                try {
                    java.io.InputStream is = getAssets().open(p);
                    java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream();
                    byte[] buf = new byte[8192];
                    int n;
                    while ((n = is.read(buf)) != -1) bos.write(buf, 0, n);
                    is.close();
                    return new String(bos.toByteArray(), StandardCharsets.UTF_8);
                } catch (Exception e) { }
            }
            return null;
        }

        /** 返回状态栏高度(px)，供网页顶部留出刘海/状态栏空间 */
        @JavascriptInterface
        public int statusBarHeight() {
            int result = 0;
            int resId = getResources().getIdentifier("status_bar_height", "dimen", "android");
            if (resId > 0) result = getResources().getDimensionPixelSize(resId);
            return result;
        }
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // ===== 沉浸式全面屏：内容延伸到状态栏/刘海下方，网页顶部用 --safe-top 留白 =====
        Window window = getWindow();
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.LOLLIPOP) {
            // 状态栏透明，让网页的蓝色标题栏延伸上去
            window.setStatusBarColor(Color.TRANSPARENT);
            window.setNavigationBarColor(Color.parseColor("#ffffff"));
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            // Android 11+：内容延伸到系统栏下方，由网页 safe-top 避让
            window.setDecorFitsSystemWindows(false);
        } else {
            // Android 10 及以下
            View decor = window.getDecorView();
            decor.setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
        }
        // 刘海屏：内容绘制到刘海区域（网页顶部再按 safe-top 避让）
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            WindowManager.LayoutParams lp = window.getAttributes();
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            window.setAttributes(lp);
        }
        dataDir = new File(getFilesDir(), "xuetong_data");
        if (!dataDir.exists()) dataDir.mkdirs();

        web = new WebView(this);
        web.setBackgroundColor(Color.parseColor("#eef2f8"));
        setContentView(web);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccessFromFileURLs(true);
        s.setAllowUniversalAccessFromFileURLs(true);

        web.addJavascriptInterface(new XuetongNativeBridge(), "XuetongNative");

        // 把 insets（状态栏/刘海/导航栏）高度注入网页，由 CSS 变量避让
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, String url) { return false; }

            @Override
            public void onPageFinished(WebView v, String url) {
                applyInsets();
            }
        });

        web.loadUrl("file:///android_asset/index.html");
    }

    /** 计算系统 insets，注入到网页的 CSS 变量，供页面避让刘海/状态栏/手势条（dp单位） */
    private void applyInsets() {
        final int[] insets = new int[3]; // top, bottom, cutoutLeft (全部 px)
        XuetongNativeBridge bridge = new XuetongNativeBridge();
        int statusH = bridge.statusBarHeight();
        insets[0] = statusH; // 沉浸式：顶部需要避让状态栏/刘海
        View root = web.getRootView();
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            WindowInsets wi = root != null ? root.getRootWindowInsets() : null;
            if (wi != null) {
                int sb = wi.getInsets(WindowInsets.Type.statusBars()).top;
                insets[0] = sb > 0 ? sb : statusH;
                insets[1] = wi.getInsets(WindowInsets.Type.navigationBars()).bottom;
                DisplayCutout cutout = wi.getDisplayCutout();
                if (cutout != null) insets[2] = Math.max(cutout.getSafeInsetLeft(), cutout.getSafeInsetRight());
            }
        }
        // 转成 dp 注入网页（网页 CSS 像素 = dp）
        final float density = getResources().getDisplayMetrics().density;
        final int top = Math.round(insets[0] / density);
        final int bottom = Math.round(insets[1] / density);
        final int side = Math.round(insets[2] / density);
        String js = "document.documentElement.style.setProperty('--safe-top'," + top + "px);" +
                    "document.documentElement.style.setProperty('--safe-bottom'," + bottom + "px);" +
                    "document.documentElement.style.setProperty('--safe-side'," + side + "px);";
        web.evaluateJavascript(js, null);
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (!hasFocus) return;
        // 此时 DecorView 已就绪，安全设置导航栏图标外观
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            WindowInsetsController cic = getWindow().getInsetsController();
            if (cic != null) {
                // 状态栏是透明+深色标题栏 → 图标用浅色；导航栏白底 → 图标用深色
                cic.setSystemBarsAppearance(
                    WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS,
                    WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS);
                cic.setSystemBarsAppearance(
                    WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS,
                    WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS);
            }
        }
        applyInsets();
    }

    @Override
    public void onBackPressed() {
        if (web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }
}
