// Rival Ball for iPhone: the whole game is one page inside the app (game.html). It never uses the internet.
#import <UIKit/UIKit.h>
#import <WebKit/WebKit.h>

@interface Files : NSObject <WKURLSchemeHandler> @end
@implementation Files
- (void)webView:(WKWebView *)w startURLSchemeTask:(id<WKURLSchemeTask>)t {
  NSData *d = [t.request.URL.path isEqualToString:@"/game.html"] ? [NSData dataWithContentsOfFile:[NSBundle.mainBundle pathForResource:@"game" ofType:@"html"] options:NSDataReadingMappedIfSafe error:nil] : nil;
  [t didReceiveResponse:[[NSHTTPURLResponse alloc] initWithURL:t.request.URL statusCode:d ? 200 : 404 HTTPVersion:@"HTTP/1.1" headerFields:@{@"Content-Type": @"text/html; charset=utf-8", @"Content-Length": [NSString stringWithFormat:@"%lu", (unsigned long)d.length]}]];
  [t didReceiveData:d ?: NSData.data]; [t didFinish];
}
- (void)webView:(WKWebView *)w stopURLSchemeTask:(id<WKURLSchemeTask>)t {}
@end

@interface Game : UIViewController <WKNavigationDelegate, WKScriptMessageHandler> @property WKWebView *web; @end
@implementation Game
- (NSInteger)view1 { return [NSUserDefaults.standardUserDefaults integerForKey:@"view"]; }
- (UIInterfaceOrientationMask)supportedInterfaceOrientations { return self.view1 == 1 ? UIInterfaceOrientationMaskPortrait : UIInterfaceOrientationMaskLandscape; }
- (BOOL)prefersStatusBarHidden { return YES; }
- (BOOL)prefersHomeIndicatorAutoHidden { return NO; }
- (UIRectEdge)preferredScreenEdgesDeferringSystemGestures { return UIRectEdgeAll; } // a thumb near the edge must not leave the match
- (void)viewDidLoad {
  [super viewDidLoad];
  UIColor *blue = [UIColor colorWithRed:21/255. green:82/255. blue:240/255. alpha:1]; self.view.backgroundColor = blue;
  WKWebViewConfiguration *c = [WKWebViewConfiguration new];
  c.mediaTypesRequiringUserActionForPlayback = WKAudiovisualMediaTypeNone; c.allowsInlineMediaPlayback = YES;
  [c setURLSchemeHandler:[Files new] forURLScheme:@"rivalball"];
  [c.userContentController addScriptMessageHandler:self name:@"app"];
  NSString *js = @"window.APP={turn:v=>webkit.messageHandlers.app.postMessage({view:v|0})};try{Object.defineProperty(navigator,'vibrate',{configurable:true,value:p=>{webkit.messageHandlers.app.postMessage({buzz:Array.isArray(p)?Math.max(...p):p|0});return true}})}catch(e){}";
  [c.userContentController addUserScript:[[WKUserScript alloc] initWithSource:js injectionTime:WKUserScriptInjectionTimeAtDocumentStart forMainFrameOnly:YES]];
  WKWebView *w = [[WKWebView alloc] initWithFrame:self.view.bounds configuration:c]; self.web = w;
  w.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight; w.opaque = NO; w.backgroundColor = blue; w.navigationDelegate = self; w.allowsLinkPreview = NO;
  w.scrollView.scrollEnabled = NO; w.scrollView.bounces = NO; w.scrollView.contentInsetAdjustmentBehavior = UIScrollViewContentInsetAdjustmentNever;
  [self.view addSubview:w]; [self open];
}
- (void)open { [self.web loadRequest:[NSURLRequest requestWithURL:[NSURL URLWithString:@"rivalball://game/game.html"]]]; }
- (void)webViewWebContentProcessDidTerminate:(WKWebView *)w { [self open]; } // no memory: start again instead of a blank page
- (void)webView:(WKWebView *)w decidePolicyForNavigationAction:(WKNavigationAction *)a decisionHandler:(void (^)(WKNavigationActionPolicy))h { h([a.request.URL.scheme isEqualToString:@"rivalball"] ? WKNavigationActionPolicyAllow : WKNavigationActionPolicyCancel); }
- (void)userContentController:(WKUserContentController *)u didReceiveScriptMessage:(WKScriptMessage *)m {
  if (![m.body isKindOfClass:NSDictionary.class]) return;
  NSNumber *v = m.body[@"view"], *b = m.body[@"buzz"];
  if (v) { [NSUserDefaults.standardUserDefaults setInteger:v.integerValue forKey:@"view"]; [self setNeedsUpdateOfSupportedInterfaceOrientations];
    [self.view.window.windowScene requestGeometryUpdateWithPreferences:[[UIWindowSceneGeometryPreferencesIOS alloc] initWithInterfaceOrientations:self.supportedInterfaceOrientations] errorHandler:^(NSError *e) {}]; }
  if (b && b.integerValue > 0) [[[UIImpactFeedbackGenerator alloc] initWithStyle:b.integerValue < 20 ? UIImpactFeedbackStyleLight : b.integerValue < 50 ? UIImpactFeedbackStyleMedium : UIImpactFeedbackStyleHeavy] impactOccurred];
}
@end

@interface Scene : UIResponder <UIWindowSceneDelegate> @property (nonatomic, strong) UIWindow *window; @end
@implementation Scene
- (void)scene:(UIScene *)s willConnectToSession:(UISceneSession *)q options:(UISceneConnectionOptions *)o {
  self.window = [[UIWindow alloc] initWithWindowScene:(UIWindowScene *)s]; self.window.rootViewController = [Game new]; [self.window makeKeyAndVisible];
}
- (void)sceneDidBecomeActive:(UIScene *)s { UIApplication.sharedApplication.idleTimerDisabled = YES; }
@end

@interface App : UIResponder <UIApplicationDelegate> @end
@implementation App @end
int main(int n, char **v) { @autoreleasepool { return UIApplicationMain(n, v, nil, @"App"); } }
