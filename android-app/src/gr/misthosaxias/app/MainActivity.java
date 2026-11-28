package gr.misthosaxias.app;
import android.app.Activity;
import android.os.Bundle;
import android.content.Intent;
import android.net.Uri;
import android.graphics.Color;
import android.view.Gravity;
import android.view.ViewGroup;
import android.webkit.*;
import android.widget.*;
import android.print.PrintManager;

public final class MainActivity extends Activity {
    private static final String HOME="https://bigboy87.github.io/misthos-axias/";
    private WebView web;
    private ValueCallback<Uri[]> fileCallback;
    private static final int PICK=100;
    private boolean internal(Uri u){
        return "https".equalsIgnoreCase(u.getScheme()) && "bigboy87.github.io".equalsIgnoreCase(u.getHost()) && u.getPort()==-1 && u.getPath()!=null && u.getPath().startsWith("/misthos-axias/");
    }
    private void external(Uri u){
        String s=u.getScheme();if(!"https".equalsIgnoreCase(s)&&!"http".equalsIgnoreCase(s))return;
        try{startActivity(new Intent(Intent.ACTION_VIEW,u));}catch(Exception e){toast("Δεν υπάρχει διαθέσιμος browser.");}
    }
    private void toast(String s){Toast.makeText(this,s,Toast.LENGTH_LONG).show();}
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Color.rgb(7,20,38));
        LinearLayout bar=new LinearLayout(this);bar.setGravity(Gravity.CENTER_VERTICAL);bar.setPadding(dp(12),dp(2),dp(4),dp(2));
        TextView title=new TextView(this);title.setText("Μισθός Αξίας");title.setTextColor(Color.WHITE);title.setTextSize(16);
        bar.addView(title,new LinearLayout.LayoutParams(0,dp(48),1));
        Button menu=new Button(this);menu.setText("⋮");menu.setTextColor(Color.WHITE);menu.setTextSize(23);menu.setContentDescription("Επιλογές εφαρμογής");menu.setBackgroundColor(Color.TRANSPARENT);
        bar.addView(menu,new LinearLayout.LayoutParams(dp(48),dp(48)));root.addView(bar);
        web=new WebView(this);root.addView(web,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);
        WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(true);s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setSupportMultipleWindows(false);s.setJavaScriptCanOpenWindowsAutomatically(false);if(android.os.Build.VERSION.SDK_INT>=26)s.setSafeBrowsingEnabled(true);
        CookieManager.getInstance().setAcceptThirdPartyCookies(web,false);
        WebView.setWebContentsDebuggingEnabled(false);
        web.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){if(!r.isForMainFrame())return false;Uri u=r.getUrl();if(internal(u))return false;external(u);return true;}
            @Override public boolean shouldOverrideUrlLoading(WebView v,String url){Uri u=Uri.parse(url);if(internal(u))return false;external(u);return true;}
        });
        web.setWebChromeClient(new WebChromeClient(){
            @Override public boolean onShowFileChooser(WebView view,ValueCallback<Uri[]> cb,FileChooserParams p){
                if(fileCallback!=null)fileCallback.onReceiveValue(null);fileCallback=cb;
                try{startActivityForResult(p.createIntent(),PICK);return true;}catch(Exception e){fileCallback.onReceiveValue(null);fileCallback=null;toast("Δεν ήταν δυνατή η επιλογή αρχείου.");return false;}
            }
        });
        web.setDownloadListener((url,agent,disp,mime,len)->{Uri u=Uri.parse(url);if("https".equalsIgnoreCase(u.getScheme()))external(u);else toast("Για λήψη αυτού του αρχείου χρησιμοποίησε την έκδοση στον browser.");});
        menu.setOnClickListener(v->{PopupMenu popup=new PopupMenu(this,menu);popup.getMenu().add("Ανανέωση");popup.getMenu().add("Άνοιγμα στον browser");popup.getMenu().add("Εκτύπωση / PDF");popup.setOnMenuItemClickListener(item->{String label=item.getTitle().toString();if(label.equals("Ανανέωση"))web.reload();else if(label.equals("Άνοιγμα στον browser"))external(Uri.parse(HOME));else{try{PrintManager pm=(PrintManager)getSystemService(PRINT_SERVICE);pm.print("Misthos Axias",web.createPrintDocumentAdapter("Misthos Axias"),null);}catch(Exception e){toast("Δεν είναι διαθέσιμη η εκτύπωση.");}}return true;});popup.show();});
        web.loadUrl(HOME);
    }
    private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    @Override protected void onActivityResult(int req,int result,Intent data){super.onActivityResult(req,result,data);if(req==PICK&&fileCallback!=null){fileCallback.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(result,data));fileCallback=null;}}
    @Override public void onBackPressed(){if(web!=null&&web.canGoBack())web.goBack();else super.onBackPressed();}
    @Override protected void onDestroy(){if(fileCallback!=null){fileCallback.onReceiveValue(null);fileCallback=null;}if(web!=null){((ViewGroup)web.getParent()).removeView(web);web.destroy();}super.onDestroy();}
}
