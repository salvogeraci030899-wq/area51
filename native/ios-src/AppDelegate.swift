import UIKit
import WebKit
import Capacitor

// A51 - Music Player
// Il telefono resta l'app normale. Quando colleghi gli occhiali (RayNeo GT Max, XREAL…) iOS non duplica più lo schermo:
// sugli occhiali apriamo una seconda pagina, solo rave, a tutta risoluzione; il telefono diventa il touchpad.
// In 3D gli occhiali chiedono 3840×1080: la pagina disegna metà larghezza (un occhio per metà, come Half SBS)
// e qui la allarghiamo ×2, così ogni occhio riempie il suo pannello da 1920×1080.

class AppDelegate: NSObject, UIApplicationDelegate {
    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        return true
    }

    func application(
        _ application: UIApplication,
        configurationForConnecting connectingSceneSession: UISceneSession,
        options: UIScene.ConnectionOptions
    ) -> UISceneConfiguration {
        if connectingSceneSession.role == .windowExternalDisplayNonInteractive {
            let configuration = UISceneConfiguration(name: "Glasses", sessionRole: connectingSceneSession.role)
            configuration.delegateClass = GlassesSceneDelegate.self
            return configuration
        }
        let configuration = UISceneConfiguration(name: nil, sessionRole: connectingSceneSession.role)
        configuration.delegateClass = SceneDelegate.self
        return configuration
    }

    func application(
        _ application: UIApplication,
        supportedInterfaceOrientationsFor window: UIWindow?
    ) -> UIInterfaceOrientationMask {
        ApplicationDelegateProxy.shared.application(application, supportedInterfaceOrientationsFor: window)
    }
}

// MARK: - Schermo degli occhiali

final class GlassesSceneDelegate: UIResponder, UIWindowSceneDelegate {
    static weak var current: GlassesSceneDelegate?
    var window: UIWindow?
    let vc = GlassesViewController()

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let windowScene = scene as? UIWindowScene else { return }
        let w = UIWindow(windowScene: windowScene)
        w.backgroundColor = .black
        w.rootViewController = vc
        w.isHidden = false
        window = w
        GlassesSceneDelegate.current = self
        A51GlassesPlugin.shared?.emitScreen()
    }

    func sceneDidDisconnect(_ scene: UIScene) {
        vc.unload()
        window?.isHidden = true
        window = nil
        if GlassesSceneDelegate.current === self { GlassesSceneDelegate.current = nil }
        A51GlassesPlugin.shared?.emitScreen()
    }

    var info: [String: Any] {
        let b = window?.bounds.size ?? .zero
        return ["on": window != nil, "w": Double(b.width), "h": Double(b.height), "sbs": vc.isSBS]
    }
}

/// evita il ciclo di riferimenti tra la pagina e chi riceve i suoi messaggi
final class WeakMessageHandler: NSObject, WKScriptMessageHandler {
    weak var target: WKScriptMessageHandler?
    init(_ target: WKScriptMessageHandler) { self.target = target }
    func userContentController(_ c: WKUserContentController, didReceive message: WKScriptMessage) {
        target?.userContentController(c, didReceive: message)
    }
}

