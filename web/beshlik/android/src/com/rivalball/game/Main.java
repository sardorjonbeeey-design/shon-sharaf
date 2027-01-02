package com.rivalball.game;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.webkit.*;
import java.io.ByteArrayInputStream;
import java.io.IOException;

/** The whole game is one page inside the app (assets/game.html) and plays without internet. Internet is used only for the account: SERVER/api, after the player taps Telegram. */
public class Main extends Activity {
  static final String HOST = "appassets.androidplatform.net", HOME = "https://" + HOST + "/game.html", SERVER = "element3v3.zaminfk.workers.dev", BOT = "https://t.me/rivalball_bot?start=";
  WebView web;

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    if (Build.VERSION.SDK_INT >= 28) try { // draw beside the camera hole too (API 28 field)
      WindowManager.LayoutParams p = getWindow().getAttributes();
      WindowManager.LayoutParams.class.getField("layoutInDisplayCutoutMode").setInt(p, 1);
      getWindow().setAttributes(p);
    } catch (Exception e) { /* the game then stays beside the hole */ }
    turn(0); // horizontal only
    build();
  }

  void build() {
    web = new WebView(this);
    web.setBackgroundColor(Color.rgb(21, 82, 240));
    web.setOverScrollMode(View.OVER_SCROLL_NEVER);
    web.setVerticalScrollBarEnabled(false);
    web.setHorizontalScrollBarEnabled(false);
    web.setLongClickable(false);
    web.setHapticFeedbackEnabled(false);
    web.setOnLongClickListener(new View.OnLongClickListener() { public boolean onLongClick(View v) { return true; } });
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    s.setMediaPlaybackRequiresUserGesture(false);
    s.setAllowFileAccess(false);
    s.setAllowContentAccess(false);
    s.setSupportZoom(false);
    s.setTextZoom(100);
    s.setUseWideViewPort(true);
    web.addJavascriptInterface(new App(), "APP");
    web.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
        if (HOST.equals(r.getUrl().getHost()) && "/game.html".equals(r.getUrl().getPath())) try {
          return new WebResourceResponse("text/html", "utf-8", getAssets().open("game.html"));
        } catch (IOException e) { /* falls through to the empty answer */ }
        String p = r.getUrl().getPath();
        if ("https".equals(r.getUrl().getScheme()) && SERVER.equals(r.getUrl().getHost()) && p != null && p.startsWith("/api/")) return null; // the account
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", null, new ByteArrayInputStream(new byte[0]));
      }
      @Override public boolean shouldOverrideUrlLoading(WebView v, String u) {
        // the only way out of the app: our own bot
        if (u != null && u.startsWith(BOT)) try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(u))); } catch (ActivityNotFoundException e) { /* no Telegram and no browser */ }
        return !HOME.equals(u);
      }
      // Android 8+: the page was closed by the system (no memory). Start it again instead of closing the app
      public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { v.destroy(); build(); return true; }
    });
    setContentView(web);
    full();
    web.loadUrl(HOME);
  }

  class App {
    @JavascriptInterface public void turn(final int view) {
      getSharedPreferences("app", 0).edit().putInt("view", view).apply();
      runOnUiThread(new Runnable() { public void run() { Main.this.turn(view); } });
    }
  }

  void turn(int view) { setRequestedOrientation(view == 1 ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT : ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE); }

  void full() {
    getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
  }

  @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) full(); }
  @Override protected void onPause() { web.onPause(); super.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); full(); }

  @Override public void onBackPressed() {
    web.evaluateJavascript("!!(window.BACK&&window.BACK())", new ValueCallback<String>() {
      public void onReceiveValue(String v) { if (!"true".equals(v)) moveTaskToBack(true); }
    });
  }
}