final class GlassesViewController: UIViewController, WKScriptMessageHandler, WKUIDelegate {
    private(set) var web: WKWebView?
    private var sentSBS: Bool?

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .black
    }

    /// 3D affiancato a piena risoluzione: gli occhiali chiedono un'immagine molto più larga che alta (3840×1080)
    var isSBS: Bool {
        let b = view.bounds.size
        return b.height > 0 && b.width / b.height > 2.6
    }

    func load(_ query: String) {
        unload()
        let c = WKWebViewConfiguration()
        c.allowsInlineMediaPlayback = true
        c.mediaTypesRequiringUserActionForPlayback = []
        // stessa origine dell'app sul telefono (capacitor://localhost): libreria, impostazioni e posizione sono condivise
        c.setURLSchemeHandler(LocalAssets(), forURLScheme: "capacitor")
        c.userContentController.add(WeakMessageHandler(self), name: "a51")
        let w = WKWebView(frame: view.bounds, configuration: c)
        w.isOpaque = true
        w.backgroundColor = .black
        w.scrollView.backgroundColor = .black
        w.scrollView.isScrollEnabled = false
        w.scrollView.contentInsetAdjustmentBehavior = .never
        w.uiDelegate = self
        if #available(iOS 16.4, *) { w.isInspectable = true }
        view.addSubview(w)
        web = w
        sentSBS = isSBS
        layoutWeb()
        var s = "capacitor://localhost/index.html?glasses=1&sbs=\(isSBS ? 1 : 0)"
        if !query.isEmpty { s += "&" + query }
        if let url = URL(string: s) { w.load(URLRequest(url: url)) }
    }

    func unload() {
        guard let w = web else { return }
        w.configuration.userContentController.removeScriptMessageHandler(forName: "a51")
        w.stopLoading()
        w.removeFromSuperview()
        web = nil
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        layoutWeb()
    }

    private func layoutWeb() {
        guard let w = web else { return }
        let b = view.bounds
        let sbs = isSBS
        w.transform = .identity
        w.bounds = CGRect(x: 0, y: 0, width: sbs ? b.width / 2 : b.width, height: b.height)
        w.center = CGPoint(x: b.midX, y: b.midY)
        if sbs { w.transform = CGAffineTransform(scaleX: 2, y: 1) }
        if sentSBS != sbs {
            sentSBS = sbs
            send("{\"k\":\"sbs\",\"on\":\(sbs)}")
            A51GlassesPlugin.shared?.emitScreen()
        }
    }

    /// messaggi dal telefono alla pagina degli occhiali (JSON preparato dalla pagina del telefono)
    func send(_ json: String) {
        web?.evaluateJavaScript("window.__a51in&&window.__a51in(\(json))", completionHandler: nil)
    }

    func userContentController(_ c: WKUserContentController, didReceive message: WKScriptMessage) {
        if let s = message.body as? String { A51GlassesPlugin.shared?.emitMsg(s) }
    }

    // microfono e sensori per la pagina degli occhiali
    func webView(_ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin, initiatedByFrame frame: WKFrameInfo,
                 type: WKMediaCaptureType, decisionHandler: @escaping (WKPermissionDecision) -> Void) {
        decisionHandler(.grant)
    }

    func webView(_ webView: WKWebView, requestDeviceOrientationAndMotionPermissionFor origin: WKSecurityOrigin, initiatedByFrame frame: WKFrameInfo,
                 decisionHandler: @escaping (WKPermissionDecision) -> Void) {
        decisionHandler(.grant)
    }
}

/// serve i file dell'app (la cartella "public" che Capacitor mette nel pacchetto) alla pagina degli occhiali
final class LocalAssets: NSObject, WKURLSchemeHandler {
    private let root = Bundle.main.url(forResource: "public", withExtension: nil)

    private static let types: [String: String] = [
        "html": "text/html", "js": "text/javascript", "mjs": "text/javascript", "css": "text/css",
        "json": "application/json", "webmanifest": "application/manifest+json", "glb": "model/gltf-binary",
        "jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "svg": "image/svg+xml",
        "woff2": "font/woff2", "wasm": "application/wasm", "mp3": "audio/mpeg", "m4a": "audio/mp4"
    ]

    func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
        guard let url = task.request.url, let root = root else {
            task.didFailWithError(URLError(.badURL))
            return
        }
        var p = url.path
        if p.isEmpty || p == "/" { p = "/index.html" }
        let file = root.appendingPathComponent(String(p.dropFirst())).standardizedFileURL
        guard file.path.hasPrefix(root.standardizedFileURL.path), let data = try? Data(contentsOf: file) else {
            task.didFailWithError(URLError(.fileDoesNotExist))
            return
        }
        let mime = LocalAssets.types[file.pathExtension.lowercased()] ?? "application/octet-stream"
        let headers = ["Content-Type": mime, "Content-Length": "\(data.count)", "Cache-Control": "no-cache"]
        guard let resp = HTTPURLResponse(url: url, statusCode: 200, httpVersion: "HTTP/1.1", headerFields: headers) else {
            task.didFailWithError(URLError(.cannotParseResponse))
            return
        }
        task.didReceive(resp)
        task.didReceive(data)
        task.didFinish()
    }

    func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}

// MARK: - Plugin per la pagina del telefono

@objc(A51GlassesPlugin)
public class A51GlassesPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "A51GlassesPlugin"
    public let jsName = "A51Glasses"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "state", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "open", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "close", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "send", returnType: CAPPluginReturnPromise)
    ]

    static weak var shared: A51GlassesPlugin?

    override public func load() {
        A51GlassesPlugin.shared = self
    }

    @objc func state(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            call.resolve(GlassesSceneDelegate.current?.info ?? ["on": false])
        }
    }

    @objc func open(_ call: CAPPluginCall) {
        let q = call.getString("q") ?? ""
        DispatchQueue.main.async {
            GlassesSceneDelegate.current?.vc.load(q)
            call.resolve()
        }
    }

    @objc func close(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            GlassesSceneDelegate.current?.vc.unload()
            call.resolve()
        }
    }

    @objc func send(_ call: CAPPluginCall) {
        let m = call.getString("m") ?? "[]"
        DispatchQueue.main.async {
            GlassesSceneDelegate.current?.vc.send(m)
            call.resolve()
        }
    }

    func emitScreen() {
        notifyListeners("screen", data: GlassesSceneDelegate.current?.info ?? ["on": false])
    }

    func emitMsg(_ m: String) {
        notifyListeners("msg", data: ["m": m])
    }
}
